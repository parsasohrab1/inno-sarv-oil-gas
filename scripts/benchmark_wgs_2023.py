"""Group-aware WGS benchmark for Chattoraj et al. 2023 repository workbook.

The source repository declares no license. This is a local research copy only;
do not redistribute the workbook. Metrics are not Sarv/industrial validation.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/real/sources/WGS_dataset_Chattoraj_2023.xlsx"
OUT = ROOT / "data/real/derived"
OUT.mkdir(parents=True, exist_ok=True)
TARGET, GROUP = "CO Conversion (%)", "Reference"
SEED = 42

def equilibrium_co_conversion(df: pd.DataFrame) -> np.ndarray:
    """Reproduce the thermodynamic equilibrium calculation in the authors' XGBoost script."""
    t = pd.to_numeric(df["Temperature (C)"], errors="coerce").to_numpy(float)
    h2 = pd.to_numeric(df["H2"], errors="coerce").to_numpy(float)
    co = pd.to_numeric(df["CO"], errors="coerce").to_numpy(float)
    h2o = pd.to_numeric(df["H2O"], errors="coerce").to_numpy(float)
    co2 = pd.to_numeric(df["CO2"], errors="coerce").to_numpy(float)
    k = np.full(len(df), 1e18, dtype=float)
    ok = (t + 273.0) > 100.0
    k[ok] = np.exp(4577.8 / (t[ok] + 273.0) - 4.33)
    a = (1.0 - k) * co * co
    b = co * (h2 + co2 + k * (co + h2o))
    c = h2 * co2 - k * h2o * co
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        disc = np.maximum(b * b - 4.0 * a * c, 0.0)
        root = np.sqrt(disc)
        r1 = (-b - root) / (2.0 * a)
        r2 = (-b + root) / (2.0 * a)
        eq = np.maximum(r1, r2)
        over = eq > 1.0
        eq[over] = np.minimum(np.minimum(r1[over], r2[over]), 1.0)
    return eq * 100.0

df_raw = pd.read_excel(SOURCE, sheet_name="data")
if TARGET not in df_raw or GROUP not in df_raw:
    raise ValueError(f"Required columns missing: {TARGET}, {GROUP}")
eq = equilibrium_co_conversion(df_raw)
y_raw = pd.to_numeric(df_raw[TARGET], errors="coerce")
# Physically inconsistent literature points above calculated equilibrium are excluded,
# matching the filter documented in the source repository's model code.
physical_mask = y_raw.notna() & np.isfinite(eq) & ((eq - y_raw.to_numpy()) >= 0.0)
df = df_raw.loc[physical_mask].copy()
eq_filtered = eq[physical_mask]
y = pd.to_numeric(df[TARGET], errors="coerce")
groups = df[GROUP].astype(str)
# Match the authors' feature window: omit row id, reference, target and W/F.
drop_cols = [c for c in ["Unnamed: 0", GROUP, TARGET, "W/F (mg.min/mL)"] if c in df.columns]
X = df.drop(columns=drop_cols).apply(pd.to_numeric, errors="coerce")
X = X.loc[:, X.notna().any(axis=0)]
X = X.loc[:, X.nunique(dropna=True) > 1]
valid = y.notna() & groups.notna()
X, y, groups = X.loc[valid], y.loc[valid], groups.loc[valid]
eq_filtered = eq_filtered[np.asarray(valid)]

