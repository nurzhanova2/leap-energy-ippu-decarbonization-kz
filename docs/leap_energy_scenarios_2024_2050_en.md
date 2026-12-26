# Energy sector scenarios, 2024–2050

Русская версия: [leap_energy_scenarios_2024_2050.md](leap_energy_scenarios_2024_2050.md).

## Purpose and status

This document records the assumptions and results of seven emission scenarios for Kazakhstan's Energy sector (IPCC sector 1: fuel combustion and fugitive emissions) for 2024–2050. Each scenario is calculated under two demand variants.

These are **exploratory scenarios**: not a forecast, not a least-cost pathway and not an assessment of Kazakhstan's NDC compliance. They show what follows from explicitly stated assumptions.

The calculation is done in Python by a script that repeats the formulas of the LEAP model. **On 26.12.2026 the scenarios were recalculated in Python with corrected assumptions** (split of plant fuel, nuclear plan, hydropower, hydrogen). The new version was entered into LEAP 2027.1.0.2 on the same day.

**The scenarios were entered into LEAP 2027.1.0.2 (area `Kazakhstan Energy`) and calculated by the program**: demand, power and heat plants (1.A.1.a) and fugitive emissions (1.B) in full; entry by `scripts/build_leap_energy_scenarios.py`, reconciliation by `scripts/reconcile_leap_energy_scenarios.py`. The LEAP and Python totals for 2024, 2030, 2040 and 2050 differ by at most 0.027% (of 2,968 comparisons, 14 process-level rows of 2030 in Low-carbon power and Combined exceed the 0.1% tolerance and reach 0.101%: in the source table of generation shares their sum is 100.08%, so Python produces that much more than demand, while LEAP generates exactly the demand). The two coal-mining fugitive series depend on the model's own coal use and were entered into LEAP as ready-made series from the Python calculation; LEAP computes all other series itself. Because LEAP forbids some characters in names, the scenarios are named there with braces, "Low-carbon power" as "Low carbon generation" and "Efficiency" as "Efficient use". Results are in CO2eq with 100-year AR5 GWPs: CO2 = 1, CH4 = 28, N2O = 265; CO2eq is computed by the script from gas masses (LEAP's own GWP table uses 273 for N2O).

This is a first pass. The scenario set, the low-demand variant and the author assumptions have not yet been agreed with the co-authors.

## Boundary and base year

The base year is 2024, from the CRT 2026 inventory. The structure and base-year values are described in [Structure of the energy part of the LEAP model](leap_energy_model_structure_en.md). The model reproduces 289,997.8 kt CO2eq against 290,056.5 kt in the inventory.

IPPU emissions are not part of these scenarios; they are described in the [IPPU scenario protocol](leap_scenarios_2023_2050_en.md).

## How the calculation works

- **Demand.** The use of each fuel in each subsector equals the 2024 use multiplied by an activity index and an intensity factor. A fuel shift moves part of one fuel's use to another fuel.
- **Electricity and heat.** Supply equals demand plus network losses; output is split between plant types by share; fuel input equals output divided by efficiency (electricity 40.91%, heat 48.97%; the split of fuel by plant type is in the [description of the structure](leap_energy_model_structure_en.md)).
- **Combustion emissions.** Fuel use is multiplied by the emission factor of the branch, derived from the 2024 inventory.
- **Fugitive emissions.** The 2024 emissions are multiplied by a production index and an abatement factor. For coal mining, 72.52% of production follows coal use in the model; the rest (exports) is held at the 2024 level.

Values between the given years are interpolated linearly, as LEAP's `Interp()` function does, and are held constant after the last given year.

## Two demand variants

The variants differ only in the growth of energy use of the producing sectors. GDP and population are the same in both.

| Quantity | Source | Index in 2050 (2024 = 1) |
|---|---|---:|
| GDP | MNE forecast for 2025–2029; 2030–2035 at 3.90% per year, which gives the official 4.5% average for 2026–2035; after 2035 at 3.0% per year (author assumption) | 2.555 |
| Population | UN WPP 2024, medium variant | 1.289 |
| Energy use, high demand | Ministry of Energy electricity consumption forecast to 2032 | 2.150 |
| Energy use, low demand | total generation in the reference scenario of Zhakiyev et al. (2023), Table 3 | 1.648 |

**High demand.** Electricity use to 2032 follows the Ministry of Energy forecast balance for 2026–2032; the 2032 index is 1.363. This forecast and the GDP forecast imply an elasticity of 0.816. Other energy use of the producing sectors, and electricity use after 2032, grow by this elasticity.

