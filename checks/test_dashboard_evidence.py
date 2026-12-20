import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_dashboard_evidence_has_all_seven_sections():
    payload = json.loads((ROOT / "frontend/src/moduleEvidence.json").read_text(encoding="utf-8"))
    assert {"regeneration", "plants", "economics", "simulation", "benchmark", "datasets", "research_models"}.issubset(payload)

def test_customer_and_industrial_claims_are_not_fabricated():
    payload = json.loads((ROOT / "frontend/src/moduleEvidence.json").read_text(encoding="utf-8"))
    assert payload["plants"]["customer_data_connected"] is False
    assert payload["research_models"]["industrial_trl5_claim"] is False
    assert "synthetic" in payload["simulation"]["note"].lower()

def test_dataset_catalog_keeps_restricted_sources_flagged():
    payload = json.loads((ROOT / "frontend/src/moduleEvidence.json").read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in payload["datasets"]["sources"]}
    assert by_id["CatCost-1.1.1"]["acquisition_status"] == "local_only_not_redistributable"
    assert "تجاری" in by_id["CatCost-1.1.1"]["license"]
    assert by_id["Berty-Edmond-PENDING"]["rows"] == 0
    assert by_id["WGS-8715-PENDING"]["rows"] == 0

def test_regeneration_evidence_is_literature_not_model_training():
    payload = json.loads((ROOT / "frontend/src/moduleEvidence.json").read_text(encoding="utf-8"))
    assert len(payload["regeneration"]["records"]) == 6
    assert payload["research_models"]["models"]["regeneration"]["ml_training"] is False
