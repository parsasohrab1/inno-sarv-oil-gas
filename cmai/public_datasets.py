"""دریافت و ثبت داده‌های عمومی کاتالیست با منشأ و دامنه کاربرد مستقل."""
from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "public_datasets"
REGISTRY_PATH = DATA_DIR / "registry.json"

DATASETS = [
    {
        "id": "eth-higher-alcohols",
        "title": "ETH Zurich — Higher alcohol synthesis catalyst performance",
        "kind": "experimental_and_computational",
        "url": "https://zenodo.org/api/records/11639494/files/Full_catalytic_performance_data.xlsx/content",
        "filename": "eth_full_catalytic_performance.xlsx",
        "expected_md5": "030937548443760586f5065f78729167",
        "domain": "سنتز الکل‌های بالاتر؛ مناسب غربالگری R&D در همین شیمی",
        "target_use": "R&D screening; keep experimental and computational rows separated",
        "source": "https://zenodo.org/records/11639494",
        "license": "مجوز دقیق باید از metadata رکورد بررسی شود",
        "citation": "Suvarna et al., ETH Zurich, Zenodo record 11639494 (2024), version 3",
    },
    {
        "id": "benzene-cyclohexene",
        "title": "Experimental benzene-to-cyclohexene hydrogenation dataset",
        "kind": "experimental_literature_compilation",
        "url": "https://raw.githubusercontent.com/ttoono-takaki/Code-and-dataset/main/dataset%281%29.xlsx",
        "filename": "benzene_cyclohexene_178_experiments.xlsx",
        "expected_md5": None,
        "domain": "هیدروژناسیون انتخابی بنزن به سیکلوهگزن؛ شیمی متفاوت از واحد سرو",
        "target_use": "Domain-specific conversion/selectivity/yield research only; not a plant catalyst proxy",
        "source": "https://doi.org/10.57760/sciencedb.27385",
        "license": "مجوز دقیق باید از مخزن/رکورد داده بررسی شود",
        "citation": "Sun & Zhang, Experimental dataset for selective hydrogenation of benzene to cyclohexene, Science Data Bank (2025)",
    },
]


def _load_registry():
    if REGISTRY_PATH.exists():
        try:
            return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            pass
    return {}


def _inspect_xlsx(path: Path):
    wb = load_workbook(path, read_only=True, data_only=True)
    sheets = []
    total_rows = 0
    is_eth = path.name.startswith("eth_")
    for ws in wb.worksheets:
        iterator = ws.iter_rows(values_only=True)
        next(iterator, None)  # first header row
        if is_eth:
            next(iterator, None)  # second-level header row in ETH workbooks
        rows = 0
        blank_rows = 0
        for row in iterator:
            if any(value is not None and (not isinstance(value, str) or value.strip()) for value in row):
                rows += 1
            else:
                blank_rows += 1
        sheets.append({
            "name": ws.title,
            "rows_excluding_headers": rows,
            "header_rows": 2 if is_eth else 1,
            "blank_rows": blank_rows,
            "columns": ws.max_column,
        })
        total_rows += rows
    wb.close()
    return {"sheets": sheets, "total_data_rows_across_sheets": total_rows}


def list_datasets():
    saved = _load_registry()
    result = []
    for item in DATASETS:
        state = saved.get(item["id"], {})
        path = DATA_DIR / item["filename"]
        entry = {k: v for k, v in item.items() if k != "url"}
        entry.update({
            "downloaded": path.is_file(),
            "bytes": path.stat().st_size if path.is_file() else 0,
            "downloaded_at": state.get("downloaded_at"),
            "md5": state.get("md5"),
            "inspection": state.get("inspection"),
            "status": "downloaded" if path.is_file() else "not_downloaded",
        })
        result.append(entry)
    return {
        "datasets": result,
        "directory": "data/public_datasets/",
        "training_policy": "این فایل‌ها خودکار وارد مدل عملیاتی/شبیه‌سازی موجود نمی‌شوند؛ هر دامنه و نوع داده باید جداگانه اعتبارسنجی شود.",
    }


def refresh_datasets():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    saved = _load_registry()
    results = []
    for item in DATASETS:
        target = DATA_DIR / item["filename"]
        temp = target.with_name(f"{target.stem}.part{target.suffix}")
        try:
            request = urllib.request.Request(item["url"], headers={"User-Agent": "CatalystMindAI/1.0"})
            digest = hashlib.md5()
            with urllib.request.urlopen(request, timeout=90) as response, temp.open("wb") as stream:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    stream.write(chunk)
                    digest.update(chunk)
            actual_md5 = digest.hexdigest()
            expected = item.get("expected_md5")
            if expected and actual_md5.lower() != expected.lower():
                raise ValueError(f"MD5 mismatch: expected {expected}, got {actual_md5}")
            inspection = _inspect_xlsx(temp)
            temp.replace(target)
            saved[item["id"]] = {
                "downloaded_at": datetime.now(timezone.utc).isoformat(),
                "md5": actual_md5,
                "inspection": inspection,
            }
            results.append({"id": item["id"], "ok": True, "inspection": inspection, "md5": actual_md5})
        except Exception as exc:
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass
            results.append({"id": item["id"], "ok": False, "error": str(exc)[:500]})
    REGISTRY_PATH.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"results": results, **list_datasets()}
