# Country comparison: Kazakhstan against six countries

Русская версия: [country_comparison.md](country_comparison.md).

## Purpose and status

This document compares Kazakhstan's energy sector with six countries: Poland and South Africa (coal-based power systems with adopted transition plans), Russia and Azerbaijan (commodity exporters), Uzbekistan and Kyrgyzstan (neighbours). It answers two questions: where Kazakhstan stands today, and how its coal plans differ from the plans of these countries.

This is a first pass. The comparison is descriptive: it does not assess compliance with commitments and does not rank countries.

## Data

- **Indicators for 1990–2025** — the Our World in Data and Ember datasets: `data/processed/country_comparison_indicators.csv`. These indicators do not equal national inventory totals.
- **Targets and plans** — official documents of the six countries: `data/metadata/country_scenarios_comparison.csv` (rows C001–C473, with pages). Kazakhstan's targets come from the Strategy on Achieving Carbon Neutrality by 2060 (rows K003–K006 of `energy_scenario_levers_kz.csv`).
- **Kazakhstan after 2024** — the exploratory model scenarios, see the [energy scenario protocol](leap_energy_scenarios_2024_2050_en.md). These are not official plans.

The summary tables and figures are built by `scripts/analyze_country_comparison.py`.

## Where Kazakhstan stands today

| Country | Coal share of generation, % (2025) | Emissions per kWh, g CO2eq (2025) | Wind and solar share, % (2025) | GHG per capita excluding land use, t CO2eq (2024) | Energy per unit of GDP, kWh per $ (2022) |
|---|---:|---:|---:|---:|---:|
| Kazakhstan | 58.2 | 812 | 5.9 | 15.7 | 1.63 |
| Poland | 50.6 | 591 | 25.2 | 8.1 | 0.96 |
| South Africa | 81.3 | 699 | 12.7 | 7.9 | 1.86 |
| Russia | 17.7 | 447 | 0.6 | 15.4 | 2.31 |
| Azerbaijan | 0.0 | 631 | 1.9 | 4.7 | 1.20 |
| Uzbekistan | 6.6 | 997 | 12.4 | 4.6 | 1.51 |
| Kyrgyzstan | 5.6 | 80 | 0.6 | 2.2 | 1.66 |
| World | 33.1 | 459 | 17.4 | 5.4 | 1.30 |

Sources: the first three columns — Ember; emissions per capita — OWID CO2; energy per unit of GDP — OWID Energy (GDP in 2011 international dollars).

- In greenhouse gas emissions per capita Kazakhstan is above all comparison countries: 15.7 t, almost three times the world level. Since 2000 the indicator has risen from 10.7 t; in Poland and South Africa it fell over the same period.
- In the coal share of generation Kazakhstan is second after South Africa.
- Emissions per kWh in Kazakhstan are second after Uzbekistan. The value for Uzbekistan (997 g with gas dominating) looks too high; it is given as in the source.

## What changed in 2000–2025

| Country | Coal share of generation, %: 2000 → 2015 → 2025 | Coal generation, TWh: 2015 → 2025 | Emissions per kWh, g: 2000 → 2025 |
|---|---|---|---|
| Kazakhstan | 69.5 → 70.4 → 58.2 | 64.5 → 72.5 | 781 → 812 |
| Poland | 94.9 → 79.4 → 50.6 | 130.5 → 87.3 | 955 → 591 |
| South Africa | 93.1 → 90.9 → 81.3 | 227.3 → 197.5 | 799 → 699 |
| Russia | 20.0 → 14.9 → 17.7 | 158.6 → 211.2 | 470 → 447 |
| World | 38.1 → 38.8 → 33.1 | 9,335.7 → 10,596.8 | 528 → 459 |

- In Kazakhstan the coal share fell but coal generation grew: demand grew faster than the mix changed. Emissions per kWh therefore did not fall in 25 years.
- In Poland coal generation fell by a third over 2015–2025, and emissions per kWh fell from 826 to 591 g. The wind and solar share rose from 6.6% to 25.2%; in Kazakhstan from 0.2% to 5.9%.
- Peak of coal generation in the Ember series: Poland 2006, South Africa 2007, Kazakhstan 2018, Russia 2023.

See [figure 10](../figures/figure_10_country_coal_share_and_intensity_2000_2025.png).

