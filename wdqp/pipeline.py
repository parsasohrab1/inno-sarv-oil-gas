"""ساخت کارگاه، آموزش مدل و گزارش TRL 5."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np

from wdqp.db import DB_PATH, load_records, save_records
from wdqp.engine import attach_predictions, evaluate, fit_model
from wdqp.simulator import TEST_FROM, generate

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODEL_PATH = DATA / "model.joblib"
REPORT_PATH = DATA / "trl5_report.json"
CACHE_VERSION = "wdqp-trl5-3"


def _sanitize(value):
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(v) for v in value]
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def build(seed: int = 14) -> tuple[list[dict], object, dict]:
    records = generate(seed)
    model = fit_model(records)
    attach_predictions(model, records)
    report = _sanitize(evaluate(model, records))
    report["seed"] = seed
    report["test_from_campaign"] = TEST_FROM
    report["cache_version"] = CACHE_VERSION
    return records, model, report


def prepare(seed: int = 14, use_cache: bool = True) -> tuple[list[dict], object, dict]:
    DATA.mkdir(parents=True, exist_ok=True)
    version_path = DATA / "cache_version.txt"
    cache_ok = (
        use_cache
        and MODEL_PATH.exists()
        and REPORT_PATH.exists()
        and DB_PATH.exists()
        and version_path.exists()
        and version_path.read_text(encoding="utf-8").strip() == CACHE_VERSION
    )
    if cache_ok:
        model = joblib.load(MODEL_PATH)
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        records = load_records()
        return records, model, report

    records, model, report = build(seed)
    save_records(records)
    joblib.dump(model, MODEL_PATH)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    version_path.write_text(CACHE_VERSION, encoding="utf-8")
    return records, model, report
