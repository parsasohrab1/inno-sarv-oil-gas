"""Download and validate public catalyst datasets in a network-enabled runner."""
import json
import sys

from cmai.public_datasets import refresh_datasets

result = refresh_datasets()
print(json.dumps(result, ensure_ascii=False, indent=2))
failed = [item for item in result["results"] if not item.get("ok")]
if failed:
    sys.exit(1)

# Trigger a fresh verified ingestion run after workflow activation.
