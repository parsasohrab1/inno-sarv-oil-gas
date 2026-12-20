from cmai.public_datasets import ROOT, list_datasets


def test_local_research_sources_are_exposed_with_module_and_access_status():
    payload = list_datasets()
    sources = {item["id"]: item for item in payload["datasets"]}

    assert payload["local_research_count"] == 12
    assert sources["TheMeCat"]["downloaded"] is True
    assert "performance" in sources["TheMeCat"]["modules"]
    assert sources["DME-Berty-type"]["downloaded"] is True
    assert "twin" in sources["DME-Berty-type"]["modules"]

    catcost = sources["CatCost-1.1.1"]
    assert "economics" in catcost["modules"]
    assert catcost["rows_label"].startswith("۱۸ شیت")
    assert "غیرتجاری" in catcost["license"]
    assert catcost["downloaded"] == (ROOT / "data/real/sources/CatCost_v1-1-1.xlsx").is_file()

    wgs = sources["WGS-Chattoraj-2023-LOCAL"]
    assert wgs["rows"] == 8397
    assert "optimize" in wgs["modules"]
    assert wgs["downloaded"] == (ROOT / "data/real/sources/WGS_dataset_Chattoraj_2023.xlsx").is_file()

    tep = sources["Tennessee-Eastman-Partial"]
    assert tep["rows"] == 27103
    assert "plants" in tep["modules"]
    assert tep["downloaded"] == (ROOT / "data/real/sources/tep_python_1year.csv").is_file()

    assert sources["WGS-8715-PENDING"]["downloaded"] is False
    assert sources["WGS-8715-PENDING"]["status"] == "metadata_only"
    assert sources["Berty-Edmond-PENDING"]["downloaded"] is False
    assert sources["Berty-Edmond-PENDING"]["status"] == "metadata_only"
