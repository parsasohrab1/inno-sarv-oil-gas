"""اجرای پنج دانه و نوشتن شواهد TRL 5."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from wdqp.engine import attach_predictions, evaluate, fit_model
from wdqp.pipeline import _sanitize
from wdqp.protocol import GATES, THRESHOLDS
from wdqp.report_md import render_evidence
from wdqp.simulator import generate

SEEDS = (14, 21, 28, 35, 42)


def main() -> None:
    reports = []
    for seed in SEEDS:
        records = generate(seed)
        model = fit_model(records)
        attach_predictions(model, records)
        report = _sanitize(evaluate(model, records))
        report["seed"] = seed
        reports.append(report)
        print(f"SEED_DONE {seed} {'PASS' if report['passed'] else 'FAIL'}", flush=True)

    results = ROOT / "results"
    docs = ROOT / "docs"
    results.mkdir(parents=True, exist_ok=True)
    docs.mkdir(parents=True, exist_ok=True)
    payload = {
        "seeds": SEEDS,
        "thresholds": THRESHOLDS,
        "gates": [name for name, _mode in GATES],
        "reports": reports,
    }
    (results / "trl5_seeds.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (docs / "TRL5-EVIDENCE.md").write_text(render_evidence(reports), encoding="utf-8")
    failed = [r["seed"] for r in reports if not r["passed"]]
    print(f"SEEDS_FAIL {failed}", flush=True)


if __name__ == "__main__":
    main()