## Emission targets

| Country | Target | Form of the target | Neutrality |
|---|---|---|---|
| Kazakhstan | 324.4 Mt net in 2030 against 381.7 Mt in 1990 (−15%); 209.9 Mt in 2040; 95.4 Mt in 2050 (K003–K005) | absolute net level | 2060 (K006) |
| Poland | −43.3…−52.7% against 1990 in 2030, including land use (C053) | percent against 1990; range between the plan's two scenarios | not in the documents reviewed |
| South Africa | 350–420 Mt in 2030; 320–380 Mt in 2035 (C306, C307) | absolute net range | net-zero CO2 emissions by 2050 (C308) |
| Russia | to 70% of the 1990 level in 2030; to 65–67% in 2035, taking removals into account (C309, C310) | level against 1990, net | not later than 2060 (C313) |
| Azerbaijan | −40% against 1990 in 2035, with international support (C361) | percent against 1990, conditional | not in the documents reviewed |
| Uzbekistan | −35% of emissions per unit of GDP against 2010 in 2030 (C375) | intensity | not in the documents reviewed |
| Kyrgyzstan | −18% (unconditional) and −30% (conditional) against the baseline in 2030 (C429, C430) | deviation from a rising baseline | 2050 (C443) |

The targets have different forms, different base years and different treatment of removals. Percentages cannot be compared directly between countries.

## Coal plans in the power sector

None of the reviewed documents of the seven countries sets a date for ending coal in power generation. But the plans differ in direction.

| Country | What the plan says | Rows |
|---|---|---|
| Poland | coal generation 88.2 TWh in 2025, 44.9 in 2030, 13.2 in 2035, 0 in 2040 (scenario with additional measures); 97.7 → 56.5 → 38.4 → 12.4 (with existing measures). The plan sets no phase-out date; mining of thermal hard coal ends in 2049 at the latest (main plan document, pp. 13 and 124) | C072–C075, C095–C103, C070, C148 |
| South Africa | Eskom coal capacity in operation: 39.6 GW in 2025, 31.4 in 2030, 23.5 in 2035 (2022 investment plan, JET IP). The later IRP 2025 (p. 21) shows slower retirement: about 27 GW in 2035, read off a chart. No new coal is planned to 2042 | C294–C296, C250 |
| Russia | coal generation 165.0 billion kWh in 2023, 196.9 in 2036, 164.3 in 2042; share 14.3% → 11.2% | C334–C339 |
| Uzbekistan | coal plant capacity falls from 2.5 GW (2019) to 1.7 GW (2030), while generation rises to 10 billion kWh | C405, C406, C412 |
| Kyrgyzstan | replacement of the coal-fired Bishkek CHP-1; no date | C453 |
| Azerbaijan | no coal in generation | — |

Kazakhstan in the model scenarios (coal generation, 2024 = 69.5 TWh):

| Scenario | 2030 | 2040 | 2050 | 2050 against 2024 |
|---|---:|---:|---:|---:|
| Official plans, high demand | 71.1 | 50.9 | 56.5 | −19% |
| Official plans, low demand | 61.8 | 39.1 | 43.2 | −38% |
| Low-carbon power, high demand | 81.7 | 25.8 | 3.9 | −94% |

See [figure 11](../figures/figure_11_country_coal_plans_index.png).

## Industrial processes (IPPU)

The countries were not modelled: this is a comparison of inventories and plans. Full tables are in the [supplement](article/supplement_en.md), Tables S22–S25.

| Country, year | IPPU, Mt CO2eq | Per person, t | Share of emissions excluding land use, % | Metals in IPPU, % |
|---|---:|---:|---:|---:|
| Kazakhstan, 2024 | 25.8 | 1.25 | 7.2 | 47.6 |
| Russia, 2024 | 241.3 | 1.67 | 11.3 | 43.8 |
| South Africa, 2024 | 30.4 | 0.47 | 6.4 | 51.8 |
| Poland, 2022 (metals: 2020) | 23.7 | 0.62 | 6.2 | 7.5 |
| Kyrgyzstan, 2023 | 2.0 | 0.28 | 10.4 | 0.1 |
| Azerbaijan, 2024 (GWP not stated) | 2.9 | 0.28 | 4.3 | — |
| Uzbekistan, 2017 (AR4) | 8.5 | 0.27 | 4.5 | 12.3 |

