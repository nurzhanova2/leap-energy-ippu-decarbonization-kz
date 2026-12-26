# Data acquisition and preparation log

Русская версия: [data_acquisition_log.md](data_acquisition_log.md).

## 28 September 2026 — collection, extraction and quality control

### Purpose

To establish a reproducible evidence base for RQ1–RQ4: preserve original sources, document transformations, extract IPPU emissions and activity data, and test whether published production statistics and inventory activity data have matching definitions.

### Original files acquired

| ID | File | Source and coverage | SHA-256 | Status |
|---|---|---|---|---|
| BNS-01 | `data/raw/bns/bns_industrial_production_1990_2025.xlsx` | BNS industrial production, 1990–2025 | `89bdb3cfa1125cace2b2655e66008c7b0b4d38be14e9dc4c3c9f92dd06fb9852` | acquired, unchanged |
| BNS-02 | `data/raw/bns/bns_physical_production_2021.xlsx` | BNS physical output, annual 2021 | `82240dc60edc5a2ad5abbd08d3a28972784f7b59868f840f2846e8e9f32d4e35` | acquired, unchanged |
| BNS-03 | `data/raw/bns/bns_physical_production_2023.xlsx` | BNS physical output, Jan–Dec 2023 | `d3c9dc32e146feba663a0a5c52ac5635671043dd2373626f6d4439540db6717c` | acquired, unchanged |
| CRT-25 | `data/raw/unfccc_crt_2025/KAZ-CRT-2025-V1.0-20250415-143602_awaiting%20submission.zip` | UNFCCC CRT, 1990–2023 | `ae47103e4f444def2aa9a44132a222747a2d9e465c85c23318656e4ef32372f0` | acquired and extracted |
| CRF-23 | `data/raw/unfccc_crf_2023/kaz-2023-crf-15apr23_AR4 (1).zip` | UNFCCC CRF, 1990–2021 | `71f757d1dd24d4abbfabd8ea77f09762d2eaf1e6e1354c754ef6beebdd94ec75` | acquired and extracted |
| NIR-23 | `data/raw/unfccc_reports/kaz-2023-nir-15apr23.zip` | Kazakhstan NIR 2023 | `fd31b08519d870b66cde5366b079fe6fc9e2cd7675aeb16bd6944ba886f05e15` | acquired; priority IPPU method sections reviewed |
| NID-25 | `data/raw/unfccc_reports/NID RK 2025 (2).pdf` | Kazakhstan NID 2025, 1990–2023 | `736fefc315f7565e82c10cab5cee82a63a3bda67d95c3d351dc09dcf40dceecc` | acquired; priority IPPU method sections reviewed |

### Derived datasets

| File | Contents | Interpretation status |
|---|---|---|
| `data/processed/unfccc_ippu_emissions_1990_2023.csv` | 2,534 reported IPPU-emission records | ready for historical analysis |
| `data/processed/unfccc_ippu_activity_data_1990_2023.csv` | 572 reported activity-data records | ready, subject to process-boundary checks |
| `data/processed/crf_2023_vs_crt_2025_ippu_comparison_1990_2021.csv` | 800 matched CRF–CRT observations | ready; GWP framework noted |
| `data/processed/bns_ippu_activity_data_1990_2023.csv` | 136 BNS observations | product-to-IPCC matching incomplete |
| `data/processed/bns_ippu_activity_data_2021_annual.csv` | 21 candidate products, 2021 | ready for controlled comparison |
| `data/processed/bns_ippu_activity_data_2023_annual.csv` | 21 candidate products, 2023 | ready for controlled comparison |
| `data/processed/bns_vs_crt_2025_activity_comparison_2021.csv` | seven screened 2021 comparisons | interpretation recorded below |
| `data/processed/leap_ippu_scenario_results_2024_2050.csv` | annual corrected LEAP scenario results | ready for article use within the stated boundary |

Original files were not edited. Extraction scripts read XLSX files and write separate CSV outputs, retaining product labels, units, values and BNS notation.

### Key quality-control findings

1. The initial 2021 BNS extractor used a fixed column. It was corrected to locate the uniquely labelled `2021` column; figures based on the earlier column must not be used.
2. CRT total IPPU emissions are 22,741.283 kt CO2eq in 1990, 12,257.786 in 1996 and 26,772.704 in 2023. In overlapping years, CRF and CRT total values differ by −0.118% (2020) and −1.958% (2021). An approximately 10% rise in CRT values is therefore unsupported.
3. CRF 2023 uses AR4 and CRT 2025 uses AR5 GWP values. CO2eq differences cannot be treated as inventory revision alone.
4. The apparent 41% cement difference compares BNS Portland cement with CRT clinker. NID 2025 confirms BNS clinker of 7,295.7 kt in 2021, equal to CRT activity data.
5. The apparent 72.8% zinc difference is a boundary mismatch: CRT 2.C.6 covers zinc from Waelz cakes in Waelz kilns (81.861 kt in 2021); BNS reports total raw zinc output (300.886 kt). These figures are not directly comparable.

