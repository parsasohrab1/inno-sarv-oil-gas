"""بارگذاری و نرمال‌سازی دادهٔ واقعی عمومی برای اعتبارسنجی TRL 5."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "real" / "sources"
DERIVED = ROOT / "data" / "real" / "derived"


def _num(value):
    if value is None:
        return None
    text = str(value).strip().replace(",", ".")
    if text in {"", "NA", "N/A", "na", "None", "-"}:
        return None
    text = re.sub(r"[^0-9eE+\-\.]", "", text)
    if text in {"", "+", "-", ".", "+.", "-."}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def load_themecat():
    path = SRC / "TheMeCat_v1.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    out = []
    for index, row in enumerate(rows):
        temperature_c = _num(row.get("temperature_k"))
        pressure = _num(row.get("pressure_bar"))
        ratio = _num(row.get("pH2_pCO2_ratio"))
        conversion = _num(row.get("CO2_conversion"))
        selectivity = _num(row.get("selectivity_CH3OH"))
        if None in (temperature_c, pressure, ratio, conversion, selectivity):
            continue
        temperature_c = temperature_c - 273.15
        bet = _num(row.get("catalyst_surface_area_m2_g"))
        metal = _num(row.get("active_1_percent"))
        pore = _num(row.get("mean_pore_diameter_nm"))
        sty = _num(row.get("STY_g_per_gcath"))
        ghsv = _num(row.get("GHSV_nlph_gcat"))
        name = (row.get("catalyst_name") or "").strip()
        out.append({
            "id": f"TM-{index:04d}",
            "source": "TheMeCat",
            "family": "MEOH",
            "reference": row.get("reference") or row.get("\ufeffreference") or "",
            "catalyst": name,
            "active": row.get("active_comp_1") or "",
            "temperature": temperature_c,
            "pressure": pressure,
            "ratio": ratio,
            "bet": bet,
            "metal": metal,
            "pore": pore,
            "ghsv": ghsv,
            "conversion": conversion / 100.0 if conversion > 1.5 else conversion,
            "selectivity": selectivity / 100.0 if selectivity > 1.5 else selectivity,
            "sty": sty,
            "has_bet": bet is not None,
            "support_al": 1.0 if "Al2O3" in name else 0.0,
            "support_zr": 1.0 if "ZrO2" in name else 0.0,
            "support_zn": 1.0 if "ZnO" in name else 0.0,
        })
    return out


def load_msr_results():
    path = SRC / "msr_csm_results.csv"
    text = path.read_text(encoding="latin-1")
    lines = [line for line in text.splitlines() if line.strip()]
    rows = []
    header = None
    block = None
    for line in lines:
        cells = line.split(";")
        if cells[0].startswith("CSM") or cells[0].startswith("Pellet"):
            block = cells[0].strip()
            header = None
            continue
        if "T /" in cells[0] or cells[0].startswith("T "):
            header = cells
            continue
        if header is None or not cells[0].strip():
            continue
        temperature = _num(cells[0])
        flow = _num(cells[1])
        conversion = _num(cells[2])
        selectivity = _num(cells[3])
        if None in (temperature, flow, conversion, selectivity):
            continue
        rows.append({
            "id": f"MSR-{len(rows):03d}",
            "source": "MSR-CSM",
            "family": "H2-SR",
            "block": block or "CSM",
            "temperature": temperature,
            "flow": flow,
            "conversion": conversion,
            "selectivity": selectivity,
            "co_frac": _num(cells[6]) if len(cells) > 6 else None,
            "ch4_frac": _num(cells[7]) if len(cells) > 7 else None,
        })
    return rows


def load_msr_longterm(max_points=400):
    path = SRC / "msr_csm_longterm.dat"
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    points = []
    for line in lines:
        if not line or line.startswith("Hydrogen") or line.startswith("%") or "Pkt" in line:
            continue
        parts = line.split("\t")
        if len(parts) < 8:
            continue
        tos_h = _num(parts[6])
        conversion = _num(parts[7])
        if tos_h is None or conversion is None:
            continue
        points.append({
            "tos_h": tos_h,
            "conversion": conversion / 100.0 if conversion > 1.5 else conversion,
            "h2": _num(parts[0]),
            "co2": _num(parts[1]),
            "co": _num(parts[2]),
            "ch4": _num(parts[3]),
        })
    if len(points) <= max_points:
        return points
    step = max(1, len(points) // max_points)
    return points[::step][:max_points]


def load_ni_tos():
    path = SRC / "ni_methanation_fig4.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    out = []
    for row in rows:
        out.append({
            "catalyst": row["Catalyst"],
            "tos_h": float(row["Time_h"]),
            "conversion": float(row["Conversion"]),
            "selectivity": float(row["Selectivity"]),
            "source": "Ni-methanation",
            "family": "H2-SR",
        })
    return out


def load_ni_temperature():
    path = SRC / "ni_methanation_fig5.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    out = []
    mapping = {
        "NiCeO2": ("Conversion_CO2_NiCeO2", "Selectivity_CH4_NiCeO2"),
        "NiZrO2": ("Conversion_CO2_NiZrO2", "Selectivity_CH4_NiZrO2"),
        "NiAl2O3": ("Conversion_CO2_NiAl2O3", "Selectivity_CH4_NiAl2O3"),
        "NiSiO2": ("Conversion_CO2_NiSiO2", "Selectivity_CH4_NiSiO2"),
    }
    for index, row in enumerate(rows):
        temperature = _num(row.get("Temperature_K"))
        if temperature is None:
            continue
        for catalyst, (conv_key, sel_key) in mapping.items():
            conversion = _num(row.get(conv_key))
            selectivity = _num(row.get(sel_key))
            if conversion is None:
                continue
            out.append({
                "id": f"NI-T-{index}-{catalyst}",
                "catalyst": catalyst,
                "temperature": temperature - 273.15,
                "conversion": max(0.0, conversion),
                "selectivity": selectivity if selectivity is not None else None,
                "source": "Ni-methanation",
                "family": "H2-SR",
            })
    return out


def load_pd_tos():
    folder = SRC / "pd_ceo2_tos"
    out = []
    for path in sorted(folder.glob("Pd*_data.csv")):
        name = path.stem  # PdCubes360_data
        match = re.match(r"Pd(Cubes|Octs|Rods)(\d+)_data", name)
        if not match:
            continue
        shape, temperature = match.group(1), int(match.group(2))
        text = path.read_text(encoding="utf-8-sig")
        for line in text.splitlines():
            if not line.strip():
                continue
            left, right = line.split(",", 1)
            tos_h = _num(left)
            conversion = _num(right)
            if tos_h is None or conversion is None:
                continue
            out.append({
                "catalyst": f"Pd{shape}",
                "shape": shape,
                "temperature": float(temperature),
                "tos_h": tos_h,
                "conversion": conversion / 100.0,
                "source": "Pd-CeO2-TOS",
                "family": "H2-SR",
            })
    return out


def catalog():
    themecat = load_themecat()
    msr = load_msr_results()
    longterm = load_msr_longterm()
    ni_tos = load_ni_tos()
    ni_t = load_ni_temperature()
    pd_tos = load_pd_tos()
    dme_files = [
        SRC / "dme_experimental_data_kinetic_studies.csv",
        SRC / "methanol_synthesis_extended_T.csv",
        SRC / "dme_synthesis_extended_T.csv",
        SRC / "tandem_catalyst_configuration_comparison.csv",
        SRC / "tandem_stirrer_speed_effect.csv",
    ]
    dme_rows = 0
    for dme_file in dme_files:
        with dme_file.open(encoding="utf-8") as handle:
            dme_rows += sum(1 for _ in csv.DictReader(handle))
    return {
        "sources": [
            {
                "id": "TheMeCat",
                "title": "پایگاه تبدیل حرارتی CO2 به متانول",
                "doi": "10.5281/zenodo.17085762",
                "license": "CC BY 4.0",
                "rows": len(themecat),
                "modules": ["performance", "rnd", "optimize", "twin"],
                "acquisition_status": "downloaded_and_mapped",
                "raw_data_path": "data/real/sources/TheMeCat_v1.csv",
            },
            {
                "id": "MSR-CSM",
                "title": "ریفرمینگ بخار متانول روی میکسر ایستا",
                "doi": "10.5281/zenodo.16569478",
                "license": "CC BY 4.0",
                "rows": len(msr) + len(longterm),
                "modules": ["performance", "deactivation", "twin"],
                "acquisition_status": "downloaded_and_mapped",
                "raw_data_paths": ["data/real/sources/msr_csm_results.csv", "data/real/sources/msr_csm_longterm.dat"],
            },
            {
                "id": "Ni-methanation",
                "title": "متاناسیون CO2 روی نیکل با پایه‌های مختلف",
                "doi": "10.5281/zenodo.20543348",
                "license": "CC BY 4.0",
                "rows": len(ni_tos) + len(ni_t),
                "modules": ["plants", "deactivation", "performance"],
                "acquisition_status": "downloaded_and_mapped",
                "raw_data_paths": ["data/real/sources/ni_methanation_fig4.csv", "data/real/sources/ni_methanation_fig5.csv"],
            },
            {
                "id": "Pd-CeO2-TOS",
                "title": "غیرفعال‌شدن Pd/CeO2 در اکسایش متان",
                "doi": "10.4121/f61835a1-eb88-4c77-9f4a-300fd75604e5",
                "license": "CC BY 4.0",
                "rows": len(pd_tos),
                "modules": ["deactivation", "plants"],
                "acquisition_status": "downloaded_and_mapped",
                "raw_data_path": "data/real/sources/pd_ceo2_tos/",
            },
            {
                "id": "Methanol-ML-1234",
                "title": "داده پژوهشی پیش‌بینی STY متانول و ویژگی‌های ساخت کاتالیست",
                "doi": "10.5281/zenodo.6475435",
                "license": "CC BY 4.0",
                "rows": 1234,
                "modules": ["performance", "optimize", "rnd", "quality"],
                "acquisition_status": "downloaded_and_mapped",
                "raw_data_path": "data/real/sources/Curated data_1234 datapoints.xlsx",
            },
            {
                "id": "DME-Berty-type",
                "title": "آزمایش‌های Berty-type سنتز متانول، DME و واکنش ترکیبی",
                "doi": "10.14279/depositonce-26843",
                "license": "CC BY 4.0",
                "rows": dme_rows,
                "modules": ["twin", "performance", "optimize"],
                "note": "181 نقطه اصلی + 50 آزمایش تکمیلی؛ 27 مرجع تعادل. داده steady-state reconciled است، نه قرائت خام ابزار. این منبع Berty-type مستقل از مخزن Berty-CZA مؤسسه Max Planck/Edmond است.",
                "acquisition_status": "downloaded_and_mapped",
                "raw_data_paths": [
                    "data/real/sources/dme_experimental_data_kinetic_studies.csv",
                    "data/real/sources/methanol_synthesis_extended_T.csv",
                    "data/real/sources/dme_synthesis_extended_T.csv",
                    "data/real/sources/tandem_catalyst_configuration_comparison.csv",
                    "data/real/sources/tandem_stirrer_speed_effect.csv",
                ],
            },
            {
                "id": "WGS-Chattoraj-2023-LOCAL",
                "title": "داده WGS کاتالیست‌های فلزات نجیب — نسخه محلی 2023",
                "doi": "10.1021/acscatal.3c04467",
                "license": "مجوز در مخزن GitHub اعلام نشده؛ فقط نسخه محلی پژوهشی، بازتوزیع مجاز فرض نمی‌شود",
                "rows": 8397,
                "modules": ["optimize"],
                "note": "فایل خام 8,908 ردیف/82 منبع؛ پس از فیلتر تعادل ترمودینامیکی 8,397 ردیف؛ 97 ویژگی؛ اعتبارسنجی GroupKFold بر اساس Reference. مستقل از مجموعه 8,715 رکوردی مقاله 2026 و مستقل از داده عملیاتی سرو.",
                "acquisition_status": "local_copy_license_unverified",
                "raw_data_path": "data/real/sources/WGS_dataset_Chattoraj_2023.xlsx",
            },
            {
                "id": "Tennessee-Eastman-Partial",
                "title": "زیرمجموعه شبیه‌سازی فرایند برای پایش و تشخیص خطا",
                "doi": "https://github.com/anasouzac/new_tep_datasets",
                "license": "مجوز بازتوزیع این نسخه محلی تأیید نشده است",
                "rows": 27103,
                "modules": ["plants"],
                "acquisition_status": "local_copy_license_unverified",
                "raw_data_path": "data/real/sources/tep_python_1year.csv",
                "note": "فایل محلی 27,103 ردیف قابل استفاده دارد؛ README مخزن 175,200 ردیف را اعلام می‌کند. این نسخه زیرمجموعه است، نه کل دیتاست.",
            },
            {
                "id": "Regeneration-Literature",
                "title": "شواهد ساختاریافته ادبیات احیا و بازیابی فعالیت کاتالیست",
                "doi": "multiple",
                "license": "استناد به مقالات اصلی؛ داده آموزشی تجمیع نشده",
                "rows": 6,
                "modules": ["regen"],
                "acquisition_status": "curated_literature_evidence",
                "raw_data_path": "data/real/derived/regeneration_literature_evidence.csv",
            },
            {
                "id": "CatCost-1.1.1",
                "title": "پایگاه مرجع هزینه ساخت و بهره‌برداری کاتالیست (CatCost)",
                "doi": "https://catcost.chemcatbio.org/downloads",
                "license": "CatCost software ©2018-21 Alliance for Energy Innovation LLC؛ استفاده از spreadsheet فقط داخلی و غیرتجاری، بازتوزیع ممنوع و استفاده تجاری نیازمند مجوز است.",
                "rows": 0,
                "rows_label": "۱۸ شیت؛ ۷۱٬۵۱۵ سلول پُرشده؛ ۱۵٬۹۴۱ فرمول",
                "modules": ["economics"],
                "acquisition_status": "local_only_not_redistributable",
                "raw_data_path": "data/real/sources/CatCost_v1-1-1.xlsx",
                "inventory_path": "data/real/derived/catcost_workbook_inventory.json",
                "note": "این workbook فقط در نسخه محلی موجود است و به مخزن عمومی منتقل نمی‌شود؛ استفاده آن طبق شرایط ناشر داخلی و غیرتجاری است. مرجع ساختار هزینه است، نه هزینه واقعی سایت سرو؛ استفاده تجاری نیازمند مجوز و داده‌های واقعی سایت است.",
            },
            {
                "id": "Berty-Edmond-PENDING",
                "title": "داده خام Berty CZA از Edmond — فایل‌ها هنوز دریافت نشده‌اند",
                "doi": "10.17617/3.ANXNFF",
                "license": "فراداده B2FIND مقدار OpenAccess=true را گزارش می‌کند؛ اما CKAN package_show مقدار isopen=false، license خالی و resources=0 دارد؛ مجوز فایل و دسترسی باینری احراز نشده",
                "rows": 0,
                "modules": ["twin", "deactivation"],
                "acquisition_status": "metadata_downloaded_raw_files_blocked",
                "metadata_path": "data/real/sources/metadata/berty_edmond_b2find_package_show.json",
                "access_blocker": "درخواست فایل از Edmond با خطای HTTP 403 روبه‌رو شد و B2FIND نیز هیچ منبع قابل دانلودی فهرست نمی‌کند.",
                "expected_files": ["DataInfo.csv", "Inlet files", "Outlet files"],
            },
            {
                "id": "WGS-8715-PENDING",
                "title": "مجموعه WGS با 8,715 رکورد — فقط معرفی‌شده در مقاله، فایل خام دریافت نشده",
                "doi": "10.1016/j.jiec.2026.06.008",
                "license": "فایل خام و مجوز بازتوزیع احراز نشده؛ مقاله/فراداده عمومی به‌تنهایی مجوز بازتوزیع دیتاست را اثبات نمی‌کند",
                "rows": 0,
                "modules": ["optimize"],
                "acquisition_status": "bibliographic_metadata_downloaded_dataset_not_found",
                "metadata_path": "data/real/sources/metadata/wgs_8715_crossref_metadata.json",
                "access_blocker": "در صفحه ناشر، رکورد EPFL و جست‌وجوی مخازن Figshare و Zenodo فایل خام یا پیوست داده قابل دریافت پیدا نشد.",
                "next_action": "فایل خام ۸٬۷۱۵ ردیفی، فرهنگ داده، منشأ هر مطالعه و مجوز استفاده هنوز در دسترس نیست؛ فعلاً از داده جایگزین ۲۰۲۳ استفاده شود.",
            },
        ],
        "counts": {
            "themecat": len(themecat),
            "msr_results": len(msr),
            "msr_longterm": len(longterm),
            "ni_tos": len(ni_tos),
            "ni_temperature": len(ni_t),
            "pd_tos": len(pd_tos),
            "methanol_ml_curated": 1234,
            "dme_berty_type": 231,
            "dme_equilibrium_refs": 27,
            "wgs_chattoraj_2023_raw": 8908,
            "wgs_chattoraj_2023_thermodynamic_filtered": 8397,
            "wgs_chattoraj_2023_study_groups": 82,
            "tep_monitoring_usable": 27103,
            "regeneration_literature": 6,
            "catcost_sheets": 18,
            "catcost_populated_cells": 71515,
            "catcost_formula_cells": 15941,
        },
    }


def write_derived():
    DERIVED.mkdir(parents=True, exist_ok=True)
    payload = {
        "catalog": catalog(),
        "themecat_sample": load_themecat()[:120],
        "msr_results": load_msr_results(),
        "msr_longterm": load_msr_longterm(180),
        "ni_temperature": load_ni_temperature(),
        "pd_summary": _pd_summary(load_pd_tos()),
        "ni_tos_summary": _ni_summary(load_ni_tos()),
    }
    (DERIVED / "real_catalog.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def _pd_summary(rows):
    summary = []
    keys = sorted({(row["shape"], row["temperature"]) for row in rows})
    for shape, temperature in keys:
        subset = [row for row in rows if row["shape"] == shape and row["temperature"] == temperature]
        subset = sorted(subset, key=lambda item: item["tos_h"])
        if len(subset) < 5:
            continue
        first = subset[0]["conversion"]
        last = subset[-1]["conversion"]
        summary.append({
            "shape": shape,
            "temperature": temperature,
            "points": len(subset),
            "conversion_start": first,
            "conversion_end": last,
            "drop": first - last,
            "tos_end": subset[-1]["tos_h"],
        })
    summary.sort(key=lambda item: -item["drop"])
    return summary


def _ni_summary(rows):
    summary = []
    for catalyst in sorted({row["catalyst"] for row in rows}):
        subset = sorted([row for row in rows if row["catalyst"] == catalyst], key=lambda item: item["tos_h"])
        summary.append({
            "catalyst": catalyst,
            "points": len(subset),
            "conversion_start": subset[0]["conversion"],
            "conversion_end": subset[-1]["conversion"],
            "selectivity_end": subset[-1]["selectivity"],
            "tos_end": subset[-1]["tos_h"],
        })
    return summary
