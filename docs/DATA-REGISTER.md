# CatalystMind AI — dataset and source register

**Last reviewed:** 2026-12-19  
**Policy:** This register distinguishes downloaded/ingested data from candidate sources. A source is not marked ingested until its files, license, checksum and row-level provenance are committed.

| Source | Data type | Intended use | Limitations | Status in this repository |
|---|---|---|---|---|
| Sarv historian / DCS export | Real operating time series | Modules 1–4, 8–9 | Requires customer authorization, tag dictionary, units and timestamps | Not supplied |
| Sarv LIMS / lab records | Real catalyst and product assays | Modules 2, 3, 5–7 | Requires anonymization and method metadata | Not supplied |
| Sarv manufacturing batch records | Real QC / manufacturing | Module 6 | Requires batch identifiers, certificates and test methods | Not supplied |
| Catalysis-Hub / CatApp | Published computational surface-reaction energies and barriers | R&D feature research and literature-linked materials exploration | DFT reaction data; not industrial catalyst run-length, plant telemetry or QC labels | Candidate; not ingested |
| Open Catalyst Project OC20 / OC22 | Computational adsorption / catalyst structure-energy-force data | Materials-level representation learning and R&D exploration | Large computational dataset; domain differs from refinery catalyst lifecycle data | Candidate; not ingested |
| Existing `data/simulation_report.json`, `results/simulation_seeds.json` | Generated simulation outputs | Software tests and simulation demonstration only | Not real measurements; must remain visibly labelled simulated | Present in repository |

## Public source references

- Catalysis-Hub overview and GraphQL access: https://www.catalysis-hub.org/about and https://www.catalysis-hub.org/graphQLConsole
- Catalysis-Hub API documentation: https://docs.catalysis-hub.org/en/latest/topics/index.html
- Open Catalyst Project dataset guide: https://github.com/gasteigerjo/ocp/blob/main/DATASET.md
- OC22 dataset documentation and citation: https://facebookresearch.github.io/fairchem/oc22/

## Ingestion acceptance checklist

- [ ] Source owner and permission confirmed.
- [ ] License / terms recorded and compatible with intended use.
- [ ] Original file preserved without modification.
- [ ] SHA-256 checksum recorded.
- [ ] Download timestamp and source URL recorded.
- [ ] Schema, units, missingness, duplicates and outliers profiled.
- [ ] Data dictionary and transformation script committed.
- [ ] Train/validation/test split prevents leakage (group/time split as appropriate).
- [ ] Dashboard labels source type and last successful refresh.
- [ ] Dataset use is limited to the validated domain.

## Honest data status

As of this revision, no real Sarv operational, laboratory or production dataset has been downloaded into this repository. The public research sources above are documented as candidates only. The existing model evidence remains simulation-only.
