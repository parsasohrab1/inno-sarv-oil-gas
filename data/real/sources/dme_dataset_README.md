Generated on 2026-10-13 by Mudassar Javed.
Last updated: 2026-10-14

----------------------------------------
## GENERAL INFORMATION
----------------------------------------

- Title of Dataset: Experimental data for methanol synthesis, DME synthesis, and the CO2-to-DME tandem reaction system
- Creator(s):
  - Name: Mudassar Javed
  - Institution: Chair of Process Dynamics and Operation, Technische Universität Berlin
  - Email: mudassarjaved07@icloud.com
  - ORCID: 0000-0002-4106-4663
- Data Type: Experimental tabular data (CSV, XLSX) — steady-state reaction conversion, yield, selectivity and mole-fraction measurements from a continuous stirred-tank reactor.
- Funding Sources:
  - Name of Funder: Deutsche Forschungsgemeinschaft (DFG, German Research Foundation)
    - ID: EXC 2008/1, project number 390540038
    - Name of Project:
  - Name of Funder: Einstein Centre of Catalysis / German Research Foundation
- Description of Dataset: This dataset contains the steady-state experimental data underlying the kinetic models developed in the PhD thesis "Kinetic Framework for CO2-to-DME Tandem System: Integrating Methanol and DME Synthesis in a Holistic Approach" (TU Berlin). It covers isolated methanol synthesis (CO2 hydrogenation over CuOZnO/Al2O3), isolated DME synthesis (methanol dehydration over KZSM-5), and the direct CO2-to-DME tandem reaction over a bifunctional catalyst bed, including a screening of three bifunctional catalyst configurations and of reactor stirrer speed. The data were used for kinetic model validation and parameter estimation; see the related publications below for the resulting models.

----------------------------------------
## DATA & FILE OVERVIEW
----------------------------------------

- Last update of data: 2026-10-13
- Date of data collection: 01.2020 to 12.2025
- Geographic location of data collection: Chair of Process Dynamics and Operation, Technische Universität Berlin, Berlin, Germany
- File List:
  - `experimental_data_kinetic_studies.csv` — flat CSV of all 181 main-campaign runs (Methanol Synthesis, DME Synthesis, Direct DME Synthesis/Tandem), with a `Reaction_System` column identifying the campaign.
  - `methanol_synthesis_extended_T.csv` — isolated methanol synthesis, extended temperature screening (180-280 °C), 7 runs. Thesis Fig. 4.7.
  - `methanol_synthesis_equilibrium_reference.csv` — thermodynamic equilibrium CO2 conversion vs. temperature for the methanol synthesis conditions. Thesis Fig. 4.7a (dashed curve).
  - `dme_synthesis_extended_T.csv` — isolated DME synthesis, extended temperature screening (200-280 °C), 7 runs. Thesis Fig. 4.9.
  - `dme_synthesis_equilibrium_reference.csv` — thermodynamic equilibrium methanol conversion vs. temperature for the DME synthesis conditions. Thesis Fig. 4.9 (dashed curve).
  - `tandem_catalyst_configuration_comparison.csv` — direct CO2-to-DME tandem synthesis across three bifunctional catalyst configurations (Two Beds, Granule Mix, Powder Mix) vs. temperature, 15 runs. Thesis Fig. 4.11.
  - `tandem_equilibrium_reference.csv` — thermodynamic equilibrium CO2 conversion vs. temperature for the tandem conditions. Thesis Fig. 4.11a (dashed curve).
  - `tandem_stirrer_speed_effect.csv` — direct CO2-to-DME tandem synthesis across the same three catalyst configurations vs. Berty-reactor stirrer speed (1200-4000 RPM), 21 runs. Thesis Fig. 4.12.
  - `Experimental_Data_Kinetic_Studies.xlsx` — all of the above combined into one workbook, with one sheet per file above (`All_Data`, `Methanol_Synthesis`, `DME_Synthesis`, `Tandem_DME_Synthesis`, `Methanol_Synthesis_ExtendedT`, `Methanol_Synthesis_Equilibrium`, `DME_Synthesis_ExtendedT`, `DME_Synthesis_Equilibrium`, `Tandem_Catalyst_Configuration`, `Tandem_Equilibrium`, `Tandem_Stirrer_Speed`), plus two sheets documenting every column (`Variable_Description`, `Additional_Variable_Description`).
  - `README.md` / `README.txt` — this file.
