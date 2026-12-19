"""Download and validate public catalyst datasets in a network-enabled runner."""
import hashlib
import json
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from cmai.public_datasets import refresh_datasets

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "data" / "public_datasets"

# Zenodo record 13474908; CC-BY-4.0. These are characterization data,
# not catalyst performance labels or Sarv production records.
RWGS_FILES = [
    {
        "name": "rwgs_xrd_ascii.zip",
        "url": "https://zenodo.org/records/13474908/files/ASCII%20XRD%20catalysts.zip?download=1",
        "md5": "a90bb9963975e76f91e87e9b7091e379",
        "kind": "XRD characterization",
    },
    {
        "name": "rwgs_sem_eds_tiff_dat.zip",
        "url": "https://zenodo.org/records/13474908/files/TIFF_DAT%20files%20SEM_EDS.zip?download=1",
        "md5": "5444fdfdca7ced2fed66f95f56612229",
        "kind": "SEM-EDS characterization",
    },
    {
        "name": "rwgs_synthesis_protocols.docx",
        "url": "https://zenodo.org/records/13474908/files/Catalysts%20synthesis%20protocols.docx?download=1",
        "md5": "8c354f0f074079ba9e267a7c13e27443",
        "kind": "synthesis protocol",
    },
]


def ingest_rwgs_characterization():
    target_dir = DATA_ROOT / "rwgs_characterization"
    target_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for item in RWGS_FILES:
        target = target_dir / item["name"]
        temp = target.with_suffix(target.suffix + ".part")
        request = urllib.request.Request(
            item["url"], headers={"User-Agent": "CatalystMindAI/1.0"}
        )
        md5 = hashlib.md5()
        sha256 = hashlib.sha256()
        with urllib.request.urlopen(request, timeout=120) as response, temp.open("wb") as stream:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                stream.write(chunk)
                md5.update(chunk)
                sha256.update(chunk)
        actual_md5 = md5.hexdigest()
        if actual_md5.lower() != item["md5"].lower():
            temp.unlink(missing_ok=True)
            raise ValueError(
                f"Checksum mismatch for {item['name']}: expected {item['md5']}, got {actual_md5}"
            )
        if item["name"].endswith(".zip") and not zipfile.is_zipfile(temp):
            temp.unlink(missing_ok=True)
            raise ValueError(f"Downloaded file is not a valid ZIP: {item['name']}")
        if item["name"].endswith(".docx") and not zipfile.is_zipfile(temp):
            temp.unlink(missing_ok=True)
            raise ValueError(f"Downloaded DOCX is not a valid Office package: {item['name']}")
        temp.replace(target)
        records.append({
            "filename": item["name"],
            "kind": item["kind"],
            "bytes": target.stat().st_size,
            "md5": actual_md5,
            "sha256": sha256.hexdigest(),
            "validated": True,
        })
    manifest = {
        "source": "https://zenodo.org/records/13474908",
        "doi": "10.5281/zenodo.13474908",
        "title": "Characterization datasets of RWGS catalysts",
        "license": "CC-BY-4.0",
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "scope": "RWGS catalyst XRD and SEM-EDS characterization; not performance or plant-operation data",
        "files": records,
    }
    (target_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


def main():
    result = refresh_datasets()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    failed = [item for item in result["results"] if not item.get("ok")]
    if failed:
        sys.exit(1)

    rwgs = ingest_rwgs_characterization()
    print("RWGS characterization dataset:")
    print(json.dumps(rwgs, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
