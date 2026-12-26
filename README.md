# Are official plans enough? Energy and industrial process emission scenarios for Kazakhstan to 2050

**Language:** [Русский](README_ru.md) · [English](README.md)

Zarina Nurzhanova, Ayagoz Khamzina, Nurkhat Zhakiyev  
Astana IT University, Astana, Kazakhstan

Research materials for one article: data, scripts, scenario protocols, figures and manuscript drafts. The article is a complete draft in English and Russian; the journal is not chosen yet.

## Research question

Are the official plans of Kazakhstan sufficient to bring energy and industrial-process emissions to the levels of the Carbon Neutrality Strategy by 2050? Which emission sources have official numerical targets, are these targets compatible, and what remains if all of them are met?

The study covers two IPCC sectors with base year 2024 and horizon 2050:

- **Energy (sector 1):** fuel combustion (1.A) and fugitive emissions (1.B), 290,057 kt CO2eq in 2024;
- **Industrial Processes and Product Use (sector 2, IPPU):** 15 process-emission branches of mineral, metal and chemical industry, 22,088 kt CO2eq or 85.6% of IPPU emissions in 2024.

It also compares Kazakhstan with Poland, South Africa, Russia, Azerbaijan, Uzbekistan and Kyrgyzstan.

> [!IMPORTANT]
> All scenarios are exploratory. They are not a forecast, not a least-cost pathway and not an assessment of NDC compliance. Results apply only to the stated model boundary.

## What is ready

| Component | Coverage | Status |
|---|---|---|
| Historical IPPU emissions and three reporting cycles | CRT 2026 (1990–2024), compared with CRF 2023 and CRT 2025 | complete |
| IPPU activity-data comparability | clinker, lime, iron and steel, ferroalloys, aluminium, zinc | complete |
| IPPU scenarios, 2024–2050 | Baseline, Moderate, Ambitious; literature-based factors; growth variants; sensitivity | computed with LEAP `Interp()` expressions, reproduced in Python |
| Energy sector data | CRT 2026 (1990–2024), BNS energy balance 2021–2025, demand drivers | complete |
| Energy base year 2024 | 81 demand fuel branches in 19 subsectors, power and heat modules, 16 fugitive branches | calculated in full in LEAP 2027.1.0.2 |
| Energy scenarios, 2024–2050 | seven scenarios under two demand variants (14 runs) | calculated in Python and in LEAP 2027.1.0.2; totals differ by no more than 0.027% |
| Official targets | coverage of emission sources, all targets met together, compatibility of documents | calculated in Python; the classes still need an independent check by a second person |
| Country comparison | six countries and the world: energy, IPPU, targets, coal plans | complete |
| Article | main text, supplement and Word files in English and Russian | complete draft |

## Main results

**The official targets found are not sufficient.** The Strategy allows 135.8 Mt CO2eq in 2050 for all sectors without land use. Energy alone emits more in all seven scenarios and in every check with all targets met. Only Combined falls below this level, to 128.8 Mt, if all favourable assumptions coincide under low demand.

### Energy sector, Mt CO2eq (2024: 290.0 in every scenario)

| Scenario | 2030, low demand | 2030, high demand | 2040, low demand | 2040, high demand | 2050, low demand | 2050, high demand |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 327.1 | 351.8 | 383.0 | 439.9 | 439.2 | 536.3 |
| Official plans | 316.2 | 339.3 | 334.1 | 382.2 | 377.1 | 455.0 |
| Coal to gas | 317.4 | 341.4 | 352.3 | 404.9 | 386.8 | 472.6 |
| Low-carbon power | 320.9 | 346.3 | 327.6 | 373.4 | 346.2 | 416.7 |
| Efficiency | 318.4 | 342.8 | 358.1 | 412.6 | 392.9 | 482.8 |
| Methane | 319.6 | 344.2 | 366.0 | 422.2 | 415.8 | 511.7 |
| Combined | 299.6 | 324.4 | 270.0 | 311.4 | 242.4 | 304.8 |

*Official plans* contains only the targets for the electricity generation mix, not all official plans.

### If all the official targets found are met

These are checks, not scenarios. Energy sector, 2050, Mt CO2eq.

| Check | Low demand | High demand |
|---|---:|---:|
| All targets met | 301.1 | 338.8 |
| Without the conditional targets (methane, exit from coal) | 340.3 | 381.0 |
| All targets and CO2 capture at all power plants | 274.5 | 309.4 |
| All targets and CO2 capture at power plants and in the heat part of CHP plants | 218.1 | 249.8 |