### Interpretation rule and remaining work

Differences must first be classified as a unit, product-definition, process-boundary or methodology issue. Only residual differences between genuinely comparable measures may be discussed as possible activity-data inconsistency.

Core collection and priority NID/NIR method review are complete. The remaining non-blocking enrichment tasks are longer BNS series for clinker and steel, disaggregated primary-aluminium data, and optional public corroboration of the Kazzinc Waelz stream. They are listed in [Remaining data collection](data_collection_remaining_en.md).

## 3 October 2026 — corrected LEAP calculation

The user provided `Kazakhstan_IPPU_LEAP_results_corrected.xlsx`, the results workbook for the `Kazakhstan IPPU Decarbonization` area of the model implemented in LEAP 2026.5.0.1. Its Metadata sheet states that the results were computed using LEAP’s deterministic `Interp()` algorithm from the imported expressions; `scripts/analyze_leap_scenarios.py` reproduces them in Python. The unmodified file is retained under `data/raw/leap/` (SHA-256 `fd0e4648c9272366d164a2e2de1f45b2d5f529e4930db4eb484f78a58e62c299`) and registered in the source registry.

The workbook records a 2024 base year (Current Accounts use the latest inventory year, CRT 2025 for 2023, as a proxy), end year 2050, the `Non Energy Effect Loading` variable, linear `Interp()` expressions and AR5 100-year GWPs. Before the recalculation, two non-CO2 inputs were corrected: ferroalloy CH4, 36.894 t rather than 36,894 t; and nitric-acid N2O, 592.4 t rather than 592,400 t. The resulting CO2eq totals are 23,551.9 kt for Baseline in 2030 and 2050; 20,714.9 and 14,826.9 kt for Moderate; and 17,156.6 and 7,735.8 kt for Ambitious. The full table and figures are in the [scenario protocol](leap_scenarios_2023_2050_en.md).

## 18 October 2026 — LEAP units, parameters and wording