**Low demand.** Electricity use follows the total generation series of the reference scenario of Zhakiyev et al. (2023): 108.6 billion kWh in 2020, 122.8 in 2025, 131.3 in 2030, 165.1 in 2040, 197.7 in 2050. The 2024 value is interpolated between 2020 and 2025. The elasticity to GDP over 2024–2050 is 0.533. In 2026–2032 this variant lies below the Ministry forecast: the 2032 index is 1.151.

Residential fuels and heat grow with population in both variants.

The historical elasticity of primary energy use to GDP in the BNS series is unstable: 0.14 for 2010–2024 and 1.09 for 2015–2024. It is therefore not used.

## Scenarios

| Scenario | What changes against the baseline |
|---|---|
| Baseline | demand grows; technology and fuel mix as in 2024 |
| Official plans | electricity generation mix from official documents |
| Coal to gas | gas replaces coal in electricity, heat and buildings |
| Low-carbon power | generation mix of the carbon-neutrality scenario of Zhakiyev et al. (2023) |
| Efficiency | building retrofits, industrial efficiency, electrification of road transport |
| Methane | abatement of fugitive methane |
| Combined | low-carbon power, coal to gas in buildings and heat, efficiency and methane together |

### Official plans

| Parameter | Value | Basis |
|---|---|---|
| Gas share of generation | 27% from 2029 | Comprehensive plan for the development of the gas sector for 2025–2029 (K165) |
| RES share (wind and solar) | 15% in 2030 | updated NDC 2023 (K047) |
| Nuclear plants | 2.4 GW in 2035, 6.0 in 2040, 8.4 in 2050, linear between; capacity factor 0.9; 18.9, 47.3 and 66.2 TWh | Ministry of Energy report (K197); Nuclear Industry Strategy (K363, K364); Zhakiyev et al. 2023 (N285) |
| Hydro share | 7% from 2035 | Energy Balance to 2035 as reported by IEA (2022) (K297) |
| Alternative sources | 50% in 2050; 30% in 2040 is exceeded | updated NDC 2023 (K048); Decree No. 568 (K369, K370) |

Author assumptions: the start year of the nuclear plant (2035); reading "alternative sources" as the sum of wind, solar, hydro and nuclear; splitting RES between wind and solar in 2024 proportions. The hydro share is constant after 2035, so its output grows with demand: to 13.8–18.1 TWh in 2050.

Wind and solar take what nuclear and hydro leave of the 50% in 2050; between 15% in 2030 and this remainder the share changes linearly. Coal covers the remaining demand after gas and minor fuels. It follows that:

- **In 2050 the new nuclear plants displace wind and solar, not coal.** The share of alternative sources is fixed (50%), so the larger nuclear plan does not change 2050 emissions. Wind and solar give 18.6 TWh under low demand (less than the 19.5 in 2030) and 44.7 under high demand. If nuclear displaced coal, 2050 emissions would be 341.8 and 421.4 Mt.
- **In 2040 nuclear displaces coal**: alternative sources give 48.0% and 46.6% of generation against a target of 30%. Nuclear and hydro together already exceed 30%. The path is kept above the target because otherwise wind and solar would have to fall to zero in 2040.

No fuel targets for heat production were found in official documents; heat stays as in the baseline.

### Coal to gas

- Gas share of electricity generation: 38% in 2035 (Energy Balance to 2035 as reported by IEA 2022, K295), then at the same pace to 57.6% in 2050 (author assumption).
- The same pace in percentage points is applied to heat production: 42.1% in 2035 and 61.7% in 2050 (author assumption).
- Coal in the residential and commercial sectors is fully replaced by gas by 2040. The date comes from the draft Carbon Neutrality Doctrine as reported by IEA 2022 (K314); replacement by gas at equal energy is an author assumption.

### Low-carbon power

Generation shares are taken from the carbon-neutrality scenario of Zhakiyev et al. (2023), Table 3. In the source in 2050: coal 1.5%, gas 32.7%, nuclear 26.2%, wind 15.4%, solar 13.1%, hydro 6.9%, hydrogen 4.4%. Three sources are limited (since 26 December 2026):

- **Nuclear**: the share of the source, but capacity not above the official path (2.4, 6.0 and 8.4 GW); no output before 2035.
- **Hydro**: not above the projection of the first Biennial Transparency Report (BTR1, Table 2.31, scenario with additional measures; K399–K406), large and small together: 11.6 TWh in 2030, 14.0 in 2035, 14.6 in 2040 and later (the constant level after 2040 is an author assumption).
- **Hydrogen**: zero through 2035, as in BTR1 (K407), then linear to the source share in 2040 (author assumption; BTR1 itself gives zero in 2040 too, K408).

