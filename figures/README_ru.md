# Рисунки

English version: [README.md](README.md).

| Рисунок | Содержание | Воспроизводимый источник |
|---|---|---|
| `figure_1_ippu_total_emissions_1990_2023.png` | Историческая динамика суммарных IPPU-выбросов | Скрипты извлечения исторических данных и CRT 2025 |
| `figure_2_ippu_category_composition_1990_2023.png` | Историческая структура по категориям | Скрипты извлечения исторических данных и CRT 2025 |
| `figure_3_crf_2023_vs_crt_2025_total_ippu_comparison.png` | Сопоставление CRF и CRT | Скрипт сравнения версий |
| `figure_4_leap_ippu_scenario_pathways_2024_2050.png` | Сценарные траектории LEAP | `scripts/analyze_leap_scenarios.py` |
| `figure_5_leap_ippu_avoided_emissions_2024_2050.png` | Предотвращённые выбросы по группам процессов | `scripts/analyze_leap_scenarios.py` |
| `figure_4_leap_ippu_scenario_pathways_2024_2050_crt2026.png` | Журнальная версия: основные сценарии на базе CRT 2026 inventory 2024 | `scripts/analyze_leap_scenarios.py --inventory crt2026` |
| `figure_5_leap_ippu_avoided_emissions_2024_2050_crt2026.png` | Журнальная версия: предотвращённые выбросы по группам процессов | `scripts/analyze_leap_scenarios.py --inventory crt2026` |
| `figure_6_leap_ippu_growth_sensitivity_2024_2050_crt2026.png` | Журнальная версия: рост активности с действующими и литературными множителями | `scripts/analyze_leap_sensitivity.py` |
| `figure_7_leap_ippu_tornado_2050_crt2026.png` | Журнальная версия: влияние каждого допущения на 2050 г. | `scripts/analyze_leap_sensitivity.py` |
| `figure_1_ippu_total_emissions_1990_2024_crt2026.png` | Журнальная версия (CRT 2026): суммарные исторические выбросы IPPU | `scripts/analyze_ippu_timeseries.py --inventory crt2026` |
| `figure_2_ippu_category_composition_1990_2024_crt2026.png` | Журнальная версия (CRT 2026): структура по категориям | `scripts/analyze_ippu_timeseries.py --inventory crt2026` |
| `figure_3_crt_2025_vs_crt_2026_total_ippu_comparison_crt2026.png` | Журнальная версия: пересчёт между CRT 2025 и CRT 2026 | `scripts/analyze_ippu_timeseries.py --inventory crt2026` |
| `figure_8_energy_scenario_pathways_2024_2050_crt2026.png` | Энергетика: выбросы в 2030 и 2050 гг. в семи исследовательских сценариях в двух вариантах спроса; линии — уровень 2024 г. и уровень Стратегии для всех секторов | `scripts/analyze_leap_energy_scenario_summary.py` |
| `figure_9_energy_combined_by_sector_2050_crt2026.png` | Энергетика: сводный сценарий против базового по группам секторов, 2050 г. | `scripts/analyze_leap_energy_scenario_summary.py` |
| `figure_10_country_coal_share_and_intensity_2000_2025.png` | Доля угля в выработке и выбросы на кВт·ч, Казахстан и страны сравнения (Ember) (рисунок S7 общей статьи) | `scripts/analyze_country_comparison.py` |
| `figure_11_country_coal_plans_index.png` | Уголь в электроэнергетике: официальные планы стран сравнения и модельные сценарии для Казахстана, изменение за период каждого плана (рисунок 10 общей статьи) | `scripts/analyze_country_comparison.py` |
| `figure_12_energy_ippu_emissions_1990_2024_crt2026.png` | Выбросы энергетики и IPPU за отдельные годы 1990–2024 гг.: две панели с разными шкалами (рисунок 1 общей статьи) | `scripts/plot_article_figures.py` |
| `figure_13_ippu_common_growth_2050_crt2026.png` | IPPU: три сценария в 2050 г. при постоянном производстве и при общем росте с энергетикой (рисунок 5 общей статьи) | `scripts/plot_article_figures.py` |
| `figure_14_energy_gap_to_strategy_2050_crt2026.png` | Выбросы энергетики в 2050 г. при полном исключении групп источников сверх Combined и уровень Стратегии; обратный расчёт, не сценарий (рисунок 8 общей статьи) | `scripts/analyze_energy_gap_to_strategy.py` |
| `figure_15_energy_scenario_sensitivity_2050_crt2026.png` | Изменение выбросов энергетики в 2050 г. при изменении одного допущения, Official plans и Combined, высокий спрос; анализ чувствительности, не сценарий (рисунок 9 общей статьи) | `scripts/analyze_energy_scenario_sensitivity.py` |
| `figure_16_country_ippu_per_person_and_structure.png` | Выбросы IPPU на человека и их структура, Казахстан и шесть стран, последний доступный год (рисунок 11 общей статьи) | `scripts/analyze_country_ippu_comparison.py` |
| `figure_17_policy_target_coverage_2024_2050_crt2026.png` | Источники выбросов с официальной числовой целью и без неё, 2024 г. и базовый сценарий 2050 г. (рисунок 6 общей статьи) | `scripts/plot_article_figures.py` |
| `figure_18_all_numerical_targets_2030_2050_crt2026.png` | Выбросы энергетики и IPPU при выполнении всех числовых целей и уровень Стратегии; проверка, не сценарий (рисунок 7 общей статьи) | `scripts/plot_article_figures.py` |

Рисунки 1–5 без суффикса построены на представлении CRT 2025 и сохранены для сравнения представлений; основные — версии с суффиксом `_crt2026`. Рисунки 4–7 отражают только явно заданную границу процессных выбросов из [протокола сценариев](../docs/leap_scenarios_2023_2050.md), а не прогноз национального итога IPPU.

Рисунки 8–9 относятся к сектору «Энергетика» (сектор 1 МГЭИК) и построены по расчёту в Python; LEAP 2027.1.0.2 даёт те же итоги с точностью 0.023%; см. [протокол сценариев энергетики](../docs/leap_energy_scenarios_2024_2050.md). Рисунки 10–11 относятся к [сравнению стран](../docs/country_comparison.md).
