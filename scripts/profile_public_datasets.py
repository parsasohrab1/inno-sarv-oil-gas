"""Profile public catalyst workbooks; do not fit predictive models before target review."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "public_datasets"
OUT = ROOT / "reports" / "public_dataset_profiles.json"

def profile(path: Path) -> dict:
    wb = load_workbook(path, read_only=True, data_only=True)
    result = {"file": path.name, "sheets": []}
    for ws in wb.worksheets:
        it = ws.iter_rows(values_only=True)
        header = next(it, ())
        headers = [str(v).strip() if v is not None else f"column_{i+1}" for i, v in enumerate(header)]
        stats = [{"name": h, "non_empty": 0, "numeric": 0, "text": 0, "unique_preview": []} for h in headers]
        seen = [set() for _ in headers]
        n = blank = duplicates = 0
        fingerprints = set()
        for row in it:
            if not any(v is not None for v in row):
                blank += 1
                continue
            n += 1
            fp = tuple(str(v) if v is not None else None for v in row)
            if fp in fingerprints:
                duplicates += 1
            fingerprints.add(fp)
            for i, stat in enumerate(stats):
                v = row[i] if i < len(row) else None
                if v is None or (isinstance(v, str) and not v.strip()):
                    continue
                stat["non_empty"] += 1
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    stat["numeric"] += 1
                else:
                    stat["text"] += 1
                if len(seen[i]) < 20:
                    seen[i].add(str(v).strip())
        for i, stat in enumerate(stats):
            stat["missing"] = n - stat["non_empty"]
            stat["unique_preview"] = sorted(seen[i])[:10]
        result["sheets"].append({"name": ws.title, "rows": n, "columns": len(headers),
                                 "duplicate_rows": duplicates, "blank_rows": blank,
                                 "columns_profile": stats})
    wb.close()
    return result

def main():
    files = sorted(DATA.glob("*.xlsx"))
    if not files:
        raise SystemExit("No public XLSX datasets found")
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "purpose": "schema and data-quality profiling only; not model validation",
        "datasets": [profile(p) for p in files],
        "model_training_status": "blocked_pending_target_and_provenance_review",
        "limitations": [
            "Public research datasets are not Sarv plant data.",
            "Do not combine distinct reaction chemistries into one supervised model.",
            "Separate experimental from computational records before model fitting.",
            "Confirm experiment identity, units, target definitions and license."
        ]
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} for {len(files)} workbooks")

if __name__ == "__main__":
    main()