Until 2035 coal covers the missing output, from 2035 gas does (author assumption). Coal therefore gives 53–55% of generation in 2030 instead of 36.0% in the source, and gas 33–40% in 2050. The same applies in the Combined scenario. The reverse case: if gas covers the missing output before 2035, Combined gives 290.7 and 313.4 Mt in 2030 instead of 299.6 and 324.4; if coal covers it from 2035, it gives 243.0 and 312.7 Mt in 2050 instead of 242.4 and 304.8 (low and high demand).

### Efficiency

- **Buildings.** 2% of the stock is retrofitted each year starting in 2023 (World Bank 2022, N305), each retrofit saving 50% (IEA 2022 puts the potential "above 50% on average", K352).
- **Industry and energy industries.** Energy use falls by 22% over 2022–2060 (World Bank 2022, N300; in the source this is total energy use, and applying it to industry is an author assumption); the same yearly rate is applied to 2050. In the model the measure acts only on fuels and heat; it does not reduce electricity use.
- **Road transport.** The share of electricity in energy use is taken from the IEA NZE 2023 scenario (N084–N086) shifted by ten years: 8% in 2040, 22% in 2045. The shift is an author assumption. An electric vehicle uses 0.33 of the energy of the fuel it replaces (author assumption). In 2050, 66.3% of motor fuel is replaced.

Transport electrification raises generation: 308.8 billion kWh in 2050 against 258.0 in the baseline under high demand.

### Methane

- By 2035 fugitive methane falls by 42% — the NDC 3.0 target as reported by the IEA Global Methane Tracker 2026 (N117). Kazakhstan's second Biennial Transparency Report (PDF p. 94) gives the same number and calls the target conditional (K431); the full text of NDC 3.0 was not opened.
- By 2050, 25% of fugitive methane remains in oil and gas and 50% in coal — the share abatable with existing technology according to the same IEA publication (N104, N105). These are global estimates; reaching them by 2050 is an author assumption.

## Results

Energy sector emissions, Mt CO2eq. In 2024 — 290.0 Mt in all scenarios.

| Scenario | 2030 high | 2030 low | 2040 high | 2040 low | 2050 high | 2050 low |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 351.8 | 327.1 | 439.9 | 383.0 | 536.3 | 439.2 |
| Official plans | 339.3 | 316.2 | 382.2 | 334.1 | 455.0 | 377.1 |
| Coal to gas | 341.4 | 317.4 | 404.9 | 352.3 | 472.6 | 386.8 |
| Low-carbon power | 346.3 | 320.9 | 373.4 | 327.6 | 416.7 | 346.2 |
| Efficiency | 342.8 | 318.4 | 412.6 | 358.1 | 482.8 | 392.9 |
| Methane | 344.2 | 319.6 | 422.2 | 366.0 | 511.7 | 415.8 |
| Combined | 324.4 | 299.6 | 311.4 | 270.0 | 304.8 | 242.4 |

Difference from the baseline of the same demand variant in 2050 and cumulative difference over 2025–2050, Mt CO2eq:

| Scenario | 2050 high | 2050 low | Cumulative, high | Cumulative, low |
|---|---:|---:|---:|---:|
| Official plans | −81.3 | −62.1 | −1,065.4 | −865.1 |
| Coal to gas | −63.7 | −52.4 | −767.8 | −663.7 |
| Low-carbon power | −119.6 | −93.0 | −1,323.6 | −1,088.0 |
| Efficiency | −53.5 | −46.3 | −628.5 | −567.1 |
| Methane | −24.6 | −23.4 | −380.9 | −367.2 |
| Combined | −231.5 | −196.8 | −2,734.8 | −2,394.2 |

The Combined scenario by sector group in 2050, Mt CO2eq:

| Group | 2024 | Baseline, high | Combined, high | Baseline, low | Combined, low |
|---|---:|---:|---:|---:|---:|
| Electricity generation | 74.2 | 161.2 | 64.3 | 123.2 | 41.9 |
| Heat production | 67.5 | 113.7 | 74.3 | 98.1 | 63.7 |
| Energy industries own use | 17.9 | 38.4 | 32.4 | 29.4 | 24.8 |
| Industry | 18.4 | 39.6 | 33.4 | 30.4 | 25.6 |
| Transport | 33.0 | 71.0 | 35.1 | 54.4 | 26.9 |
| Buildings and other sectors | 39.8 | 62.0 | 44.1 | 55.7 | 38.6 |
| Fugitive: coal | 10.6 | 16.7 | 4.9 | 14.3 | 4.6 |
| Fugitive: oil and gas | 28.6 | 33.6 | 16.2 | 33.6 | 16.2 |

