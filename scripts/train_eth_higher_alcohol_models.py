"""Research-only measured STY model for ETH higher-alcohol synthesis workbook.

Only actual XRF composition, actual reaction conditions and measured STYHA
are used. Suggested/predicted fields are deliberately excluded. Validation
holds out entire campaign sheets to reduce within-phase leakage.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from openpyxl import load_workbook
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "data/public_datasets/eth_full_catalytic_performance.xlsx"
OUT = ROOT / "reports/eth_higher_alcohol_model_evaluation.json"
MODEL_DIR = ROOT / "models/public_research/eth_higher_alcohols"
SEED = 43
FEATURES = [
    "Actual composition (XRF) — Zr",
    "Actual composition (XRF) — Cu",
    "Actual composition (XRF) — Co",
    "Actual composition (XRF) — Fe",
    "Actual reaction conditions — T [°C]",
    "Actual reaction conditions — H2/CO",
    "Actual reaction conditions — GHSV [cm3/(h*gcat)]",
]
TARGET = "Measured activity — STYHA [mg/(h*gcat)]"

def load_records():
    wb = load_workbook(XLSX, read_only=True, data_only=True)
    records, blanks, duplicates = [], 0, 0
    for ws in wb.worksheets:
        it = ws.iter_rows(values_only=True)
        top = next(it, ())
        sub = next(it, ())
        headers, parent = [], None
        for i in range(max(len(top), len(sub))):
            a = top[i] if i < len(top) else None
            b = sub[i] if i < len(sub) else None
            if a is not None and str(a).strip():
                parent = str(a).strip()
            if b is not None and str(b).strip():
                label = f"{parent} — {str(b).strip()}" if parent else str(b).strip()
            else:
                label = str(a).strip() if a is not None and str(a).strip() else f"column_{i+1}"
            headers.append(label)
        seen = set()
        for raw in it:
            if not any(v is not None and (not isinstance(v, str) or v.strip()) for v in raw):
                blanks += 1
                continue
            row = {headers[i]: raw[i] if i < len(raw) else None for i in range(len(headers))}
            key = tuple(str(row.get(h)).strip() if row.get(h) is not None else None for h in headers)
            if key in seen:
                duplicates += 1
                continue
            seen.add(key)
            row["_campaign"] = ws.title
            records.append(row)
    wb.close()
    return records, blanks, duplicates

def build_pipeline(name):
    if name == "dummy_median":
        estimator = DummyRegressor(strategy="median")
    elif name == "extra_trees":
        estimator = ExtraTreesRegressor(n_estimators=500, min_samples_leaf=2, random_state=SEED, n_jobs=-1)
    elif name == "random_forest":
        estimator = RandomForestRegressor(n_estimators=500, min_samples_leaf=2, random_state=SEED, n_jobs=-1)
    elif name == "ridge":
        return Pipeline([
            ("features", DictVectorizer(sparse=True)),
            ("scale", StandardScaler(with_mean=False)),
            ("model", Ridge(alpha=10.0)),
        ])
    else:
        raise ValueError(name)
    return Pipeline([("features", DictVectorizer(sparse=True)), ("model", estimator)])

def metric(y, p):
    return {"mae": float(mean_absolute_error(y, p)),
            "rmse": float(np.sqrt(mean_squared_error(y, p))),
            "r2": float(r2_score(y, p))}

def main():
    records, blank_rows, duplicate_rows = load_records()
    required = FEATURES + [TARGET]
    if not records or any(k not in records[0] for k in required):
        raise ValueError("ETH workbook headers do not match the reviewed two-row schema")
    clean = [r for r in records if all(isinstance(r.get(k), (int, float)) for k in required)]
    if len(clean) < 30:
        raise ValueError(f"Too few complete measured rows: {len(clean)}")
    X = [{k: float(r[k]) for k in FEATURES} for r in clean]
    y = np.asarray([float(r[TARGET]) for r in clean], dtype=float)
    groups = np.asarray([r["_campaign"] for r in clean])
    group_names = sorted(set(groups))
    if len(group_names) < 3:
        raise ValueError("Insufficient independent campaign sheets for grouped validation")
    cv = GroupKFold(n_splits=len(group_names))
    names = ["dummy_median", "extra_trees", "random_forest", "ridge"]
    report = {}
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for old in MODEL_DIR.glob("*.joblib"):
        old.unlink()
    fold_results = {}
    for name in names:
        pred = np.full(len(y), np.nan)
        folds = []
        for fold, (tr, te) in enumerate(cv.split(X, y, groups), start=1):
            model = build_pipeline(name)
            model.fit([X[i] for i in tr], y[tr])
            p = model.predict([X[i] for i in te])
            pred[te] = p
            m = metric(y[te], p)
            m.update({"fold": fold, "held_out_campaign": sorted(set(groups[te])), "n_test": int(len(te))})
            folds.append(m)
        fold_results[name] = {"out_of_campaign_cv": metric(y, pred), "folds": folds}
    baseline = fold_results["dummy_median"]
    candidates = ["extra_trees", "random_forest", "ridge"]
    best = min(candidates, key=lambda n: fold_results[n]["out_of_campaign_cv"]["rmse"])
    best_result = fold_results[best]
    base_rmse = baseline["out_of_campaign_cv"]["rmse"]
    best_rmse = best_result["out_of_campaign_cv"]["rmse"]
    gain = (base_rmse - best_rmse) / base_rmse if base_rmse else 0.0
    base_folds = {x["fold"]: x["rmse"] for x in baseline["folds"]}
    better = sum(1 for x in best_result["folds"] if x["rmse"] < base_folds[x["fold"]])
    accepted = gain >= 0.05 and better >= 3 and best_result["out_of_campaign_cv"]["r2"] > 0
    model_file = None
    if accepted:
        final = build_pipeline(best)
        final.fit(X, y)
        path = MODEL_DIR / "styha.joblib"
        joblib.dump(final, path)
        model_file = str(path.relative_to(ROOT))
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": XLSX.name,
        "scope": "higher-alcohol synthesis only",
        "warning": "Research-only public catalyst dataset; not validated for Sarv catalysts or plant operations.",
        "raw_nonblank_records": len(records) + duplicate_rows,
        "blank_rows_skipped": blank_rows,
        "exact_duplicate_rows_removed": duplicate_rows,
        "complete_measured_records_used": len(clean),
        "campaign_groups": group_names,
        "validation": "GroupKFold; entire workbook campaign sheets held out",
        "features": FEATURES,
        "target": TARGET,
        "unit": "mg/(h*gcat)",
        "models": fold_results,
        "baseline_rmse": base_rmse,
        "candidate_rmse_gain_vs_baseline": gain,
        "folds_better_than_baseline": better,
        "acceptance_rule": "at least 5% pooled RMSE improvement, better RMSE in at least 3/5 campaign folds, and positive pooled R2",
        "selected_model": best if accepted else None,
        "model_status": "accepted_research_model" if accepted else "baseline_only_no_accepted_predictive_gain",
        "model_file": model_file,
        "limitations": [
            "Only five campaign sheets are available; fold estimates have high uncertainty.",
            "Campaign-sheet grouping is a conservative proxy for experiment grouping, not external prospective validation.",
            "Predicted/suggested composition and acquisition-function fields are excluded to avoid target leakage.",
            "No transfer to other catalyst chemistries or Sarv plant operation is authorized."
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Evaluated measured STYHA on {len(clean)} complete records across {len(group_names)} campaign sheets")
    print(f"Selected model: {report['selected_model']}; status: {report['model_status']}")

if __name__ == "__main__":
    main()
