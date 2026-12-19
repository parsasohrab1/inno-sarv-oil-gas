# International benchmark — CatalystMind AI

**Prepared by:** PetroPalatoos  
**Target customer:** Sarv Oil & Gas IT and technology team  
**Assessment date:** 2026-12-19  
**Status:** Desk benchmark from public vendor descriptions; not a hands-on product test.

## Executive view

CatalystMind should compete as a catalyst-lifecycle decision-support layer that joins R&D formulation, manufacturing QC, catalyst health, unit monitoring, optimization, regeneration/replacement economics and traceable evidence. Public vendor materials show that no single feature claim is a defensible differentiator by itself. Differentiation must come from an integrated workflow, transparent data provenance, deployability in Sarv's environment and validation against Sarv-approved data.

## Publicly documented comparators

| Comparator | Publicly documented capabilities | Implication for CatalystMind | Evidence / limitation |
|---|---|---|---|
| Clariant CLARITY Prime | Real-time plant performance data and visualization; ML-based catalyst performance projections and health alerts; technical support | Benchmark live catalyst health, alerting, projections and expert workflow | Vendor announcement, 6 Mar 2024. No public numerical accuracy or pricing disclosed. |
| Topsoe Connected Services / ClearView | Secure livestreaming of unit data enriched by proprietary models and R&D/industrial data; continuous monitoring and early identification of irregular trends | Benchmark data integration, lifecycle models, trend alerts and collaboration | Vendor product page. No public model metrics disclosed. |
| AspenTech Aspen OnLine | Online first-principles models, catalyst deactivation monitoring, historian/lab-data connection and real-time optimization | Benchmark online process-model integration and historian connectivity | Vendor product page. Public description is not a controlled comparison. |
| KBC Petro-SIM Reactor Suite | Catalyst activity models incorporating fresh properties, feed contaminants and deactivation; actual-vs-simulated yields and dashboards | Benchmark reactor model depth, mass/heat balance and calibration workflow | Vendor product page. No public head-to-head scores. |
| Honeywell UOP / Plant Cognition | Catalyst lifecycle support, monitoring, optimization guidance, predictive maintenance and process digital twins | Benchmark lifecycle support, operational analytics and digital-twin integration | Vendor pages. Scope spans products/services; feature availability may depend on engagement. |

## Comparative capability matrix

Legend: **D** = explicitly described in cited public material; **P** = partial / adjacent capability described; **—** = not established by reviewed public material. This is not a claim that the vendor lacks the capability.

| Capability | CatalystMind current prototype | Clariant CLARITY Prime | Topsoe ClearView | Aspen OnLine | KBC Reactor Suite | Honeywell UOP / Plant Cognition |
|---|---:|---:|---:|---:|---:|---:|
| Catalyst performance projection | P | D | D | D | D | D |
| Catalyst health / deactivation | P | D | D | D | D | P |
| Real-time plant data integration | — | D | D | D | P | P |
| Digital-twin / scenario analysis | P | P | P | D | D | D |
| R&D formulation prioritization | P | — | P | — | P | P |
| Manufacturing batch QC | P | — | — | — | — | D |
| Regeneration / replacement decision support | P | P | P | — | P | D |
| Lifecycle economics | P | P | P | P | P | P |
| Publicly disclosed accuracy benchmark | — | — | — | — | — | — |

**Interpretation:** Vendor pages document capability categories, not comparable performance measurements. No vendor accuracy, ROI, or uptime value is copied into CatalystMind as a measured result.

## Product positioning recommended for Sarv

1. **Integrated catalyst lifecycle:** connect R&D → batch QC → unit monitoring → deactivation → optimization → regeneration/replacement → economics.
2. **Evidence-first AI:** every prediction carries model version, training/evaluation split, data source, timestamp, uncertainty and applicability domain.
3. **Hybrid models:** combine engineering constraints / mass and heat balance with ML; never use unconstrained recommendations as operating instructions.
4. **Read-only first:** historian, LIMS and laboratory integration in read-only mode; no PLC/DCS writes in pilot.
5. **Customer-calibrated:** vendor data and public research datasets are pre-development evidence only; Sarv-approved data is required for plant-specific calibration and acceptance.

## Source register

- Clariant, “CLARITY Prime” (6 Mar 2024): https://www.clariant.com/en/Corporate/News/2024/03/Clariant-launches-CLARITY-Prime
- Topsoe, “Connected Services”: https://www.topsoe.com/solutions/services/connected-services
- AspenTech, “Aspen OnLine”: https://aspentech.com/en/products/pages/aspen-online
- KBC, “Petro-SIM Reactor Suite”: https://www.kbc.global/process-optimization/technology/simulation-software/petro-sim-reactor-suite/
- Honeywell, “Advanced Catalyst Solutions”: https://www.honeywell.com/us/en/solutions/catalysts
- Honeywell, “Petrochemical Technologies”: https://www.honeywell.com/us/en/industries/oil-gas/petrochemicals

## Required next benchmark phase

Obtain a Sarv-approved requirements scorecard and conduct scripted demonstrations / proof-of-concept tests against the same anonymized dataset. Record capability, integration effort, latency, explainability, model metrics, security controls, licensing assumptions and total cost. Do not rank vendors until evidence is collected.