What follows from the results:

- The order of the scenarios in 2050 is the same under both demand variants. In 2030 it is different: low-carbon power has the smallest effect among the single scenarios (−6.2 and −5.6 Mt), because nuclear plants do not work yet and coal covers the missing hydro and hydrogen output. In 2050, among the single scenarios, low-carbon power has the largest effect and methane the smallest. Official plans, coal to gas and efficiency have similar effects and change places when single assumptions change ([Section 3.9 of the article](article/07_sensitivity_en.md)).
- Under official plans emissions grow in both variants: 455.0 and 377.1 Mt in 2050 against 290.0 Mt in 2024.
- The Combined scenario lowers emissions against 2024 only under low demand (by 16.4% by 2050); under high demand they are 5.1% higher. The excess disappears if GDP grows by 2.5% instead of 3.0% per year after 2035.
- The difference between the demand variants in the baseline (97.1 Mt in 2050) is larger than the effect of official plans.
- In the Combined scenario heat production becomes the largest source: 74.3 Mt under high and 63.7 Mt under low demand in 2050; electricity gives 64.3 and 41.9 Mt. Under high demand this conclusion is not robust: electricity comes first if the heat efficiency is above 53.0% or nuclear gives less than 82% of the assumed output. Under low demand the efficiency threshold is 62.2%.

The effects of the single scenarios cannot be added up. The Combined scenario is not their sum: it takes only buildings and heat from the coal-to-gas scenario, and the measures interact (transport electrification raises generation, whose mix is set by another scenario).

## Checks outside the scenarios

These are not scenarios; the full tables are in `data/processed/energy_supporting_checks_crt2026.csv`.

- **Coal project.** If 5.3 GW of new coal plants run at a load of 0.6–0.7 and gas gives way first, Combined gives 251.5–253.2 Mt under low and 313.5–315.2 under high demand in 2050; with the modernised plants (7.8 GW) it gives 256.4–259.0 and 318.4–321.0. If wind and solar give way first, emissions reach 280.8 and 342.3 Mt. In Official plans 5.3 GW fit into the coal share without changes.
- **Elasticity and nuclear output.** In the table "elasticity × nuclear output", Official plans give 304.8–656.5 Mt in 2050 and Combined 183.8–482.2 Mt; every value is above the Strategy level of 135.8 Mt.
- **The demand rule on past data.** With actual GDP the rule gives growth of primary energy over 2015–2024 by a factor of 1.16 (low) and 1.26 (high variant) against an actual 1.36: too low by 14.3% and 7.2%. For 2017–2024 the error is −0.9% and +5.8%. Part of the 2015 difference probably comes from a break in the statistics. The check does not confirm that the rule is accurate.

## Coverage of official targets

For every source it is recorded whether the documents read contain a numerical target for it: class A — its own target to 2050, B — a target only to 2035, C — covered indirectly, D — no target found, E — not enough data. The basis and page are in `data/metadata/policy_target_coverage.csv`; the column for a second expert is empty, so there has been no independent check yet. A target may concern energy use or technology, not emissions.

| Energy, % of emissions | A | B | C (heat) | D | E |
|---|---:|---:|---:|---:|---:|
| 2024 | 42.9 | 9.8 | 23.3 | 23.1 | 1.0 |
| Baseline 2050, low demand | 44.7 | 8.0 | 22.3 | 23.9 | 1.1 |
| Baseline 2050, high demand | 45.8 | 7.0 | 21.2 | 24.8 | 1.1 |

- With the 15 IPPU processes the share of class A in 2024 is 39.8%. If heat is counted as covered, sources with a target to 2050 make up 66.2% of Energy. With a heat efficiency of 75%, class A is 51.0%.
- **All numerical targets together** (Official plans, methane, buildings, industry, exit from coal): Energy in 2050 gives 301.1 Mt under low and 338.8 under high demand (340.3 and 381.0 without the conditional targets for methane and the exit from coal); with IPPU 337.5 and 386.3 Mt against the Strategy level of 135.8 Mt. In 2030 with IPPU the values are 329.9 and 346.5 Mt against 344.7.
- Sources without a target of their own (classes C, D, E) give 207.8 and 253.0 Mt in the 2050 baseline, more than the whole Strategy level. Classes D and E without heat give 109.7 and 139.3 Mt: under low demand this is below the level.