Sources with a target of their own to 2050 account for 41–66% of Energy emissions in 2024, depending on how plant fuel is split and how heat is counted. No targets were found for individual IPPU processes; some plants are under the emissions trading cap to 2030.

Assumptions, sources and limitations: [energy scenario protocol](docs/leap_energy_scenarios_2024_2050_en.md).

### IPPU, kt CO2eq (CRT 2026 base, 2024: 22,088)

| Scenario | 2030, constant production | 2050, constant production | 2050, growth, low demand | 2050, growth, high demand |
|---|---:|---:|---:|---:|
| Baseline | 22,088 | 22,088 | 36,403 | 47,499 |
| Moderate mitigation | 20,006 | 15,463 | 25,484 | 33,252 |
| Ambitious mitigation | 17,247 | 9,979 | 16,445 | 21,458 |

The values exclude F-gases, aluminium PFCs, several minor IPPU sources and industrial fuel combustion. Category 2.A.4 is kept without mitigation. Details: [IPPU scenario protocol](docs/leap_scenarios_2023_2050_en.md) and [Section 3.5 of the article](docs/article_full_en.md).

### Country comparison

In 2025 coal supplied 58.2% of Kazakhstan's electricity (Poland 50.6%, South Africa 81.3%, world 33.1%). In the Official plans scenario Kazakhstan's coal generation falls by 19–38% by 2050; Poland plans a 42–49% fall by 2030. IPPU emissions are 1.25 t CO2eq per person in Kazakhstan, 1.67 t in Russia, 0.62 t in Poland and 0.47 t in South Africa. Details: [country comparison](docs/country_comparison_en.md).

## Navigate the project

| To… | Read |
|---|---|
| read the article | [manuscript](docs/article_full_en.md) and [supplement](docs/article_full_supplement_en.md) |
| open the article in Word | [article](outputs/article/article_draft_en.docx) and [supplement](outputs/article/article_draft_supplement_en.docx) |
| check the classes of official targets | [target coverage table](data/metadata/policy_target_coverage.csv) and [register of targets](data/metadata/energy_scenario_levers_kz.csv) |
| check the reconciliation with LEAP | [LEAP outputs](outputs/README.md) |
| understand the questions, scope and contribution | [research design](research_design_en.md) |
| review the Energy sector scenarios | [energy scenario protocol](docs/leap_energy_scenarios_2024_2050_en.md) |
| see how the Energy model is structured | [model structure](docs/leap_energy_model_structure_en.md) and [build runbook](docs/leap_energy_build_runbook_en.md) |
| compare Kazakhstan with other countries | [country comparison](docs/country_comparison_en.md) |
| read the earlier IPPU manuscript draft | [manuscript](docs/manuscript_full_en.md) |
| review the IPPU scenarios and sensitivity | [IPPU scenario protocol](docs/leap_scenarios_2023_2050_en.md) and [scenario rationale](docs/scenario_rationale_en.md) |
| check data provenance and hashes | [acquisition log](docs/data_acquisition_log_en.md) and [source registry](data/metadata/source_registry.csv) |
| check the references | [BibTeX library](docs/references.bib) and [check log](data/metadata/references_check.csv) |
| locate all documents | [documentation index](docs/README_en.md) |
| locate all figures | [figure index](figures/README.md) |

## Reproduce

Raw files are kept locally in `data/raw/` and are not distributed with the repository. Download them from the URLs in [`source_registry.csv`](data/metadata/source_registry.csv) and [`energy_source_manifest.csv`](data/metadata/energy_source_manifest.csv) and check them against the recorded SHA-256. Scripts never modify files in `data/raw/`.

Requirements: Python 3.11 with `openpyxl` and `matplotlib`; `pypdf` and `PyMuPDF` only for the PDF utilities; `python-calamine` and the `bsdtar` command only for `analyze_energy_decline_2018_2024.py` (`python-calamine` also for `analyze_country_ippu_comparison.py`). Run the scripts from the repository root.