- Relationship between files: `experimental_data_kinetic_studies.csv` and `Experimental_Data_Kinetic_Studies.xlsx` contain the same main-campaign data in two formats (flat CSV vs. multi-sheet workbook). The seven remaining CSVs each correspond to one sheet in the Excel workbook; they are provided separately for convenience and are otherwise identical in content to their respective sheet.

----------------------------------------
## SHARING/ACCESS INFORMATION
----------------------------------------

- Licenses/Restrictions: CC BY 4.0
- Links to publications that cite or use the data:
  - M. Javed, "Kinetic Framework for CO2-to-DME Tandem System: Integrating Methanol and DME Synthesis in a Holistic Approach" (PhD thesis, TU Berlin, 2026).
  - M. Javed, V. Kozachynskyi, G. Brösigke, R. Schomäcker, J.-U. Repke (2026): "Developing CO2-to-DME tandem kinetic model: Integrating methanol and DME synthesis under a unified framework." *Chemical Engineering Science* 330, 123841. ISSN: 0009-2509. DOI: 10.1016/j.ces.2026.123841
  - M. Javed, G. Brösigke, R. Schomäcker, J.-U. Repke (2023): "Influence of the distance between two catalysts for CO2 to dimethyl ether tandem reaction." *Chemical Engineering & Technology*. ISSN: 0930-7516. DOI: 10.1002/ceat.202200541
- Links/relationships to related datasets: None.
- Recommended citation: Javed, M. (2026). Experimental data for methanol synthesis, DME synthesis, and the CO2-to-DME tandem reaction system [Data set]. Technische Universität Berlin, DepositOnce. DOI: https://doi.org/10.14279/depositonce-26843.

----------------------------------------
## METHODOLOGICAL INFORMATION
----------------------------------------

- Description of sources and methods used for collection/generation of data: All runs were carried out in a Berty-type continuous stirred-tank reactor (CSTR). Each row is one steady-state operating point, reached by holding temperature, pressure and feed composition constant for a minimum of 3-5 h (depending on the magnitude of the last parameter change) and confirmed via an online gas chromatograph sampling at 3-minute intervals. Catalyst particle size was fixed at 300-500 µm for all runs (selected per the particle-size screening in the thesis, Sec. 3.5) to ensure negligible internal diffusion limitations. Full experimental protocols and reactor setup are described in the thesis, Chapter 3.
- Methods for processing the data: The feed and product mole fractions, flow rates, and the conversion/yield/selectivity values reported across all datasets in this deposit were passed through an elemental-balance data reconciliation procedure (thesis Sec. 3.7): a constrained optimization enforcing closure on carbon, hydrogen, oxygen and nitrogen balances plus feed/product mole-fraction summation (Σx = 1), solved via MATLAB's `fmincon`. This corrects small inconsistencies from redundant GC measurements. The original, unreconciled raw instrument readings are not included in this deposit.
- Facility-, instrument- or software-specific information needed to interpret the data: Reactor: Berty-type CSTR. Analytics: online µ-GC 490 (Agilent Technologies), CP-Molesieve 5Å and PoraPLOT Q columns; feed/product lines heated to 200 °C to prevent condensation. Data reconciliation: MATLAB (`fmincon`). The CSV files are plain, comma-separated UTF-8 text and the XLSX file is a standard Excel 2007+ workbook; both can be opened with any spreadsheet application or data-analysis tool.
- Environmental/experimental conditions: Temperature 178-281 °C (451-554 K) across all datasets; pressure 10-40 bar for the main dataset and 20 bar for the seven additional datasets; catalysts CuOZnO/Al2O3 (methanol synthesis) and KZSM-5 (DME synthesis), individually and as bifunctional beds (Two Beds, Granule Mix, Powder Mix configurations); stirrer speed 1200-4000 RPM. Fixed conditions for the seven additional datasets (each row also carries these values directly):

  | Dataset | P (bar) | Catalyst loading | Stirrer speed (RPM) | WHSV (mL_s/g_cat h) | Feed composition (molar) | Thesis figure |
  |---|---|---|---|---|---|---|
  | Methanol synthesis — extended T | 20 | 30 mg CuOZnO/Al2O3 | 2000 | 100000 | H2:CO2:N2 = 1:3:1 | Fig. 4.7 |
  | Methanol synthesis — equilibrium | 20 | - | - | - | H2:CO2:N2 = 1:3:1 | Fig. 4.7a |
  | DME synthesis — extended T | 20 | 30 mg KZSM-5 | 2000 | 201818 | CH3OH:N2 = 0.02 | Fig. 4.9 |
  | DME synthesis — equilibrium | 20 | - | - | - | CH3OH:N2 = 0.02 | Fig. 4.9 |
  | Tandem — catalyst configuration | 20 | 90 mg CuOZnO/Al2O3 + 30 mg KZSM-5 | 2000 | 50000 | H2:CO2:N2 = 1:3:1 | Fig. 4.11 |
  | Tandem — equilibrium | 20 | - | - | - | H2:CO2:N2 = 1:3:1 | Fig. 4.11a |
  | Tandem — stirrer speed | 20 | 90 mg CuOZnO/Al2O3 + 30 mg KZSM-5 | 1200-4000 (the independent variable) | 50000 | H2:CO2:N2 = 1:3:1 | Fig. 4.12 |

  Elemental-balance data reconciliation (see "Methods for processing the data" above) enforces closure on C, H, O and N balances and on feed/product mole-fraction summation for every run, which corrects small inconsistencies between the redundant GC measurement channels.

