from __future__ import annotations
import csv, json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "src" / "moduleEvidence.json"

def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))

def main():
    catalog_doc = load("data/real/derived/real_catalog.json")
    maturity = load("data/real/derived/research_maturity_report.json")
    simulation = load("data/simulation_report.json")
    model_bench = load("data/real/derived/model_benchmark_report.json")
    catcost = load("data/real/derived/catcost_workbook_inventory.json")
    catalog = catalog_doc["catalog"]
    regen_path = ROOT / "data/real/derived/regeneration_literature_evidence.csv"
    with regen_path.open(encoding="utf-8-sig", newline="") as f:
        regeneration = list(csv.DictReader(f))
    for row in regeneration:
        for key in ("recovery_min_pct", "recovery_max_pct"):
            row[key] = float(row[key]) if row[key] else None
    sources = catalog.get("sources", [])
    for source in sources:
        if source.get("id") == "CatCost-1.1.1":
            source["acquisition_status"] = "local_only_not_redistributable"
            source["license"] = "فقط استفاده داخلی و غیرتجاری؛ بازتوزیع ممنوع؛ استفاده تجاری نیازمند مجوز جداگانه. این فایل در مخزن عمومی قرار نمی‌گیرد."
    safe_models = dict(maturity.get("models", {}))
    # WGS 2023 is a local research copy with no declared redistribution licence.
    # Keep its presence and limitation in the dataset catalogue, not its derived metrics.
    safe_models.pop("wgs_optimization", None)
    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "regeneration": {
            "records": regeneration,
            "source_count": len(regeneration),
            "status": "literature_evidence_only",
            "note": "These are reported findings from separate catalyst systems; not a universal regeneration model or SARV operating data.",
        },
        "plants": {
            "ni_tos_summary": catalog_doc.get("ni_tos_summary", []),
            "pd_tos_summary": catalog_doc.get("pd_summary", []),
            "tep": maturity.get("models", {}).get("plant_monitoring", {}),
            "customer_data_connected": False,
            "note": "Ni/Pd are published laboratory time-on-stream datasets. TEP is a process simulation benchmark. No SARV historian/SCADA data is connected.",
        },
        "economics": {
            "catcost": {"sheet_count": catcost.get("sheet_count"), "formula_count": catcost.get("formula_count"), "cell_count": catcost.get("cell_count"), "sheets": [s.get("name") for s in catcost.get("sheets", [])]},
            "simulation": simulation.get("economics", {}),
            "model_status": maturity.get("models", {}).get("economics", {}),
            "note": "CatCost is an internal non-commercial reference workbook; no SARV-specific costs or financial outputs are available. The relative figures below are synthetic simulation indices, not currency.",
        },
        "simulation": {
            "seed": simulation.get("seed"),
            "metrics": simulation.get("metrics", {}),
            "gates": simulation.get("gates", []),
            "summary": simulation.get("summary", {}),
            "passed": simulation.get("passed"),
            "note": "Synthetic seeded test-bench evidence only. These metrics must not be interpreted as measured plant performance, model validation on customer data, or TRL 5 evidence.",
        },
        "benchmark": {
            "vendors": [
                {"name":"Clariant CLARITY Prime","performance":"documented","live_data":"documented","digital_twin":"partial","rnd":"not_publicly_established","qc":"not_publicly_established","lifecycle":"documented","source":"https://www.clariant.com/en/Corporate/News/2024/03/Clariant-launches-CLARITY-Prime"},
                {"name":"Topsoe Connected Services / ClearView","performance":"documented","live_data":"documented","digital_twin":"partial","rnd":"partial","qc":"not_publicly_established","lifecycle":"documented","source":"https://www.topsoe.com/solutions/services/connected-services"},
                {"name":"AspenTech Aspen OnLine","performance":"documented","live_data":"documented","digital_twin":"documented","rnd":"not_publicly_established","qc":"not_publicly_established","lifecycle":"partial","source":"https://aspentech.com/en/products/pages/aspen-online"},
                {"name":"KBC Petro-SIM Reactor Suite","performance":"documented","live_data":"partial","digital_twin":"documented","rnd":"partial","qc":"not_publicly_established","lifecycle":"partial","source":"https://www.kbc.global/process-optimization/technology/simulation-software/petro-sim-reactor-suite/"},
                {"name":"Honeywell UOP / Plant Cognition","performance":"documented","live_data":"partial","digital_twin":"documented","rnd":"partial","qc":"documented","lifecycle":"documented","source":"https://www.honeywell.com/us/en/solutions/catalysts"},
                {"name":"CatalystMind AI (current prototype)","performance":"simulation_only","live_data":"not_connected","digital_twin":"simulation_only","rnd":"simulation_only","qc":"simulation_only","lifecycle":"simulation_only","source":"https://github.com/parsasohrab1/inno-sarv-oil-gas"},
            ],
            "note": "Desktop review of public product materials. This is a feature-presence comparison, not a measured accuracy, price, or performance ranking.",
        },
        "datasets": {"sources": sources, "counts": catalog.get("counts", {})},
        "research_models": {
            "models": safe_models,
            "module_registry": maturity.get("module_registry", []),
            "summary": maturity.get("summary", {}),
            "performance_benchmark": model_bench.get("performance", {}),
            "quality_scope": safe_models.get("quality", {}).get("scope", ""),
            "industrial_trl5_claim": False,
            "note": "Metrics are research-only and tied to the source dataset/domain and validation split shown. They are not customer-site validation or operating recommendations.",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")
    print("datasets", len(sources), "regen", len(regeneration), "models", len(safe_models))

if __name__ == "__main__":
    main()


