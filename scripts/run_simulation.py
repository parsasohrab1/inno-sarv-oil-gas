"""اجرای پنج دانه و نوشتن شواهد شبیه‌سازی اولیه."""

import json
from pathlib import Path

from cmai.engine import CatalystMind, attach, evaluate
from cmai.report_md import render_evidence
from cmai.simulator import generate

ROOT = Path(__file__).resolve().parents[1]
SEEDS = [14, 21, 28, 35, 42]


def main():
    reports = []
    for seed in SEEDS:
        batches, charges = generate(seed)
        model = CatalystMind(seed).fit(batches, charges)
        attach(model, batches, charges)
        report = evaluate(model, batches, charges)
        reports.append(report)
        print(seed, "PASS" if report["passed"] else "FAIL", {key: round(value, 3) if isinstance(value, float) else value for key, value in report["metrics"].items()})
    failed = [report["seed"] for report in reports if not report["passed"]]
    out = ROOT / "results"
    out.mkdir(parents=True, exist_ok=True)
    (out / "simulation_seeds.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
    docs = ROOT / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "SIMULATION-EVIDENCE.md").write_text(render_evidence(reports), encoding="utf-8")
    print("SEEDS_FAIL", failed)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
