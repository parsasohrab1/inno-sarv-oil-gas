"""Pack or restore the large TEP model artifact without exceeding GitHub's 100 MB file limit."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "data" / "real" / "models"
RAW = MODEL_DIR / "plant_monitoring_tep.joblib"
PACKED = MODEL_DIR / "plant_monitoring_tep.joblib.gz"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pack() -> None:
    if not RAW.exists():
        raise FileNotFoundError(f"Missing model: {RAW}")
    temporary = PACKED.with_suffix(PACKED.suffix + ".tmp")
    with RAW.open("rb") as source, temporary.open("wb") as target:
        with gzip.GzipFile(fileobj=target, mode="wb", compresslevel=6, mtime=0) as zipped:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                zipped.write(chunk)
    temporary.replace(PACKED)
    with gzip.open(PACKED, "rb") as zipped:
        restored_hash = hashlib.sha256()
        for chunk in iter(lambda: zipped.read(1024 * 1024), b""):
            restored_hash.update(chunk)
    if restored_hash.hexdigest() != sha256(RAW):
        raise RuntimeError("Compressed model verification failed")
    print(f"PACKED {RAW.stat().st_size} -> {PACKED.stat().st_size} bytes")
    print(f"SHA256 {sha256(RAW)}")


def restore() -> None:
    if not PACKED.exists():
        raise FileNotFoundError(f"Missing archive: {PACKED}")
    temporary = RAW.with_suffix(RAW.suffix + ".tmp")
    with gzip.open(PACKED, "rb") as source, temporary.open("wb") as target:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            target.write(chunk)
    temporary.replace(RAW)
    print(f"RESTORED {RAW} ({RAW.stat().st_size} bytes)")
    print(f"SHA256 {sha256(RAW)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("pack", "restore"))
    action = parser.parse_args().action
    pack() if action == "pack" else restore()