- Only Kazakhstan, Russia and South Africa are fully comparable: the same year, AR5, all categories.
- In emissions per person Kazakhstan is second after Russia.
- The share of metals in Kazakhstan is close to South Africa and Russia and much higher than in Poland. For Poland and South Africa, however, it is not known whether coke and blast furnace gas are assigned to processes or to fuel, so part of the difference may come from accounting.
- A projection for the whole sector was found only for Poland and Kyrgyzstan.

See [figure 16](../figures/figure_16_country_ippu_per_person_and_structure.png).

## What follows

- **Kazakhstan's official plans are closer to Russia's than to Poland's.** In the official-plans scenario coal generation falls by 19–38% by 2050. Poland plans such a fall within five years (by 42–49% by 2030), South Africa within ten (capacity by 41% by 2035 under the 2022 plan).
- **The coal share falls, the volume hardly does.** In the official-plans scenario the coal share falls from 58.6% to 21.9% by 2050, but generation grows 1.7–2.2 times, and absolute coal generation stays at 43–57 TWh. The same happened in 2000–2025.
- **A trajectory comparable with Poland's exists in the model** — the low-carbon power scenario (after Zhakiyev et al. 2023). It reaches the level of the Polish plan ten years later: 37% of the starting level in 2040 against 13–0% for Poland.
- **Kazakhstan's 2060 strategy requires more than the sector plans deliver.** The 2050 target is 95.4 Mt net for the whole economy, while in the official-plans scenario the energy sector alone gives 377–455 Mt.

## Limitations

- The plans use different quantities: generation (Poland, Russia), capacity (South Africa). Figure 11 shows only the change between the first and the last year of each series; the periods differ between series.
- Coverage differs. The South African series covers Eskom plants only. Russia's General Scheme gives 165.0 billion kWh of coal generation in 2023, while Ember gives 215.1 TWh.
- The Kazakhstan lines are results of exploratory scenarios, not official documents. The official-plans scenario contains author assumptions (see the protocol).
- Uzbekistan's NDC 3.0 and Azerbaijan's 2023 NDC were not obtained. The texts of Russia's NDCs were not seen; its targets come from decrees.
- "Not in the documents reviewed" means only that: absence in the collected files, not absence of a commitment. For example, the EU-wide target for Poland is not covered here.
- Six values of South Africa's IRP 2025 are read off charts and do not enter the calculation. The approximate 2035 value (about 27 GW) in the table of plans is also read off a chart; Figure 11 shows the 2022 JET IP series.
- Ember data use lifecycle emission factors and differ from OWID for Kazakhstan (coal generation in 2025: 72.5 and 67.1 TWh).
- **IPPU.** The data for South Africa come from a draft report. Uzbekistan is for 2017 in AR4. Azerbaijan publishes one rounded total without naming the potentials. Files on unfccc.int were not obtained: the 2026 inventory of Poland, the NID and first biennial report of South Africa, the first biennial reports of Azerbaijan and Uzbekistan, the 2024 tables of Uzbekistan, the full NID of Kyrgyzstan for 1990–2023.

## Reproducibility

```
python3 scripts/extract_country_comparison.py
python3 scripts/analyze_country_comparison.py
python3 scripts/analyze_country_ippu_comparison.py
```

| File | Content |
|---|---|
| `data/processed/country_comparison_summary.csv` | selected indicators by country in reference years |
| `data/processed/country_coal_plans_index.csv` | coal in power in plans and scenarios: values and index |
| `figures/figure_10_country_coal_share_and_intensity_2000_2025.png` | coal share and emissions per kWh in 2000 and 2025 |
| `figures/figure_11_country_coal_plans_index.png` | countries' coal plans and scenarios for Kazakhstan |
| `data/metadata/country_ippu_comparison.csv` | IPPU: values and measures copied from the documents, with pages |
| `data/processed/country_ippu_comparison.csv` | IPPU: all values with year, GWP and source |
| `data/processed/country_ippu_comparison_checks.csv` | IPPU: sums and cross-checks |
| `figures/figure_16_country_ippu_per_person_and_structure.png` | IPPU per person and structure |
