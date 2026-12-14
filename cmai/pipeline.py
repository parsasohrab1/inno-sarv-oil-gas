"""ساخت کارگاه، آموزش و کش مدل نمایش."""

import json
from pathlib import Path

import joblib
import numpy as np

from cmai.engine import CatalystMind, attach, economics, evaluate, plant_board, public_copy
from cmai.simulator import generate

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CACHE_VERSION = "cmai-sim-2"
MODEL_PATH = DATA / "cmai_model.joblib"
REPORT_PATH = DATA / "simulation_report.json"
VERSION_PATH = DATA / "cache_version.txt"


def _sanitize(value):
    if isinstance(value, dict):
        return {key: _sanitize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_sanitize(item) for item in value]
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def build(seed=14):
    batches, charges = generate(seed)
    model = CatalystMind(seed).fit(batches, charges)
    attach(model, batches, charges)
    report = evaluate(model, batches, charges)
    report["economics"] = economics(charges)
    report["plants"] = plant_board(charges)
    report = _sanitize(report)
    DATA.mkdir(parents=True, exist_ok=True)
    payload = {
        "model": model,
        "batches": [_sanitize(public_copy(row)) for row in batches],
        "charges": [_sanitize(public_copy(row)) for row in charges],
        "report": report,
    }
    joblib.dump(payload, MODEL_PATH)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    VERSION_PATH.write_text(CACHE_VERSION, encoding="utf-8")
    from cmai.db import save
    save(payload["batches"], payload["charges"])
    return payload


def prepare(seed=14, use_cache=True):
    if use_cache and VERSION_PATH.exists() and VERSION_PATH.read_text(encoding="utf-8").strip() == CACHE_VERSION and MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    return build(seed)