```bash
# IPPU: inventory extraction and comparison of submissions
python scripts/extract_ippu_emissions.py
python scripts/extract_ippu_emissions.py --inventory crt2026
python scripts/extract_ippu_activity_data.py
python scripts/extract_ippu_activity_data.py --inventory crt2026
python scripts/extract_crt_subcategory_emissions.py --inventory crt2025
python scripts/extract_crt_subcategory_emissions.py --inventory crt2026
python scripts/extract_crt_2a4_subcategories.py
python scripts/extract_crt_2a4_subcategories.py --inventory crt2026
python scripts/compare_unfccc_versions.py
python scripts/compare_unfccc_versions.py --pair crt2025_crt2026
python scripts/compare_unfccc_versions.py --pair three_submissions
python scripts/extract_bns_2021.py
python scripts/compare_bns_unfccc_2021.py
python scripts/analyze_ippu_timeseries.py
python scripts/analyze_ippu_timeseries.py --inventory crt2026

# IPPU: scenarios and sensitivity
python scripts/build_leap_parameters.py --inventory crt2026
python scripts/analyze_leap_scenarios.py
python scripts/analyze_leap_scenarios.py --inventory crt2026
python scripts/analyze_leap_sensitivity.py

# Energy: data, base year and scenarios
python scripts/extract_energy_balance.py
python scripts/extract_energy_crt.py
python scripts/extract_energy_crt.py --inventory crt2026
python scripts/extract_energy_drivers.py
python scripts/compare_energy_balance_crt.py
python scripts/analyze_energy_decline_2018_2024.py
python scripts/build_leap_energy_branch_plan.py 2024 --inventory crt2026
python scripts/build_leap_energy_scenario_parameters.py
python scripts/analyze_leap_energy_scenarios.py
python scripts/analyze_leap_energy_scenario_summary.py
python scripts/analyze_energy_gap_to_strategy.py
python scripts/analyze_energy_scenario_sensitivity.py

# IPPU under the same industrial growth as Energy
python scripts/analyze_leap_ippu_common_growth.py

# Energy: supporting checks and coverage by official targets (they read the IPPU growth results)
python scripts/analyze_energy_supporting_checks.py
python scripts/analyze_policy_coverage.py

# Country comparison
python scripts/extract_country_comparison.py
python scripts/analyze_country_comparison.py
python scripts/analyze_country_ippu_comparison.py

# New figures of the joint article
python scripts/plot_article_figures.py

# Numbers of the earlier IPPU manuscript against the CSV files
python scripts/check_manuscript_numbers.py

# Assemble the article from docs/article (--docx also writes Word drafts; needs pandoc and python-docx)
python scripts/build_article_full.py --docx

# Numbers, numbering and references of the article
python scripts/check_article_numbers.py
```

The whole sequence was run in this order on 26 December 2026 and takes about four minutes. It reproduced every CSV file and every figure of the article without changes; the Word files differ only in the date of saving. Three figures of the CRT 2025 base (Figures 1–3 without the suffix `_crt2026`) are kept in their earlier design; a new run draws the same data in the present design. `build_leap_energy_model.py`, `reconcile_leap_energy_base_year.py`, `build_leap_energy_scenarios.py` and `reconcile_leap_energy_scenarios.py` need Windows with LEAP installed and are not part of the sequence.

IPPU files with the suffix `_crt2026` use the CRT 2026 inventory and are the main version. Files without a suffix use CRT 2025; they are kept because the article compares the two submissions and the two model bases.

## Structure

```text
.
├── data/
│   ├── raw/          # unchanged primary files (local only)
│   ├── processed/    # reproducible CSV extractions, comparisons and scenario results
│   └── metadata/     # source registry, parameters, literature values and crosswalks
├── docs/             # bilingual documentation, protocols, article and references.bib
├── figures/          # Figures 1–18 and index
├── outputs/          # Word files of the article, LEAP exchange files and reconciliation
├── scripts/          # extraction, comparison, scenarios and quality control
├── research_design_ru.md
└── research_design_en.md
```

## Sources

- UNFCCC: Kazakhstan CRT 2026 and NID 2026; CRT 2025, CRF 2023, NID 2025 and NIR 2023 for the comparison of submissions;
- Bureau of National Statistics of the Republic of Kazakhstan (BNS): production statistics, fuel and energy balance, demand drivers;
- official plans of Kazakhstan and of the comparison countries (NDCs, strategies, energy plans);
- Our World in Data and Ember for cross-country indicators;
- IPCC 2006 Guidelines and 2019 Refinement; IPCC AR5 GWP100 (CO2 = 1, CH4 = 28, N2O = 265);
- published pathways for scenario assumptions (IEA, IPCC AR6, EU BREF, industry roadmaps, Kazakhstan studies), listed in [references.bib](docs/references.bib) and the lever tables in `data/metadata/`.

## Open items

1. Independent check of the [classes of official targets](data/metadata/policy_target_coverage.csv) by a second person.
2. Full text of Kazakhstan's NDC 3.0 and the order on the 2026–2030 carbon budget; the article uses their description in the second Biennial Transparency Report.
3. Literature search in Scopus and Web of Science.
4. Choice of journal, order of authors, access to data and code, and the statements marked "to be completed by the authors" in the [article](docs/article_full_en.md).

## Use

When using a figure or a number, cite the primary source and keep the submission year, units and GWP framework recorded in the table.