- In the LEAP import workbook the ferroalloy CH4 (branch 361) and nitric-acid N2O (branch 354) branches carry the template unit `Kilogramme`, but their values had been entered in tonnes (36.894 and 592.4). They are now written in kg: 36,894 and 592,400. CO2 branches remain in `Metric Tonne`. The workbook was regenerated with `scripts/fill_leap_import_template.py`; only these two branches changed.
- Base values and f2030/f2050 factors were moved to `data/metadata/leap_scenario_parameters.csv`, which both scenario scripts now read. The scenario-results CSV and Figures 4–5 are byte-identical to the previous versions.
- Documentation now states that the model is implemented in LEAP 2026.5.0.1 and computed using LEAP’s deterministic `Interp()` expressions (results reproduced in Python), and that 2024 Current Accounts use the latest inventory year (CRT 2025, 2023) as a proxy. The checks are listed in the [scenario protocol](leap_scenarios_2023_2050_en.md#verification).

## 27 November 2026 — sources for the Energy sector (IPCC 1)

The project is being extended from IPPU to the Energy sector (fuel combustion 1.A and fugitive emissions 1.B). The energy model is not built yet; this step only collects and extracts data.

**Extracted from files already held.** `scripts/extract_energy_crt.py --inventory crt2026` reads CRT 2026 (1990–2024) and writes four files to `data/processed/`:

| File | CRT tables | Content |
|---|---|---|
| `unfccc_energy_emissions_1990_2024_crt2026.csv` | Table1 | CO2, CH4, N2O and CO2eq (AR5: 28 and 265) by category 1.A, 1.B, 1.D |
| `unfccc_energy_fuel_combustion_1990_2024_crt2026.csv` | Table1.A(a)s1–s4, Table1.D | fuel consumption (TJ), implied emission factors and emissions by category and fuel |
| `unfccc_energy_reference_approach_1990_2024_crt2026.csv` | Table1.A(b), Table1.A(d) | production, imports, exports, stock change and apparent consumption by fuel; non-energy use |
| `unfccc_energy_fugitive_1990_2024_crt2026.csv` | Table1.B.1, Table1.B.2 | fugitive emissions and activity data |

Running the script without `--inventory` gives the same files for CRT 2025 (1990–2023, no suffix). Cells holding the notation keys NO, NE, NA or IE are left empty and listed in the `notation_keys` column.

Check: the CO2eq of categories 1, 1.A, 1.B and their first-level subcategories equals Summary2 in all 35 years. The 2024 sector total is 290,056.5 kt CO2eq (1.A 250,804.9; 1.B 39,251.6). In the CRT itself the total fuel-consumption cell of 1.A.3.b.iv is empty for 1991–2022.

**Downloaded on 27 November 2026.** 138 source files in new subfolders of `data/raw/`; the URL, date, size and SHA-256 of each are in `data/metadata/energy_source_manifest.csv`, and the source groups are in `data/metadata/source_registry.csv`.

| Folder | Content |
|---|---|
| `data/raw/bns/energy_balance/` | BNS fuel and energy balance: xlsx for 2021–2025 (Russian and English editions), RAR archives for 1999–2020 (2003 and 2005 missing), dynamic series |
| `data/raw/ipcc/` | 2006 IPCC Guidelines, Volume 2, chapters 1–4 |
| `data/raw/official/power/` | Ministry of Energy forecast balances of electricity and capacity for 2025–2031 and 2026–2032, KEGOC annual reports 2022–2025, BNS power-plant and heat statistics |
| `data/raw/official/energy_policy/` | gas-sector development plan 2025–2029, oil-refining concept to 2040, Ministry of Energy reports, Government-meeting briefing notes |
| `data/raw/bns/drivers/` | population, GDP, housing stock, vehicle fleet, freight and passenger turnover, gas networks, household fuel-consumption surveys of 2018 and 2022 |
| `data/raw/un_wpp_2024/` | UN WPP 2024, medium variant; Kazakhstan rows are in `data/processed/un_wpp_2024_kazakhstan_medium_1950_2101.csv` |
| `data/raw/literature/iea_kazakhstan_2022/` | IEA, Kazakhstan 2022 Energy Sector Review |

`scripts/extract_energy_balance.py` converts the English editions of the balance for 2021–2025 into `data/processed/bns_energy_balance_2021_2025.csv`. Rows are located by label because the row order and wording change between editions; labels are not harmonised across editions.

**Limitations and observations.**

- Legal acts were saved from zakon.uchet.kz because adilet.zan.kz cannot be downloaded automatically. Replace them with the official text before citing.
- Not found: a standalone official table of capacity by plant type and fuel (the figures are in the KEGOC reports), a standalone approved outlook for coal and oil production, and the text of the national project on coal generation (2026).
- The balance archives for 1999–2020 are not unpacked or parsed; the xls, doc and rar files in the `power` and `drivers` folders were not opened.
- In the balance editions, section totals do not always equal the sum of their rows: 2021, transformation input and energy-sector own use; 2022, transformation input and transport (rows give 360,613 TJ against a total of 322,318 TJ). There are no such differences for 2023–2025.
- Gas: primary consumption in the balance and apparent consumption in CRT 2026 match in volume (2022–2023) or are close (2024: 25,043.7 and 25,343.6 million m³), but the balance is higher in terajoules: its ratio of TJ to volume is 39.9–41.9 TJ per million m³ (the 2024 edition states a calorific value of 41.07), while the CRT uses 34.78.

### First comparison of the balance with the inventory (2023 and 2024)

`scripts/compare_energy_balance_crt.py` sums balance rows by 1.A category and fuel group, using the author crosswalk `data/metadata/energy_balance_crt_crosswalk.csv`, and compares them with fuel consumption in Table1.A(a) of CRT 2026. The result is `data/processed/bns_energy_balance_vs_crt_fuel_combustion_2023_2024_crt2026.csv`. Only fuels are compared; gas is also recalculated from the balance volume with the CRT conversion factor. The crosswalk has not been checked against the NID.

For 2024, chemicals, pulp and paper, food, non-metallic minerals, other industry, road and rail transport, domestic navigation, the commercial sector and households agree within 5%. The following differ: power and heat plants (the balance is 16.5% lower without autoproducers, which the balance does not assign to industries), other energy industries (−28.2%), petroleum refining (+27.5%), iron and steel (+13.3%), non-ferrous metals (−7.9%), other transportation (−91.1%) and agriculture (−65.2%). Category 1.A.5 has no fuel rows in the balance. The sharp fall of fuel use in non-ferrous metals between 2023 and 2024 (68.3 and 4.6 PJ in the CRT) is also present in the balance (68.6 and 4.2 PJ). Biomass: 2.2 PJ in the balance against 44.9 PJ in the CRT.

### Demand drivers and the power sector (27 November 2026)

- `scripts/extract_energy_drivers.py` → `data/processed/energy_demand_drivers_kz.csv`: 37 indicators for 1990–2050 from BNS files and UN WPP 2024 (population, GDP by industry, housing stock, vehicle fleet, transport, gas networks, the 2022 household survey). Indicators stated "as of 1 January of year Y" are stored under year Y−1; the original date is kept in the `reference_date_note` column. Series with breaks: vehicle fleet (growth of about 20% in 2023 with no explanation in the source), road freight and passenger turnover (change of method in 2010), population (census revisions in 2009 and 2021).
- `data/processed/power_sector_kz_sourced_values.csv`: 1,899 values for the electricity and heat sector, transcribed from the KEGOC annual reports for 2022–2025, the Ministry of Energy orders on the forecast balances for 2025–2031 and 2026–2032, BNS files and Government briefing notes. Each value carries its file, page or cell and the way it was checked: 1,583 were checked against the page image, 181 come from xlsx cells and 135 from the text layer only. Units and number formats are kept as in the source. Differences between sources are kept as separate rows with a note. The file was compiled by hand; there is no script for it in the repository.
- These sources do not give: generation by fuel in absolute terms, available capacity by plant type, efficiencies and capacity factors, a retirement schedule, or a load curve.

### Building the Energy sector in LEAP (2026-11-27)

The Energy sector was built in LEAP 2026.5.0.1 by `scripts/build_leap_energy_model.py` from the plan `data/processed/leap_energy_branch_plan_2024_crt2026.csv`. Because of the engine's behaviour the energy model lives in a **separate, computable area `Kazakhstan Energy`** — a copy of the bundled Freedonia example with its demonstration demand, transformation and non-energy branches removed (the effect and fuel dictionary is kept, the engine needs it to calculate). The original `Kazakhstan IPPU Decarbonization` area was not modified; its pre-work backup is `outputs/leap_energy/backups/Kazakhstan IPPU Decarbonization_pre-energy_2026-11-27_m0.leap` (SHA-256 `7906f445…c36a5e58`).

**Demand (IPCC 1.A excluding 1.A.1.a) — built and computes in LEAP, matches the plan.** 4 sectors, 19 sub-sectors, 81 fuel branches, 149 CO2/CH4/N2O effects; base year 2024, GWP AR5. The sub-sector activity is an index of 1 (unit "Unspecified Unit"), the fuel-branch intensity is the 2024 consumption in TJ from the plan, and the emission factors are from the plan. LEAP result: final energy 2,228,507.2 TJ, combustion CO2 106,474.4 kt, N2O 4.4993 kt. CO2 by sector (kt): Energy industries own use 17,792.2, Industry 18,302.7, Transport 32,186.8, Other sectors 38,192.6. Results in `outputs/leap_energy/kazakhstan_energy_demand_results_2024.{csv,xlsx}` and `base_year_results_2024.md`. The finished-area backup is `Kazakhstan Energy_demand_computed_2026-11-27.leap` (SHA-256 `97d6ee41…c77bb87`).

**LEAP 2026.5.0.1 behaviour found during the work (needed for reproducibility):**
- External COM automation starts an "unstarted" instance; calculation only runs in a fully started instance — `connect_leap` launches `leap.exe`, dismisses the start-up dialog and attaches via the ROT.
- In `AddEffect`/`AddNonEnergySectorEffect` the effect is given by its ID (CO2=2, biogenic CO2=1, CH4=4, N2O=8), not its name; passing the name makes the calculation fail.
- The intensity unit is Terajoule (id 18) and the activity-index unit is Unspecified Unit (id 92), set via `DataUnitID` / the numeric `AcUnit` argument.
- Calculate after "save area -> reopen": running Calculate in the same process that built or edited the tree raises a spurious "Range check error".
- Results are read as `Variable.Value(year, unit, "")` (the empty filter is required); `app.ResultValue` returns zero.
- The bundled Freedonia Non-Energy branches carry broken `!Missing Branch!` expression references; deleting them is required or the calculation fails.
- The 100-year GWP result uses LEAP's own GWP table (not the effect `GWP100` property), so the in-LEAP CO2-eq is 0.14% low on CH4; the gas masses are exact and CO2-eq (AR5) is applied in `scripts/reconcile_leap_energy_base_year.py`.

**Not built in LEAP (engine limitations), reconciled deterministically** (`scripts/reconcile_leap_energy_base_year.py`):
- Fugitive 1.B (39,244.5 kt): the Non-Energy mechanism produces no results in this LEAP build (same as the original IPPU area — the loading is set but Pollutant Loadings and GWP compute to zero). The structure of 7 sources / 16 branches was built and saved as a separate backup `Kazakhstan Energy_structure_with_fugitive_2026-11-27.leap` (SHA-256 `954c99ba…a47b69`).
- Generation 1.A.1.a (141,672.5 kt per the cadastre): the COM method `AddModule` does not create transformation modules. The generation feedstock matches (1,698,640 TJ) but the plan has no exact generation emission factors (≈139,475 kt with standard factors).

**Full base-year 2024 reconciliation (AR5, kt CO2-eq):** fuel combustion 1.A = demand 109,080.9 + generation 141,672.5 = 250,753.4 (cadastre 250,804.9); fugitive 1.B = 39,244.5 (cadastre 39,251.6); energy total 289,997.9 (cadastre 290,056.5) — 99.98% coverage. *(Clarification, 25 Dec 2026: the 99.98% is the plan's coverage of the cadastre, reconciled deterministically; in LEAP 2026.5 only the demand part was computed. Since 25 Dec 2026 LEAP 2027 computes the whole plan — see the entry below.)*

**Scenarios:** the energy branches are set as constants in Current Accounts and are inherited by the Baseline / Moderate / Ambitious scenarios — i.e. they stay at the base-year level (energy scenario assumptions are not developed). The IPPU scenarios were not changed. `scripts/reconcile_leap_energy_base_year.py` reproduces these numbers from the plan; `scripts/build_leap_energy_model.py` builds the area.

### Cross-country comparison data (22 Dec 2026)

Comparison countries: Poland, South Africa, Russia, Azerbaijan, Uzbekistan, Kyrgyzstan; Kazakhstan and World are added for the indicators.

- `scripts/extract_country_comparison.py` → `data/processed/country_comparison_indicators.csv`: 36,788 records, 156 indicators, 8 areas, 1990–2025. Sources: the Our World in Data CO2 and energy datasets (GitHub, branch state of 15 Dec 2026) and the Ember yearly electricity data. Values are copied unchanged; the same quantity from different datasets is kept as separate rows (column `source_dataset`). Two shares are computed by the script and labelled `(derived)`. Re-running the script gives a byte-identical file.
- `data/metadata/country_scenarios_comparison.csv`: 473 rows (C001–C473) with targets and scenarios from official documents of the six countries: Poland 200, South Africa 108, Kyrgyzstan 55, Russia 52, Uzbekistan 44, Azerbaijan 14. Each row gives the file, the page or table and the verification method: 329 checked against the page image, 94 taken from the text layer only, 50 from web page text. Numbers and units are recorded as printed (including decimal commas). The file was compiled by hand; there is no script in the repository.
- The raw files (46) are in `data/raw/comparison/`; the URL, size and SHA-256 of each are in `data/metadata/energy_source_manifest.csv` (group `comparison`).

Limitations:

- unfccc.int does not serve files to scripts. The NDCs of South Africa, Uzbekistan (2021) and Kyrgyzstan come from copies on FAOLEX and the UN in Kyrgyzstan site; the targets of Russia and Azerbaijan come from the national acts that set them. Uzbekistan's NDC 3.0 and Azerbaijan's 2023 NDC were not obtained and have no rows.
- OWID and Ember indicators do not equal national inventory totals: greenhouse gases include land use, primary energy uses the substitution method, GDP ends in 2022. Kyrgyzstan has no primary energy by fuel.
- Coal generation for Kazakhstan and Kyrgyzstan differs between OWID and Ember (Kazakhstan, 2025: 67.1 and 72.5 TWh); both values are kept.
- Six rows from South Africa's IRP 2025 are read off charts and flagged APPROXIMATE. Poland's PEP2040 is published only as .docx, so its rows carry a section or table label instead of a page.
- The forms of the targets are not directly comparable: percent against 1990 (Poland, Russia, Azerbaijan), absolute range (South Africa), emissions per unit of GDP (Uzbekistan), deviation from a rising baseline (Kyrgyzstan); some targets are net of removals.

### Energy sector scenarios (22 Dec 2026)

- Lever tables: `data/metadata/energy_scenario_levers_kz.csv` (362 values from 17 Kazakhstan documents; 46 checked against the page image, 153 taken from the text layer only, 163 from HTML or DOCX text) and `data/metadata/energy_scenario_levers_international.csv` (321 values from 16 international sources and earlier models; 258 checked against the page image, 53 text layer, 7 abstract only, 3 web page text). The tables were compiled by hand; there is no script. Raw files are in `data/raw/official/energy_policy/` and `data/raw/literature/`.
- `scripts/build_leap_energy_scenario_parameters.py` → `data/metadata/leap_energy_scenario_parameters.csv`: 5,914 parameter rows for 14 scenarios (seven scenarios under the high-demand and low-demand variants); each row names its basis. 2,836 rows have an author assumption in their basis.
- `scripts/analyze_leap_energy_scenarios.py` → `data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv` and `leap_energy_scenario_energy_2024_2050_crt2026.csv`. The calculation is done in Python with the model's formulas; the scenarios have not been entered in LEAP.
- `scripts/analyze_leap_energy_scenario_summary.py` → `leap_energy_scenario_summary_2024_2050_crt2026.csv`, `leap_energy_scenario_by_sector_2024_2050_crt2026.csv`, figures 8 and 9.
- Checks: the scenario with no parameters gives 289,997.7 kt CO2eq in every year; all 14 scenarios give the same value in 2024; the protocol tables were checked against the CSVs and the numbers of the Russian and English versions match.
- Assumptions, results and limitations are in the [energy scenario protocol](leap_energy_scenarios_2024_2050_en.md).

### Country comparison section (23 Dec 2026)

- `scripts/analyze_country_comparison.py` → `data/processed/country_comparison_summary.csv` (selected indicators for eight areas in reference years), `data/processed/country_coal_plans_index.csv` (coal in power in the official plans of Poland, South Africa and Russia and in the model scenarios for Kazakhstan; values as in the source and an index from the first year of the series), figures 10 and 11.
- The text of the section is [Country comparison](country_comparison_en.md). Table numbers were checked against the CSVs; the numbers of the Russian and English versions match.
- The plan series use different quantities (generation or capacity) and different start years; the Kazakhstan lines are results of exploratory scenarios, not official plans.

### IPPU under common growth with Energy (23 December 2026)

- `scripts/analyze_leap_ippu_common_growth.py` → `data/processed/leap_ippu_common_growth_results_2024_2050_crt2026.csv` and `leap_ippu_common_growth_summary_2024_2050_crt2026.csv`: the three IPPU scenarios with the industry index of the Energy model, high and low demand. No new source data; the calculation was done in Python.
- Checks: an index of 1 reproduces the main scenarios; the totals match a calculation through the sensitivity-analysis code within rounding; the index equals the growth of industrial emissions in the Energy baseline.
- Assumptions and limitations are in the [IPPU scenario protocol](leap_scenarios_2023_2050_en.md#common-growth-with-energy).

### The model in LEAP 2027: full base year, one area and 14 scenarios (24–25 December 2026)

The work was done in LEAP 2027.1.0.2 on the author's computer through LEAP's MCP interface for AI assistants (every change is recorded in LEAP's "AI changes.log"; structural steps were made with the MCP tools, the data were entered by scripts). There are no new source data: every number comes from the branch plan `data/processed/leap_energy_branch_plan_2024_crt2026.csv`, the parameter file `data/metadata/leap_energy_scenario_parameters.csv`, the import workbook `outputs/leap_ippu_import/Kazakhstan_IPPU_LEAP_import_crt2026.xlsx` and the Python reference calculation files.

- **The cause of the old Non Energy zeros was found (24 Dec 2026):** under a Russian locale (decimal comma) the list separator in LEAP expressions is ";"; `Interp` expressions with commas were silently evaluated as zero by LEAP 2026.5 and are rejected with an error by LEAP 2027. The area `Kazakhstan IPPU CRT2026` (CRT 2026 base, 60 expressions) was created and reconciled: all 9 control points within 0.0004%. The original area `Kazakhstan IPPU Decarbonization` was not touched.
- **Plants (1.A.1.a), 25 Dec 2026:** in the `Kazakhstan Energy` area the modules `Transmission and distribution` (losses 8.563% electricity, 7.9693% heat), `Electricity generation` (8 processes, output fuel Electricity, imports 8,593.801 TJ) and `Heat production` (4 processes) were created; process shares, the 44.7478% efficiency and the emission factors come from the plan. Against the plan: fuel −0.012%, CO2 −0.012%, 1.A.1.a CO2-eq 141,655.9 kt against 141,672.5 (−0.012%) — the difference comes from the unallocated own-use line (94.972 TJ of electricity), which has no branch in the area.
- **Fugitive (1.B), 25 Dec 2026:** the 7 sources / 16 Non Energy branches were created anew with the loadings of the plan (CO2 in t, CH4 and N2O in kg); LEAP computes them itself. The reconciliation is exact: 39,244.5 kt CO2-eq (AR5).
- **One area, 25 Dec 2026:** the 15 IPPU branches were carried into `Kazakhstan Energy` (structure and expressions from the CRT 2026 import workbook, ";" separators); the scenarios `Moderate mitigation` and `Ambitious mitigation` were added (inheriting from Baseline). All 9 IPPU control points agree within 0.001%: Baseline 22,088.3 in every year; Moderate 20,005.9 (2030) / 15,463.2 (2050); Ambitious 17,247.0 / 9,978.6. Energy in the IPPU scenarios stays at the 2024 level by inheritance. The base year of the joint area is 2024.
- **The 14 Energy scenarios, 25 Dec 2026:** `scripts/build_leap_energy_scenarios.py` creates the scenarios and enters 1,068 expressions (activity indices, intensities with fuel substitution, process shares by year, fugitive loadings) through the LEAP MCP bridge; `scripts/reconcile_leap_energy_scenarios.py` compares LEAP with Python at 2024/2030/2040/2050 (2,968 comparisons) and `scripts/export_leap_scenario_summary.py` writes the summary. The totals differ by at most 0.023%; 16 process-level rows (Low-carbon power and Combined, 2030) reach 0.101% because the source table of generation shares sums to 100.08%, so Python produces that much more than demand while LEAP generates exactly the demand (a known rounding issue recorded earlier; neither the model nor the script was changed). The two coal-mining fugitive series (0.7252 link to the model's own coal use) are entered into LEAP as ready-made series from the Python calculation — LEAP data cannot reference its own results; everything else LEAP computes itself. The `Nuclear` and `Hydrogen` processes were created with 100% efficiency and no effects, as in Python (a simplification for hydrogen).
- **Names in LEAP:** the program forbids parentheses, hyphens and reserved words in names, so in the area the scenarios are called `Baseline {high demand}` and so on, `Low-carbon power` → `Low carbon generation`, `Efficiency` → `Efficient use`; six demand subsectors have been named without commas and hyphens since 2026.5 (`Food beverages and tobacco` and the like). The mapping is recorded in both scripts.
- CO2-eq is everywhere computed by the scripts from gas masses with AR5 GWPs (CO2 = 1, CH4 = 28, N2O = 265): LEAP's own GWP table uses 273 for N2O.
- Outputs: `outputs/leap_energy/leap_energy_scenario_results_leap_2024_2050.csv`, `leap_scenario_reconciliation_2024_2050.csv`, `build_leap_energy_scenarios_changes.jsonl`, the updated `base_year_results_2024.md`.
- Backups (outside git): `outputs/leap_energy/backups/Kazakhstan_Energy_backup_2026-12-25.zip` — the area before the work, SHA-256 `23EA589616A725D227B7D991BC13F64B21FB9B9459E60E39E23E53212C4EE25C`; `Kazakhstan_Energy_full_model_2026-12-25.zip` — the finished area with plants, fugitive branches, IPPU and 17 scenarios, SHA-256 `CDA731CA018A17A4C1623904B74F8375F57621BF06901205DECAA5CB243EA10F`.
- The Freedonia template scenarios (`Mitigation`, `Efficient Lighting`, `Efficient Refrigerators`, `CNG Buses`, `Gas and Renewables`, `Efficient Industry`, `Biogas Digestion`) do not belong to the model and were not deleted: deleting scenarios crashed the previous LEAP version. They are not used in the results, except that `Mitigation` inherits Baseline in full.

### The LEAP IPPU reconciliation recorded in a file (25 December 2026, second session)

- `scripts/reconcile_leap_ippu_scenarios.py` reads from the calculated LEAP 2027.1.0.2 results (area `Kazakhstan Energy`, variable `Pollutant Loadings`) the gas masses of the 15 IPPU branches for the scenarios Baseline / Moderate mitigation / Ambitious mitigation at 2024, 2030 and 2050, converts them to CO2-eq with AR5 GWPs (CO2 = 1, CH4 = 28, N2O = 265) and compares them with `data/processed/leap_ippu_scenario_results_2024_2050_crt2026.csv` → `outputs/leap_energy/leap_ippu_scenario_reconciliation_2024_2050.csv`: 144 comparisons (135 branch rows and 9 totals), all within the 0.1% tolerance; the largest branch-level difference is 0.0001% (ferroalloy CH4, Moderate, 2050 — rounding of the reference). LEAP totals: Baseline 22,088.3 in every year; Moderate 20,005.9 (2030) / 15,463.2 (2050); Ambitious 17,247.0 / 9,978.6 kt CO2-eq.
- In `scripts/build_leap_energy_scenarios.py` and `scripts/reconcile_leap_energy_scenarios.py` the path to `LEAPMCPBridge.exe` is now built from the `LOCALAPPDATA` environment variable (the `--bridge` option sets another path); a typo in the description was fixed. A re-run of the Energy reconciliation gave the same result: 2,968 comparisons, 16 out of tolerance (the known 100.08% share sum), exit code 1.
- The model, expressions and scenarios in LEAP were not changed: results were only read.

### New official documents for the article (26 December 2026)

- `data/raw/official/power/kz_nuclear_strategy_2050.docx`: Nuclear Industry Strategy to 2050, file from gov.kz. The date and number of the decree are blank in the file. The details "15 April 2026, No. 1233" were seen only in a search result for the prg.kz database; the page itself could not be opened, so they need to be checked against the official publication.
- `data/raw/official/energy_policy/mirror_uchet_U2400000568_green_economy_concept_amendments.html`: Decree No. 568 of 10 June 2024 (amendments to the Green Economy Concept), an unofficial copy from zakon.uchet.kz. The official page on adilet.zan.kz was not opened.
- `data/raw/official/kazakhstan_btr1/kz_btr1_ru.pdf`: first Biennial Transparency Report, copy from the UNDP website; PDF pp. 111–120 were read.
- Rows K363–K398 were added to `data/metadata/energy_scenario_levers_kz.csv` and three records to `energy_source_manifest.csv`. These values are not used in the scenarios.
- `scripts/analyze_energy_supporting_checks.py` has new checks: energy intensity from the 2021 level, the split of fuel by plant type, the official nuclear target for 2040 and 2050, numerical targets outside Official plans, hydropower and hydrogen, and the last year of the step in the statistics. The scenarios and their results were not changed.

### Recalculation of the Energy scenarios (26 December 2026)

- No new sources were downloaded. Rows K399–K408 from `kz_btr1_ru.pdf` (Table 2.31, PDF pp. 119–120) were added to `energy_scenario_levers_kz.csv`: output of large and small hydropower for 2025–2040 and zero hydrogen output in 2035 and 2040.
- Now used in the calculation: the split of plant fuel by plant type (efficiencies 40.9112% and 48.9654% instead of 44.7478%), rows K363–K364 (nuclear 6.0 and 8.4 GW), K369–K370 and K399–K408. The set of 7 scenarios and two demand variants did not change.
- Control: fuel use and emissions of 2024 did not change (289,997.8 kt); with the previous assumptions restored the previous results are obtained with a difference of 0.0.
- The coverage classes of official targets were recorded in `data/metadata/policy_target_coverage.csv` from documents already stored. The methane target comes from an IEA publication and was not checked against the NDC text.
- The new version was entered into LEAP 2027.1.0.2 and calculated on the same day: efficiencies of eight processes and 14 scenarios (1,068 expressions). Reconciliation: 2,968 comparisons, totals within 0.027%, 14 process-level rows of 2030 at 0.100–0.101%. The files are in `outputs/leap_energy/recalculated/`; the earlier files in `outputs/leap_energy/` belong to the version of 25.12.2026.
- Backups (outside git): `outputs/leap_energy/backups/full_model_2026-12-26_pre_recalc.zip` — the area before the new values were entered, SHA-256 `387B528C595212B5A69CD2DB775E06B833EA9A79CEAB9353A6ED868382DBD7F1`; `outputs/leap_energy/backups/Kazakhstan_Energy_full_model_2026-12-26.zip` — the finished area with the recalculated scenarios, SHA-256 `E8009DCF8BFF2CBE418AA9B452C98DE27B519305C89628F5BBB2056DBF7E7B84`.

### Second Biennial Transparency Report of Kazakhstan (26 December 2026)

- `data/raw/official/kazakhstan_btr2/kz_btr2_nc9_en.pdf`: Second Biennial Transparency Report and Ninth National Communication (BTR2/NC9), English text, 288 pages; PDF pp. 103, 106 and 108–112 were read. The projection starts from 2024; energy was calculated in LEAP and the scenario with additional measures outside LEAP.
- Rows K409–K426 were added to `data/metadata/energy_scenario_levers_kz.csv` and one record to `energy_source_manifest.csv`. These values are not used in the scenarios; they serve for comparison.

### NDC 3.0 targets from the second Biennial Transparency Report (26 December 2026)

- In the same file `kz_btr2_nc9_en.pdf`, PDF pp. 44, 66–68, 73, 76, 94 and 286–287 were also read. The full text of NDC 3.0 was not opened: the targets are taken from this description.
- Rows K427–K433 were added to `data/metadata/energy_scenario_levers_kz.csv`: −17% and up to −25% of emissions, at least 20% renewable and 35% low-carbon sources, −42% methane (a conditional target), and, for comparison, efficiencies of 75% for boilers and 58% for the heat supply system.
- In `data/metadata/policy_target_coverage.csv` the 2035 targets were added to electricity, and the report became the basis of the methane target (IEA is the second source). The classes did not change.
- The dates differ: submission to the UNFCCC on 26 November 2025 (pp. 66, 68), "adopted in December 2025" (p. 44), approval on 31 December 2025 (NID 2026, p. 19). Probably the document was first submitted and then approved; the sources give no direct explanation.
- The check of the 2035 targets was added to `scripts/analyze_policy_coverage.py`; the earlier rows of the result did not change. The scenarios and the LEAP files were not changed.

### CO2 capture, emissions trading and nuclear power: new checks of the targets (26 December 2026)

- In `kz_btr2_nc9_en.pdf`, PDF pp. 71, 74, 77 and 107–108 were also read, and in Decree No. 568 Section 3.4 (unofficial copy). Rows K434–K446 were added to `data/metadata/energy_scenario_levers_kz.csv`: CO2 capture at thermal plants, the trading limit of 163.6 Mt and the threshold of 20 thousand t, the second nuclear unit, indicators of the scenarios of the Concept and building classes. These values are not used in the scenarios.
- New source: `data/raw/literature/agora_2025/agora_energiewende_kazakhstan_power_2035.pdf` (Agora Energiewende, 5 May 2025; PDF p. 3 read). The Climate Action Tracker page (version of 31.01.2024) was read online and not stored. Only the abstract of the PyPSA-KZ article (DOI 10.30919/es1085) was read.
- `scripts/analyze_energy_supporting_checks.py`: the exit from coal now changes only coal and not the whole remainder of generation (before, minor fuels too). All numerical targets together: 301.1 and 338.8 Mt in 2050 instead of 300.5 and 338.2.
- `scripts/analyze_policy_coverage.py`: added CO2 capture (90%, an assumption from the literature), the upper bound of coverage by emissions trading, nuclear power as in the report, the reason why the target for industry raises emissions, and all targets under other assumptions.
- The scenarios, their results and the LEAP files were not changed.