**Compatibility of the documents.** In 2040 nuclear and hydro together give 58.8–61.5 TWh, while the 30% target corresponds to 49.3–60.7 TWh. After the 80% exit from coal in 2050, 8.6–11.3 TWh of coal generation without CO2 capture remain, while 5.3 GW of new plants at a load of 0.6 give 27.9 TWh. These documents are hard to combine without CO2 capture, early closure or low load. The calculation is in `data/processed/policy_document_compatibility_crt2026.csv`.

## Limitations

- The level of emissions is determined by the demand-growth assumption. The low-demand variant rests on one series from one article, whose model is built differently.
- 3,442 of the 6,884 parameter rows have an author assumption in their basis; the main ones are listed above.
- There are no capacities, no load curve and no limits on RES integration: generation shares are set from outside.
- There are no costs and no optimisation.
- There are no refining or coking modules; own use of the energy industries grows with GDP.
- Oil and gas fugitive emissions follow oil production in the MNE forecast to 2029 and are constant afterwards; they do not depend on domestic demand.
- Plant efficiency is constant at the 2024 level.
- Plant shares in heat production change only where an author assumption sets them.

## Reproducibility

```
python3 scripts/build_leap_energy_scenario_parameters.py
python3 scripts/analyze_leap_energy_scenarios.py
python3 scripts/analyze_leap_energy_scenario_summary.py
python3 scripts/analyze_energy_supporting_checks.py
python3 scripts/analyze_policy_coverage.py
```

The shared rules of the generation mix are in `scripts/energy_power_mix.py`.

| File | Content |
|---|---|
| `data/metadata/energy_scenario_levers_kz.csv` | 446 values from Kazakhstan documents (K001–K446) |
| `data/metadata/energy_scenario_levers_international.csv` | 321 values from international sources and earlier models (N001–N321) |
| `data/metadata/leap_energy_scenario_parameters.csv` | 6,884 parameter rows; each names its basis (100 are for reference: nuclear capacity, hydro limit, missing output) |
| `data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv` | emissions by scenario, year and branch |
| `data/processed/leap_energy_scenario_energy_2024_2050_crt2026.csv` | energy: final use, output, plant fuel input |
| `data/processed/leap_energy_scenario_summary_2024_2050_crt2026.csv` | totals by scenario and reporting year |
| `data/processed/leap_energy_scenario_by_sector_2024_2050_crt2026.csv` | the same by sector group |
| `figures/figure_8_energy_scenario_pathways_2024_2050_crt2026.png` | emissions by scenario in 2030 and 2050 under the two demand variants |
| `data/processed/policy_target_coverage_crt2026.csv` | coverage of targets and all targets together |
| `figures/figure_17_policy_target_coverage_2024_2050_crt2026.png` | sources with and without an official target |
| `figures/figure_18_all_numerical_targets_2030_2050_crt2026.png` | all targets met against the Strategy level |
| `figures/figure_9_energy_combined_by_sector_2050_crt2026.png` | Combined scenario against the baseline by sector group, 2050 |

## Checks

- The check scenario `Frozen 2024`, with no parameters, gives 289,997.8 kt in every year.
- In 2024 all 14 scenarios give 289,997.8 kt.
- The sector-group sums equal the scenario totals.

## Sources

- Zhakiyev N., Khamzina A., Zhakiyeva S., De Miglio R., Bakdolotov A., Cosmi C. (2023). Optimization Modelling of the Decarbonization Scenario of the Total Energy System of Kazakhstan until 2060. Energies 16(13), 5142. https://doi.org/10.3390/en16135142 — Table 3, p. 8; Section 3.3, p. 9.
- World Bank Group (2022). Kazakhstan Country Climate and Development Report — Section 3.1.1, p. 30; Section 3.1.3, p. 33.
- IEA (2022). Kazakhstan 2022: Energy Sector Review.
- IEA (2023). Net Zero Roadmap: A Global Pathway to Keep the 1.5 °C Goal in Reach — p. 93.
- IEA (2026). Global Methane Tracker 2026 — pp. 8, 61–62.
- Official documents of Kazakhstan: updated NDC 2023; MNE socio-economic development forecast; long-term forecast for 2026–2035; Comprehensive plan for the development of the gas sector for 2025–2029; Ministry of Energy forecast electricity balance for 2026–2032.

Full references, pages and the verification method of each value are in the lever tables.
