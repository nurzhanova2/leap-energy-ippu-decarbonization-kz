# Input-data registry

Русская версия: [README.md](README.md).

The folder structure supports reproducible work. Raw source files are retained unchanged and processed derivatives are kept separately.

```text
data/
├── raw/           # unchanged primary-source files
├── processed/     # cleaned and harmonised derivatives
├── metadata/      # registries, crosswalks, and transformation logs
└── README.md
```

## Harmonisation rules

- Preserve both the original and converted values.
- Do not replace `NE`, `NO`, `NA`, `IE`, or confidential entries with zero.
- Keep source units in metadata; standardise mass to tonnes and emissions to kt CO2eq only in derivative fields.
- Compare only matching products and boundaries: cement is not clinker.
- Record source table, sheet, cell or page for every manually extracted observation.

## Status, 28 September 2026

Unchanged BNS, CRT 2025, CRF 2023, NID 2025, and NIR 2023 sources are retained under `raw/`. Literature and official documents used for the scenario factors, the AR5 GWP values and the policy context (decision 18/CMA.1, the 2023 NDC, the 2060 Strategy) are under `raw/literature/` and `raw/official/`; their URLs and SHA-256 are in [source_registry.csv](metadata/source_registry.csv). IPPU emissions and activity data from CRT/CRF, 2021 BNS–CRT checks, the 1990–2023 historical series and category-composition tables have been extracted. Priority IPPU methodology sections in NID/NIR are reviewed; process boundaries and comparability status are in the [methodology review](../docs/process_methodology_review_en.md), and results are in the [manuscript draft](../docs/manuscript_full_en.md).

`processed/leap_ippu_scenario_results_2024_2050.csv` contains the full annual results for the selected LEAP process-emissions boundary. It reproduces the corrected 2024–2050 LEAP scenario expressions; the scenario definitions and exclusions are documented in the [scenario protocol](../docs/leap_scenarios_2023_2050_en.md).

`processed/energy_decline_2018_2024.csv` contains the check of the 2018–2024 fall in Energy emissions: comparison with the submitted CRT tables, categories in three submissions, fuels of 1.A.5 and the residential sector against the BNS balance, the reference approach and changes from different start years.

`processed/energy_gap_to_strategy_2040_2050_crt2026.csv` contains the back-calculation from the 2040 and 2050 Strategy levels to the Combined scenario: gap, rates, full removal of source groups, minimal sets, equal cuts, demand index and generation. The column `other_sectors_mt` is the part of the level left to other sectors (illustrative). It is not a scenario. The file is created by `scripts/analyze_energy_gap_to_strategy.py`; see the [article section](../docs/article/06_gap_en.md).

`processed/energy_supporting_checks_crt2026.csv` contains supporting checks for Energy: GDP energy intensity (also without the step in the statistics of 2013–2015), elasticities of 0.14 and 1.08, growth of energy use in 2025, the split of plant fuel at a heat efficiency of 75%, nuclear output, coal against gas, hydrogen, natural gas use by scenario, the efficiency of boiler houses, output of 5.3 GW of new and 2.5 GW of modernised coal plants at an illustrative load, the role of category 2.A.4 in the Moderate scenario, energy intensity from the 2021 level, the split of fuel by plant type, the official nuclear target, numerical targets outside Official plans, the effect of hydropower and hydrogen, the lower limit of coal generation for the coal project, the table "elasticity × nuclear output", and the check of the demand rule on 2015–2024 and 2017–2024. These are not scenarios. The file is created by `scripts/analyze_energy_supporting_checks.py`; see Sections S15 and S16 of the [supplement](../docs/article/supplement_en.md).

`processed/energy_scenario_sensitivity_2030_2050_crt2026.csv` contains the sensitivity of the Energy scenarios to the assumptions: the column `block` separates changes of one assumption, equal changes of 20%, the check of the conclusions, extreme cases, the start of nuclear output and the fuel substitution ratios. No probabilities are attached to the ranges. The file is created by `scripts/analyze_energy_scenario_sensitivity.py`; see the [article section](../docs/article/07_sensitivity_en.md).

`processed/policy_target_coverage_crt2026.csv` contains the coverage of sources by official numerical targets in 2024 and 2050, emissions if all targets are met together, and robustness checks; `processed/policy_document_compatibility_crt2026.csv` compares the documents in TWh and in emissions. The classes of the sources are in `metadata/policy_target_coverage.csv`. The files are created by `scripts/analyze_policy_coverage.py`; see the [scenario protocol](../docs/leap_energy_scenarios_2024_2050_en.md#coverage-of-official-targets).

`processed/country_ippu_comparison.csv` contains IPPU emissions of Kazakhstan and six countries: value, year, GWP set (column `gwp_set`), source and page. `processed/country_ippu_comparison_checks.csv` contains sums and cross-checks. Values copied by hand are in `metadata/country_ippu_comparison.csv`.

`processed/crt_2025_2a4_subcategories_1990_2023.csv` contains the CRT 2025 breakdown of category 2.A.4 (ceramics, other uses of soda ash, non-metallurgical magnesia, use of limestone and dolomite) for 1990–2023, including the 2.A.4.d activity data that the general activity-data extraction skips. The `row_level` column separates category, subcategory and item rows; sum only the subcategory rows. It is created by `scripts/extract_crt_2a4_subcategories.py`; the interpretation is in the [NID/NIR review](../docs/process_methodology_review_en.md).

`processed/leap_ippu_scenario_results_2024_2050_crt2026.csv` contains the main journal scenarios on the CRT 2026 inventory 2024 base. `leap_ippu_sensitivity_*_crt2026.csv` contain the activity-growth and factor sensitivity runs, `bns_index_2024_check_crt2026.csv` compares the BNS 2024 indices with CRT 2026. They are created by `scripts/analyze_leap_scenarios.py --inventory crt2026` and `scripts/analyze_leap_sensitivity.py`; see the [journal version](../docs/leap_scenarios_2023_2050_en.md#journal-version-crt-2026-inventory-2024-base). `leap_ippu_common_growth_results_2024_2050_crt2026.csv` and `leap_ippu_common_growth_summary_2024_2050_crt2026.csv` contain the same three scenarios under the industrial growth of the Energy model (`scripts/analyze_leap_ippu_common_growth.py`; see [common growth with Energy](../docs/leap_scenarios_2023_2050_en.md#common-growth-with-energy)).

**Inventory versions.** Files without a suffix use the CRT 2025 submission (1990–2023); they are kept for the comparison of submissions and of the two model bases. Files with the suffix `_crt2026` use CRT 2026 (1990–2024) and are the main version. They are created by the same scripts with `--inventory crt2026` (see `scripts/inventory_versions.py`): emissions, activity data, 2.A.4 subcategories, subcategory emissions, historical summary and category shares. `crt_2025_vs_crt_2026_ippu_comparison_1990_2023_crt2026.csv` compares the two submissions by category (`scripts/compare_unfccc_versions.py --pair crt2025_crt2026`).