models = {
    "median_baseline": DummyRegressor(strategy="median"),
    "random_forest": make_pipeline(SimpleImputer(strategy="median"),
        RandomForestRegressor(n_estimators=350, min_samples_leaf=2, max_features=0.8,
                              n_jobs=-1, random_state=SEED)),
    "extra_trees": make_pipeline(SimpleImputer(strategy="median"),
        ExtraTreesRegressor(n_estimators=350, min_samples_leaf=2, max_features=0.8,
                            n_jobs=-1, random_state=SEED)),
    "hist_gradient_boosting": make_pipeline(SimpleImputer(strategy="median"),
        HistGradientBoostingRegressor(max_iter=250, learning_rate=0.06, l2_regularization=1.0,
                                      max_leaf_nodes=15, random_state=SEED)),
}
cv = GroupKFold(n_splits=5)
all_results, prediction_rows = [], []
for name, model in models.items():
    pred = np.full(len(y), np.nan, dtype=float)
    folds = []
    for fold, (tr, te) in enumerate(cv.split(X, y, groups), start=1):
        model.fit(X.iloc[tr], y.iloc[tr])
        p = np.asarray(model.predict(X.iloc[te]), dtype=float)
        pred[te] = p
        folds.append({
            "fold": fold, "train_rows": int(len(tr)), "test_rows": int(len(te)),
            "train_studies": int(groups.iloc[tr].nunique()),
            "test_studies": int(groups.iloc[te].nunique()),
            "mae": float(mean_absolute_error(y.iloc[te], p)),
            "rmse": float(mean_squared_error(y.iloc[te], p) ** 0.5),
            "r2": float(r2_score(y.iloc[te], p)),
        })
    rho = spearmanr(y, pred, nan_policy="omit").statistic
    all_results.append({
        "model": name, "rows": int(len(y)), "study_groups": int(groups.nunique()),
        "features": int(X.shape[1]), "mae": float(mean_absolute_error(y, pred)),
        "rmse": float(mean_squared_error(y, pred) ** 0.5),
        "r2": float(r2_score(y, pred)), "spearman": float(rho), "folds": folds,
    })
    if name != "median_baseline":
        prediction_rows.append(pd.DataFrame({
            "row_index": y.index, "reference": groups.values,
            "observed_co_conversion_pct": y.values,
            "equilibrium_co_conversion_pct": eq_filtered,
            "predicted_co_conversion_pct": pred, "model": name
        }))

best = min((r for r in all_results if r["model"] != "median_baseline"), key=lambda r: r["rmse"])
payload = {
    "dataset": "WGS_dataset.xlsx from jjchat/ML_FOR_WGS2",
    "paper": "Chattoraj et al., ACS Catalysis 2023, DOI 10.1021/acscatal.3c04467",
    "source_url": "https://github.com/jjchat/ML_FOR_WGS2",
    "license": "No license declared in GitHub repository; local research copy only; redistribution not authorized.",
    "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "raw_workbook_shape": [int(df_raw.shape[0]), int(df_raw.shape[1])],
    "raw_study_groups": int(df_raw[GROUP].nunique()),
    "raw_duplicate_full_rows": int(df_raw.duplicated().sum()),
    "thermodynamic_filter": "Retain only rows where calculated equilibrium CO conversion >= observed conversion; implementation mirrors authors' published repository script.",
    "rows_removed_above_equilibrium_or_invalid": int(len(df_raw) - int(physical_mask.sum())),
    "valid_rows_after_filter": int(len(y)), "study_groups_after_filter": int(groups.nunique()),
    "features_used": int(X.shape[1]), "target": TARGET,
    "target_range_pct": [float(y.min()), float(y.max())],
    "cv": "5-fold GroupKFold grouped by Reference; no rows from a cited study cross train/test within a fold.",
    "seed": SEED, "models": all_results, "best_nonbaseline_by_rmse": best["model"],
    "caveats": [
        "This 2023 workbook has 8,908 raw rows and 82 reference groups; do not confuse it with the distinct 2026 8,715-record, 172-study corpus.",
        "The 2023 GitHub repository declares no license; do not redistribute the workbook.",
        "The thermodynamic filter is applied before grouped cross-validation, following the source model code; report both raw and retained row counts.",
        "Study-level split reduces within-paper leakage but does not establish prospective or plant validation.",
        "WGS is not methanol synthesis or RWGS; keep reaction family separate.",
        "Metrics are internal cross-validation results, not Sarv performance."
    ],
}
(OUT / "wgs_2023_groupcv_benchmark.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
if prediction_rows:
    pd.concat(prediction_rows, ignore_index=True).to_csv(OUT / "wgs_2023_groupcv_predictions.csv", index=False)
print(json.dumps({
    "raw_rows": payload["raw_workbook_shape"][0], "filtered_rows": payload["valid_rows_after_filter"],
    "removed": payload["rows_removed_above_equilibrium_or_invalid"],
    "studies": payload["study_groups_after_filter"], "features": payload["features_used"],
    "best": payload["best_nonbaseline_by_rmse"],
    "models": [{k: r[k] for k in ["model","mae","rmse","r2","spearman"]} for r in all_results],
    "license": payload["license"]
}, ensure_ascii=False, indent=2))
