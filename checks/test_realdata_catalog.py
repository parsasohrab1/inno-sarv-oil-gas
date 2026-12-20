from cmai.realdata import catalog


def test_catalog_maps_all_local_research_sources_to_modules():
    payload = catalog()
    sources = {item["id"]: item for item in payload["sources"]}

    assert "economics" in sources["CatCost-1.1.1"]["modules"]
    assert sources["CatCost-1.1.1"]["rows_label"].startswith("۱۸ شیت")
    assert sources["CatCost-1.1.1"]["inventory_path"].endswith("catcost_workbook_inventory.json")
    assert sources["Tennessee-Eastman-Partial"]["rows"] == 27103
    assert sources["Tennessee-Eastman-Partial"]["acquisition_status"] == "local_copy_license_unverified"
    assert "plants" in sources["Tennessee-Eastman-Partial"]["modules"]
    assert sources["Regeneration-Literature"]["acquisition_status"] == "curated_literature_evidence"
    assert sources["DME-Berty-type"]["rows"] == 231
    assert sources["WGS-Chattoraj-2023-LOCAL"]["rows"] == 8397
    assert sources["WGS-Chattoraj-2023-LOCAL"]["acquisition_status"] == "local_copy_license_unverified"
    assert sources["CatCost-1.1.1"]["acquisition_status"] == "local_only_not_redistributable"


def test_unavailable_primary_datasets_are_not_mislabeled_as_downloaded():
    sources = {item["id"]: item for item in catalog()["sources"]}
    assert sources["Berty-Edmond-PENDING"]["rows"] == 0
    assert sources["Berty-Edmond-PENDING"]["acquisition_status"] == "metadata_downloaded_raw_files_blocked"
    assert sources["WGS-8715-PENDING"]["rows"] == 0
    assert sources["WGS-8715-PENDING"]["acquisition_status"] == "bibliographic_metadata_downloaded_dataset_not_found"
