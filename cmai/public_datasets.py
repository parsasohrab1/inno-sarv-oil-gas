"""دریافت و ثبت داده‌های عمومی کاتالیست با منشأ و دامنه کاربرد مستقل."""
from __future__ import annotations

import csv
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
        "title": "داده پژوهشی عملکرد کاتالیست در سنتز الکل‌های بالاتر — ETH Zurich",
        "kind": "داده آزمایشگاهی و محاسباتی",
        "url": "https://zenodo.org/api/records/11639494/files/Full_catalytic_performance_data.xlsx/content",
        "filename": "eth_full_catalytic_performance.xlsx",
        "expected_md5": "030937548443760586f5065f78729167",
        "domain": "سنتز الکل‌های بالاتر؛ مناسب غربالگری R&D در همین شیمی",
        "target_use": "غربالگری پژوهشی؛ داده‌های آزمایشگاهی و محاسباتی باید جداگانه تحلیل شوند",
        "source": "https://zenodo.org/records/11639494",
        "license": "مجوز دقیق باید از metadata رکورد بررسی شود",
        "citation": "Suvarna et al., ETH Zurich, Zenodo record 11639494 (2024), version 3",
    },
    {
        "id": "benzene-cyclohexene",
        "title": "داده آزمایشگاهی هیدروژناسیون انتخابی بنزن به سیکلوهگزن",
        "kind": "گردآوری آزمایش‌های منتشرشده",
        "url": "https://raw.githubusercontent.com/ttoono-takaki/Code-and-dataset/main/dataset%281%29.xlsx",
        "filename": "benzene_cyclohexene_178_experiments.xlsx",
        "expected_md5": None,
        "domain": "هیدروژناسیون انتخابی بنزن به سیکلوهگزن؛ شیمی متفاوت از واحد سرو",
        "target_use": "فقط پژوهش تبدیل، انتخاب‌پذیری و بازده در همین واکنش؛ جایگزین داده کاتالیست واحد صنعتی نیست",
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


def _local_research_dataset_cards():
    """Expose the additional locally archived research datasets in the same catalog."""
    from cmai.realdata import catalog as load_local_catalog

    module_names = {
        "twin": "دوقلوی دیجیتال",
        "performance": "عملکرد کاتالیست",
        "deactivation": "غیرفعال‌سازی و RUL",
        "optimize": "بهینه‌سازی",
        "rnd": "تحقیق و توسعه",
        "quality": "کیفیت",
        "regen": "احیا و بازیابی",
        "plants": "پایش فرایند",
        "economics": "اقتصاد",
    }
    cards = []
    for source in load_local_catalog()["sources"]:
        raw_paths = source.get("raw_data_paths") or (
            [source["raw_data_path"]] if source.get("raw_data_path") else []
        )
        existing_files = []
        all_raw_present = bool(raw_paths)
        total_bytes = 0
        for relative in raw_paths:
            path = ROOT / relative
            if path.is_file():
                existing_files.append(relative)
                total_bytes += path.stat().st_size
            elif path.is_dir():
                nested = [item for item in path.rglob("*") if item.is_file()]
                if nested:
                    existing_files.extend(
                        str(item.relative_to(ROOT)).replace("\\", "/") for item in nested
                    )
                    total_bytes += sum(item.stat().st_size for item in nested)
                else:
                    all_raw_present = False
            else:
                all_raw_present = False

        metadata_path = source.get("metadata_path")
        metadata_available = bool(metadata_path and (ROOT / metadata_path).is_file())
        downloaded = all_raw_present and bool(existing_files)
        if downloaded:
            status_label = "فایل خام دریافت و در ماژول مقصد جانمایی شده"
            status = "downloaded"
        elif metadata_available:
            status_label = "فقط فراداده موجود است؛ فایل خام دریافت نشده"
            status = "metadata_only"
        else:
            status_label = "فایل خام در مخزن محلی موجود نیست"
            status = "not_downloaded"

        doi = source.get("doi") or ""
        if doi.startswith("http://") or doi.startswith("https://"):
            source_url = doi
        elif doi and doi != "multiple":
            source_url = "https://doi.org/" + doi
        else:
            source_url = "https://github.com/parsasohrab1/inno-sarv-oil-gas/tree/main/data/real"

        modules = source.get("modules") or []
        module_labels = [module_names.get(item, item) for item in modules]
        cards.append({
            "id": source["id"],
            "title": source.get("title", source["id"]),
            "kind": "داده پژوهشی محلی / مرجع",
            "domain": "، ".join(module_labels),
            "target_use": source.get("note") or "برای پژوهش و اعتبارسنجی در دامنه داده؛ نه داده عملیاتی سرو.",
            "source": source_url,
            "license": source.get("license", "مجوز احراز نشده"),
            "citation": f"{source.get('title', source['id'])} — {doi}" if doi else source.get("title", source["id"]),
            "downloaded": downloaded,
            "bytes": total_bytes,
            "downloaded_at": None,
            "inspection": {
                "total_data_rows_across_sheets": source.get("rows", 0),
                "rows_label": source.get("rows_label") or ("فایل خام دریافت نشده؛ فقط فراداده موجود است" if metadata_available and not downloaded else None),
            },
            "status": status,
            "status_label": status_label,
            "files": existing_files,
            "modules": modules,
            "modules_fa": module_labels,
            "rows": source.get("rows", 0),
            "rows_label": source.get("rows_label") or ("فایل خام دریافت نشده؛ فقط فراداده موجود است" if metadata_available and not downloaded else None),
            "acquisition_status": source.get("acquisition_status"),
            "raw_data_paths": raw_paths,
            "metadata_path": metadata_path,
            "inventory_path": source.get("inventory_path"),
            "access_blocker": source.get("access_blocker"),
            "note": source.get("note"),
            "metadata_available": metadata_available,
        })
    return cards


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
    # Supplemental datasets are ingested by dedicated, checksum-verified workflows
    # or manually transcribed from an openly accessible paper; they are not XLSX.
    rwgs_dir = DATA_DIR / "rwgs_characterization"
    rwgs_manifest_path = rwgs_dir / "manifest.json"
    if rwgs_manifest_path.is_file():
        try:
            manifest = json.loads(rwgs_manifest_path.read_text(encoding="utf-8"))
            files = manifest.get("files", [])
            all_present = bool(files) and all((rwgs_dir / item["filename"]).is_file() for item in files)
            result.append({
                "id": "rwgs-characterization",
                "title": "مشخصه‌یابی کاتالیست‌های RWGS — XRD و SEM-EDS",
                "kind": "داده مشخصه‌یابی آزمایشگاهی",
                "domain": "کاتالیست‌های تبدیل معکوس گاز آب (RWGS)؛ داده ساختاری و تصویری، نه برچسب عملکرد صنعتی",
                "target_use": "پژوهش مشخصه‌یابی مواد و توسعه خط لوله تحلیل تصاویر/الگوها؛ بدون ادعای کنترل کیفیت بچ تولیدی",
                "source": manifest.get("source", "https://zenodo.org/records/13474908"),
                "license": manifest.get("license", "CC-BY-4.0"),
                "citation": "Zenodo record 13474908, Characterization datasets of RWGS catalysts",
                "downloaded": all_present,
                "bytes": sum(item.get("bytes", 0) for item in files),
                "downloaded_at": manifest.get("downloaded_at"),
                "inspection": None,
                "status": "downloaded" if all_present else "incomplete",
                "files": files,
            })
        except (ValueError, OSError, KeyError):
            pass

    regeneration_csv = DATA_DIR / "scr_regeneration_case_study.csv"
    if regeneration_csv.is_file():
        with regeneration_csv.open("r", encoding="utf-8-sig", newline="") as stream:
            row_count = sum(1 for _ in csv.DictReader(stream))
        result.append({
            "id": "scr-regeneration-case-study",
            "title": "مطالعه موردی احیای کاتالیست SCR",
            "kind": "داده آزمایشگاهی استخراج‌شده از مقاله",
            "domain": "کاتالیست SCR مسموم‌شده با Pb/As/فلزات قلیایی؛ شش وضعیت مرجع عملکرد و ترکیب اکسیدی",
            "target_use": "بنچمارک پژوهشی غیرتجاری برای مقایسه کاتالیست تازه/غیرفعال/احیاشده؛ نه مدل عمومی احیا",
            "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7301543/",
            "license": "محدود به استفاده غیرتجاری طبق مجوز اعلام‌شده مقاله؛ استفاده تجاری نیازمند بررسی/اجازه",
            "citation": "Li et al., ACS Omega (2020), DOI: 10.1021/acsomega.0c01283, Tables 2–3",
            "downloaded": True,
            "bytes": regeneration_csv.stat().st_size,
            "downloaded_at": None,
            "inspection": {"total_data_rows_across_sheets": row_count},
            "status": "downloaded",
        })

    local_research = _local_research_dataset_cards()
    result.extend(local_research)
    return {
        "datasets": result,
        "directory": "data/public_datasets/ و data/real/sources/",
        "training_policy": "داده‌های پژوهشی عمومی و محلی در این فهرست ثبت شده‌اند، اما خودکار وارد مدل عملیاتی نمی‌شوند؛ هر دامنه، واحد، مجوز و نوع داده باید جداگانه اعتبارسنجی شود.",
        "local_research_count": len(local_research),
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
