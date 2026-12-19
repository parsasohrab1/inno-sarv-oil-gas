# CatalystMind AI — TRL 5 development and verification plan

**Owner:** PetroPalatoos  
**Customer stakeholder:** Sarv Oil & Gas IT / technology team  
**Target:** TRL 5 — component or breadboard validation in a relevant environment  
**Baseline inspected:** repository main branch, commit `327485e5491859c953844a68ea22c08c24839858` (2026-12-19)

## Current verified baseline

- Python/FastAPI backend, React/Vite dashboard and nine catalyst-lifecycle modules exist.
- The model pipeline and reported metrics are based on a generated/simulated workshop, not Sarv production records.
- The existing simulation evidence reports five random seeds and internal thresholds; those figures are simulation results only.
- No plant historian, LIMS, laboratory system or Sarv equipment feed is configured in the inspected repository.
- Therefore, the current repository is a simulation prototype and **does not yet demonstrate TRL 5**.

## TRL 5 acceptance definition for this project

A representative integrated prototype must be validated in a relevant environment using documented, customer-approved catalyst/laboratory/process data and representative interfaces. A dashboard populated by generated values, public DFT data alone, or offline simulations does not satisfy this definition.

## Work packages and exit criteria

| WP | Work package | Deliverables | Exit / acceptance evidence |
|---|---|---|---|
| 0 | Requirements and process boundary | BRS/SRS, use cases, catalyst families in scope, operating-envelope authority matrix | Sarv process owner + IT approve scope, tag list, units, sampling, retention and roles |
| 1 | Data foundation | Data catalog, source register, data contracts, quality checks, lineage, timestamps, unit normalization | Provenance and completeness report; no synthetic values labelled real |
| 2 | Integration sandbox | Read-only historian/LIMS/lab connectors, replay mode, buffering, health checks | Interface tests using customer-approved sandbox or exported data |
| 3 | Catalyst digital twin | Hybrid physics/ML model, calibration, uncertainty, applicability domain | Blind holdout validation against approved lab and operating records |
| 4 | Performance and deactivation | Activity/selectivity, deactivation drivers, RUL and alerts | MAE/RMSE/R² or task-appropriate metrics with confidence intervals and time-aware splits |
| 5 | Optimization and guardrails | Constrained what-if optimizer, envelope checks, economic objective | All proposals remain within customer-approved envelope; engineer sign-off; no control writes |
| 6 | R&D and manufacturing QC | Formulation ranking, batch quality risk, root-cause evidence | Prospective or blind retrospective test against real batch/lab outcomes |
| 7 | Regeneration/replacement and economics | Lifecycle scenarios, cost inputs, downtime sensitivity | Finance/process-owner approval of assumptions and reconciliation to historical cases |
| 8 | Dashboard and operations | Per-module live status, source freshness, alarms, model version, audit trail | End-to-end test of all nine modules; stale/offline source visibly flagged |
| 9 | Security and deployment | RBAC, secrets management, TLS, audit logs, backup/restore, deployment guide | Security review and deployment test in Sarv-approved environment |
| 10 | Relevant-environment validation | Integrated pilot, test protocol, defect log, acceptance report | Signed validation record from relevant environment; TRL 5 evidence pack |

## Module-level data and validation map

| Module | Required real inputs | Validation target |
|---|---|---|
| 1. Catalyst digital twin | Catalyst formulation/specification, feed properties, reactor conditions, lab/plant outcomes | Trend and scenario agreement on held-out operating periods |
| 2. Performance prediction | Activity, conversion, selectivity/yield, lab assays, process tags | MAE/RMSE/R² and bias by catalyst family / operating regime |
| 3. Deactivation and RUL | Time-on-stream, activity history, contaminants, regeneration/turnaround history | Time-dependent error, calibration, lead time and false-alarm rate |
| 4. Operating optimization | Feed/utility/product data, constraints, validated process model | Constraint compliance, objective improvement in offline replay / shadow mode |
| 5. R&D prioritization | Formulation composition, synthesis conditions, lab test outcomes | Prospective ranking quality and reproducibility |
| 6. Manufacturing QC | Batch records, raw-material certificates, BET, metals, crush strength, moisture, particle size | Precision/recall, false rejection, batch-level holdout |
| 7. Regeneration / replacement | Regeneration records, catalyst cost, outage duration, performance recovery | Decision agreement and lifecycle-cost back-test |
| 8. Customer-unit monitoring | Historian tags, lab data, asset context, operating events | Freshness, missingness, alert precision/recall and operator review |
| 9. Technical/economic intelligence | Throughput, yields, utility costs, catalyst costs, downtime and product values | Reconciled scenario economics with sensitivity and source traceability |

## Data policy and safety

- Separate **customer operational**, **laboratory**, **public research**, **vendor-public**, **simulated**, and **derived** datasets.
- Each record must include source, retrieval date, license/terms, schema, units, timestamp/timezone, processing steps, checksum and permitted use.
- Public computational catalysis datasets (e.g. Catalysis-Hub or Open Catalyst Project) can support materials/R&D research tasks, but do not substitute for refinery operating data or catalyst performance records.
- No public data may be represented as Sarv data.
- No inferred or simulated values may be labelled “live plant data”.
- All pilot interfaces read-only; no PLC/DCS control commands. Recommendations are advisory pending customer approval.
- Operating limits must come from approved process documentation, not the current prototype's hard-coded illustrative windows.

## Proposed stage gates

1. **G0 — Scope:** signed data and process requirements.
2. **G1 — Data readiness:** approved real datasets received and profiled.
3. **G2 — Model readiness:** blind holdout metrics, calibration and limitations approved.
4. **G3 — Integration readiness:** all nine modules use traceable sources and expose freshness / connection status.
5. **G4 — Relevant-environment test:** integrated prototype demonstrated with operators/engineers in a representative environment.
6. **G5 — TRL 5 review:** evidence pack independently reviewed and signed.

## Current blockers to TRL 5

1. No Sarv-approved historian/LIMS/lab dataset is present in the repository.
2. No authenticated live data endpoint or customer sandbox configuration is present.
3. Existing metrics are simulation-only and cannot be reused as real-world accuracy claims.
4. Process envelopes and catalyst specifications need validation by Sarv engineering.
5. Security, role mapping, deployment and operational acceptance are not evidenced.

**Status:** Development plan established; TRL 5 not yet achieved. The next critical dependency is provision of an approved anonymized data export and interface specification by Sarv.
