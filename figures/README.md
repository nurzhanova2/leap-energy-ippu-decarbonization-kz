# Figures

Русская версия: [README_ru.md](README_ru.md).

| Figure | Description | Reproducible source |
|---|---|---|
| `figure_1_ippu_total_emissions_1990_2023.png` | Total historical IPPU emissions | Historical extraction scripts and CRT 2025 |
| `figure_2_ippu_category_composition_1990_2023.png` | Historical category composition | Historical extraction scripts and CRT 2025 |
| `figure_3_crf_2023_vs_crt_2025_total_ippu_comparison.png` | CRF–CRT comparison | Version-comparison script |
| `figure_4_leap_ippu_scenario_pathways_2024_2050.png` | LEAP scenario pathways | `scripts/analyze_leap_scenarios.py` |
| `figure_5_leap_ippu_avoided_emissions_2024_2050.png` | Avoided emissions by process group | `scripts/analyze_leap_scenarios.py` |
| `figure_4_leap_ippu_scenario_pathways_2024_2050_crt2026.png` | Journal version: main scenarios on the CRT 2026 inventory 2024 base | `scripts/analyze_leap_scenarios.py --inventory crt2026` |
| `figure_5_leap_ippu_avoided_emissions_2024_2050_crt2026.png` | Journal version: avoided emissions by process group | `scripts/analyze_leap_scenarios.py --inventory crt2026` |
| `figure_6_leap_ippu_growth_sensitivity_2024_2050_crt2026.png` | Journal version: activity growth with presented and literature-based factors | `scripts/analyze_leap_sensitivity.py` |
| `figure_7_leap_ippu_tornado_2050_crt2026.png` | Journal version: effect of one assumption at a time in 2050 | `scripts/analyze_leap_sensitivity.py` |
| `figure_1_ippu_total_emissions_1990_2024_crt2026.png` | Journal version (CRT 2026): total historical IPPU emissions | `scripts/analyze_ippu_timeseries.py --inventory crt2026` |
| `figure_2_ippu_category_composition_1990_2024_crt2026.png` | Journal version (CRT 2026): category composition | `scripts/analyze_ippu_timeseries.py --inventory crt2026` |
| `figure_3_crt_2025_vs_crt_2026_total_ippu_comparison_crt2026.png` | Journal version: recalculation between CRT 2025 and CRT 2026 | `scripts/analyze_ippu_timeseries.py --inventory crt2026` |
| `figure_8_energy_scenario_pathways_2024_2050_crt2026.png` | Energy sector: emissions in 2030 and 2050 in seven exploratory scenarios under two demand variants; lines: the 2024 level and the Strategy level for all sectors | `scripts/analyze_leap_energy_scenario_summary.py` |
| `figure_9_energy_combined_by_sector_2050_crt2026.png` | Energy sector: Combined scenario against the baseline by sector group, 2050 | `scripts/analyze_leap_energy_scenario_summary.py` |
| `figure_10_country_coal_share_and_intensity_2000_2025.png` | Coal share of generation and emissions per kWh, Kazakhstan and comparison countries (Ember) (Figure S7 of the joint article) | `scripts/analyze_country_comparison.py` |
| `figure_11_country_coal_plans_index.png` | Coal in power: official plans of comparison countries and model scenarios for Kazakhstan, change over each plan period (Figure 10 of the joint article) | `scripts/analyze_country_comparison.py` |
| `figure_12_energy_ippu_emissions_1990_2024_crt2026.png` | Energy and IPPU emissions in selected years 1990–2024: two panels with different scales (Figure 1 of the joint article) | `scripts/plot_article_figures.py` |
| `figure_13_ippu_common_growth_2050_crt2026.png` | IPPU: three scenarios in 2050 with constant production and with common growth with Energy (Figure 5 of the joint article) | `scripts/plot_article_figures.py` |
| `figure_14_energy_gap_to_strategy_2050_crt2026.png` | Energy emissions left in 2050 when groups of sources are removed fully beyond Combined, against the Strategy level; back-calculation, not a scenario (Figure 8 of the joint article) | `scripts/analyze_energy_gap_to_strategy.py` |
| `figure_15_energy_scenario_sensitivity_2050_crt2026.png` | Change in Energy emissions in 2050 when one assumption changes, Official plans and Combined, high demand; sensitivity analysis, not a scenario (Figure 9 of the joint article) | `scripts/analyze_energy_scenario_sensitivity.py` |
| `figure_16_country_ippu_per_person_and_structure.png` | IPPU emissions per person and their structure, Kazakhstan and six countries, latest available year (Figure 11 of the joint article) | `scripts/analyze_country_ippu_comparison.py` |
| `figure_17_policy_target_coverage_2024_2050_crt2026.png` | Emission sources with and without an official numerical target, 2024 and the 2050 baseline (Figure 6 of the joint article) | `scripts/plot_article_figures.py` |
| `figure_18_all_numerical_targets_2030_2050_crt2026.png` | Energy and IPPU emissions if all numerical targets are met, against the Strategy level; a check, not a scenario (Figure 7 of the joint article) | `scripts/plot_article_figures.py` |

Figures 1–5 without a suffix use the CRT 2025 submission and are kept for the comparison of submissions; the versions with the suffix `_crt2026` are the main ones. Figures 4–7 cover only the explicit process-emissions boundary described in [the scenario protocol](../docs/leap_scenarios_2023_2050_en.md); they are not national-total IPPU projections.

Figures 8–9 cover the Energy sector (IPCC sector 1) and are drawn from the Python calculation; LEAP 2027.1.0.2 gives the same totals within 0.027%; see [the energy scenario protocol](../docs/leap_energy_scenarios_2024_2050_en.md). Figures 10–11 belong to the [country comparison](../docs/country_comparison_en.md).