----------------------------------------
## DATA-SPECIFIC INFORMATION
----------------------------------------

### FOR TABULAR DATA (CSV, XLSX)

- Variable/Column List: Decimal separator used throughout is the point (`.`). Main dataset (`experimental_data_kinetic_studies.csv` / `All_Data`, `Methanol_Synthesis`, `DME_Synthesis`, `Tandem_DME_Synthesis` sheets):

  | Column | Unit | Description |
  |---|---|---|
  | Reaction_System | - | Which campaign the run belongs to: Methanol Synthesis, DME Synthesis, or Direct DME Synthesis (Tandem). |
  | Run_ID | - | Sequential run identifier. |
  | T_K | K | Reactor temperature at steady state. |
  | P_bar | bar | Total reactor pressure at steady state. |
  | m_cat_MeOH_g | g | Mass of CuOZnO/Al2O3 (methanol-synthesis catalyst) loaded. |
  | m_cat_DME_g | g | Mass of KZSM-5 (DME-synthesis catalyst) loaded. |
  | F_feed_1e-5_mol_s | mol/s (×10⁻⁵) | Total molar feed flow rate. |
  | x_N2_feed | mole fraction | N2 in the feed (internal standard / diluent). |
  | x_H2_feed | mole fraction | H2 in the feed. |
  | x_CO2_feed | mole fraction | CO2 in the feed. |
  | x_MeOH_feed | mole fraction | Methanol in the feed (nonzero only for isolated DME-synthesis runs, where methanol is fed directly to the KZSM-5 bed). |
  | F_product_1e-5_mol_s | mol/s (×10⁻⁵) | Total molar product (outlet) flow rate, reconciled. |
  | x_N2_product | mole fraction | N2 in the reactor outlet, reconciled. |
  | x_H2_product | mole fraction | H2 in the reactor outlet, reconciled. |
  | x_H2O_product | mole fraction | H2O in the reactor outlet, reconciled. |
  | x_CO_product | mole fraction | CO in the reactor outlet, reconciled. |
  | x_CO2_product | mole fraction | CO2 in the reactor outlet, reconciled. |
  | x_MeOH_product | mole fraction | Methanol in the reactor outlet, reconciled. |
  | x_DME_product | mole fraction | DME in the reactor outlet, reconciled. |

  The seven additional datasets use a different set of columns (conversion/yield/selectivity in %, catalyst configuration, stirrer speed, etc.); these are fully documented in the `Additional_Variable_Description` sheet of `Experimental_Data_Kinetic_Studies.xlsx`.

- Specialized formats or other abbreviations used: MeOH = methanol; DME = dimethyl ether; CSTR = continuous stirred-tank reactor; WHSV = weight hourly space velocity; RPM = stirrer revolutions per minute; X = conversion; Y = yield; S = selectivity; x = mole fraction.

----------------------------------------
## NOTES
----------------------------------------

This deposit also includes, beyond the main 181-run kinetics table, seven additional experimental datasets (extended-temperature screenings of isolated methanol and DME synthesis, a bifunctional-catalyst-configuration comparison, and a stirrer-speed screening for the tandem reaction, plus three thermodynamic equilibrium reference curves). These are described individually in the File List above, their fixed reaction conditions are given under "Environmental/experimental conditions", and their columns are documented in the `Additional_Variable_Description` sheet of the Excel workbook.

For questions about this dataset, contact the author at the email address above.
