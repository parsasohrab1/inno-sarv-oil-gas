"""Research-only grouped-CV models for benzene selective hydrogenation.

This dataset is not a Sarv plant dataset. Validation holds out literature
references (GroupKFold) to reduce leakage across records from the same source.
Exact duplicate rows are removed before evaluation.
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
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction import DictVectorizer

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "data/public_datasets/benzene_cyclohexene_178_experiments.xlsx"
OUT = ROOT / "reports/benzene_cyclohexene_model_evaluation.json"
MODEL_DIR = ROOT / "models/public_research/benzene_cyclohexene"
TARGETS = ["Conversion (%)", "Selectivity (%)", "Yield (%)"]
SEED = 42

def load_records():
    wb = load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    headers = [str(x).strip() if x is not None else "" for x in next(it)]
    records, seen = [], set()
    blank, duplicates = 0, 0
    for raw in it:
        if not any(v is not None and str(v).strip() for v in raw):
            blank += 1
            continue
        row = {headers[i]: raw[i] if i < len(raw) else None for i in range(len(headers))}
        key = tuple(str(row[h]).strip() if row[h] is not None else None for h in headers)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        records.append(row)
    wb.close()
    return headers, records, blank, duplicates

def build_pipeline(model_name, numeric, categorical):
    if model_name == "dummy_median":
        estimator = DummyRegressor(strategy="median")
    elif model_name == "extra_trees":
        estimator = ExtraTreesRegressor(n_estimators=500, min_samples_leaf=2, max_features=1.0, random_state=SEED, n_jobs=-1)
    elif model_name == "random_forest":
        estimator = RandomForestRegressor(n_estimators=500, min_samples_leaf=2, max_features=1.0, random_state=SEED, n_jobs=-1)
    else:
        raise ValueError(model_name)
    return Pipeline([("features", DictVectorizer(sparse=True)), ("model", estimator)])

def metrics(y, pred):
    return {
        "mae": float(mean_absolute_error(y, pred)),
        "rmse": float(np.sqrt(mean_squared_error(y, pred))),
        "r2": float(r2_score(y, pred)),
    }

def main():
    headers, records, blank_rows, duplicate_rows = load_records()
    required = TARGETS + ["Reference"]
    missing = [c for c in required if c not in headers]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    groups = np.asarray([str(r["Reference"]).strip() for r in records])
    unique_groups = sorted(set(groups))
    if len(unique_groups) < 3:
        raise ValueError(f"Too few independent reference groups: {len(unique_groups)}")
    numeric = [h for h in headers if h not in TARGETS + ["Reference"] and
               all((r.get(h) is None or isinstance(r.get(h), (int, float))) for r in records)]
    categorical = [h for h in headers if h not in TARGETS + ["Reference"] and h not in numeric]
    X = [{h: r.get(h) for h in numeric + categorical if r.get(h) is not None and not (isinstance(r.get(h), str) and not r.get(h).strip())} for r in records]
    cv = GroupKFold(n_splits=min(5, len(unique_groups)))
    model_names = ["dummy_median", "extra_trees", "random_forest"]
    results, best_models = {}, {}
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for old_model in MODEL_DIR.glob("*.joblib"):
        old_model.unlink()

    for target in TARGETS:
        y = np.asarray([float(r[target]) for r in records], dtype=float)
        target_result = {"unit": "percent", "n": len(y), "models": {}}
        for name in model_names:
            pred = np.full(len(y), np.nan)
            folds = []
            for fold, (train_idx, test_idx) in enumerate(cv.split(X, y, groups), start=1):
                pipe = build_pipeline(name, numeric, categorical)
                x_train = [X[i] for i in train_idx]
                x_test = [X[i] for i in test_idx]
                pipe.fit(x_train, y[train_idx])
                fold_pred = pipe.predict(x_test)
                pred[test_idx] = fold_pred
                fold_metrics = metrics(y[test_idx], fold_pred)
                fold_metrics.update({
                    "fold": fold,
                    "test_reference_groups": sorted(set(groups[test_idx])),
                    "n_test": int(len(test_idx)),
                })
                folds.append(fold_metrics)
            overall = metrics(y, pred)
            target_result["models"][name] = {
                "out_of_reference_cv": overall,
                "folds": folds,
            }
        baseline = target_result["models"]["dummy_median"]
        candidate_names = ["extra_trees", "random_forest"]
        best = min(candidate_names, key=lambda n: target_result["models"][n]["out_of_reference_cv"]["rmse"])
        best_result = target_result["models"][best]
        baseline_rmse = baseline["out_of_reference_cv"]["rmse"]
        candidate_rmse = best_result["out_of_reference_cv"]["rmse"]
        relative_rmse_gain = (baseline_rmse - candidate_rmse) / baseline_rmse if baseline_rmse else 0.0
        baseline_folds = {fold["fold"]: fold["rmse"] for fold in baseline["folds"]}
        folds_better = sum(
            1 for fold in best_result["folds"]
            if fold["rmse"] < baseline_folds.get(fold["fold"], float("inf"))
        )
        accepted = relative_rmse_gain >= 0.05 and folds_better >= 3 and best_result["out_of_reference_cv"]["r2"] > 0
        target_result["baseline_rmse"] = baseline_rmse
        target_result["candidate_rmse_gain_vs_baseline"] = relative_rmse_gain
        target_result["folds_better_than_baseline"] = folds_better
        target_result["acceptance_rule"] = "at least 5% pooled RMSE improvement, better RMSE in at least 3/5 folds, and positive pooled R2"
        if accepted:
            final_model = build_pipeline(best, numeric, categorical)
            final_model.fit(X, y)
            model_path = MODEL_DIR / (target.lower().replace(" (%)", "").replace(" ", "_") + ".joblib")
            joblib.dump(final_model, model_path)
            target_result["selected_model"] = best
            target_result["model_status"] = "accepted_research_model"
            target_result["final_model_file"] = str(model_path.relative_to(ROOT))
            best_models[target] = best
        else:
            target_result["selected_model"] = None
            target_result["model_status"] = "baseline_only_no_accepted_predictive_gain"
            target_result["final_model_file"] = None
        results[target] = target_result

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": XLSX.name,
        "scope": "benzene-to-cyclohexene selective hydrogenation only",
        "warning": "Research-only literature dataset; not validated for Sarv catalysts or plant operations.",
        "raw_nonblank_records": len(records) + duplicate_rows,
        "exact_duplicate_rows_removed": duplicate_rows,
        "blank_rows_skipped": blank_rows,
        "unique_records_used": len(records),
        "reference_groups": unique_groups,
        "validation": "GroupKFold; entire Reference groups held out in each fold",
        "features": {"numeric": numeric, "categorical": categorical},
        "targets": results,
        "model_artifacts": [str(p.relative_to(ROOT)) for p in sorted(MODEL_DIR.glob("*.joblib"))],
        "model_acceptance_policy": "A model is saved only when it improves pooled grouped-CV RMSE by at least 5%, beats baseline RMSE in at least 3 of 5 folds, and has positive pooled R2.",
        "limitations": [
            "Only six reference groups are available; metrics have high sampling uncertainty.",
            "Targets that fail the predeclared acceptance rule remain baseline-only; no predictive model artifact is retained for them.",
            "Exact duplicates were removed; near-duplicates and repeated experimental conditions require scientific review.",
            "Model selection uses grouped out-of-reference RMSE; reported scores are internal research estimates, not external validation.",
            "No transfer to other catalyst chemistries or Sarv plant operation is authorized."
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Trained 3 research targets on {len(records)} unique records; references={len(unique_groups)}")
    print(OUT)

if __name__ == "__main__":
    main()
