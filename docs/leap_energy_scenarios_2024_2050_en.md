# Energy sector scenarios, 2024–2050

Русская версия: [leap_energy_scenarios_2024_2050.md](leap_energy_scenarios_2024_2050.md).

## Purpose and status

This document records the assumptions and results of seven emission scenarios for Kazakhstan's Energy sector (IPCC sector 1: fuel combustion and fugitive emissions) for 2024–2050. Each scenario is calculated under two demand variants.

These are **exploratory scenarios**: not a forecast, not a least-cost pathway and not an assessment of Kazakhstan's NDC compliance. They show what follows from explicitly stated assumptions.

The calculation is done in Python by a script that repeats the formulas of the LEAP model. **On 25.12.2026 all 14 scenarios were entered into LEAP 2027.1.0.2 (area `Kazakhstan Energy`) and calculated by the program**: demand, power and heat plants (1.A.1.a) and fugitive emissions (1.B) in full; entry by `scripts/build_leap_energy_scenarios.py`, reconciliation by `scripts/reconcile_leap_energy_scenarios.py`. The LEAP and Python totals for 2024, 2030, 2040 and 2050 differ by at most 0.023% (of 2,968 comparisons, 16 process-level rows of 2030 in Low-carbon power and Combined reach 0.101%: in the source table of generation shares their sum is 100.08%, so Python produces that much more than demand, while LEAP generates exactly the demand). The two coal-mining fugitive series depend on the model's own coal use and were entered into LEAP as ready-made series from the Python calculation; LEAP computes all other series itself. Because LEAP forbids some characters in names, the scenarios are named there with braces, "Low-carbon power" as "Low carbon generation" and "Efficiency" as "Efficient use". Results are in CO2eq with 100-year AR5 GWPs: CO2 = 1, CH4 = 28, N2O = 265; CO2eq is computed by the script from gas masses (LEAP's own GWP table uses 273 for N2O).

This is a first pass. The scenario set, the low-demand variant and the author assumptions have not yet been agreed with the co-authors.

## Boundary and base year

The base year is 2024, from the CRT 2026 inventory. The structure and base-year values are described in [Structure of the energy part of the LEAP model](leap_energy_model_structure_en.md). The model reproduces 289,997.7 kt CO2eq against 290,056.5 kt in the inventory.

IPPU emissions are not part of these scenarios; they are described in the [IPPU scenario protocol](leap_scenarios_2023_2050_en.md).

## How the calculation works

- **Demand.** The use of each fuel in each subsector equals the 2024 use multiplied by an activity index and an intensity factor. A fuel shift moves part of one fuel's use to another fuel.
- **Electricity and heat.** Supply equals demand plus network losses; output is split between plant types by share; fuel input equals output divided by efficiency.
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
| Nuclear plant | 2.4 GW from 2035 at a capacity factor of 0.9; 10.6% of generation under high demand and 12.9% under low demand | Ministry of Energy report (K197); Zhakiyev et al. 2023 (N285) |
| Hydro share | 7% from 2035 | Energy Balance to 2035 as reported by IEA (2022) (K297) |
| Alternative sources | 50% in 2050 | updated NDC 2023 (K048) |

Author assumptions: the start year of the nuclear plant (2035); reading "alternative sources" as the sum of wind, solar, hydro and nuclear; splitting RES between wind and solar in 2024 proportions. The nuclear and hydro shares are held constant after 2035, so their output grows as demand grows. No fuel targets for heat production were found in official documents; heat stays as in the baseline.

### Coal to gas

- Gas share of electricity generation: 38% in 2035 (Energy Balance to 2035 as reported by IEA 2022, K295), then at the same pace to 57.6% in 2050 (author assumption).
- The same pace in percentage points is applied to heat production: 42.1% in 2035 and 61.7% in 2050 (author assumption).
- Coal in the residential and commercial sectors is fully replaced by gas by 2040. The date comes from the draft Carbon Neutrality Doctrine as reported by IEA 2022 (K314); replacement by gas at equal energy is an author assumption.

### Low-carbon power

Generation shares are taken from the carbon-neutrality scenario of Zhakiyev et al. (2023), Table 3. In 2050: coal 1.5%, gas 32.7%, nuclear 26.2%, wind 15.4%, solar 13.1%, hydro 6.9%, hydrogen 4.4%.

In the source, nuclear power supplies 10.2% of generation as early as 2030. Here its output starts in 2035, as in the official plans scenario, at a share of 11.4% (interpolated between 2030 and 2040 of the source). Until then coal covers its share: 46.2% of generation in 2030 instead of 36.0% in the source. The start year and the replacement by coal are author assumptions. The same applies in the Combined scenario. The rule was introduced on 23 December 2026; values from 2035 onwards do not depend on it. Because the whole capacity starts in one year, emissions drop in a step in 2035.

### Efficiency

- **Buildings.** 2% of the stock is retrofitted each year starting in 2023 (World Bank 2022, N305), each retrofit saving 50% (IEA 2022 puts the potential "above 50% on average", K352).
- **Industry and energy industries.** Energy use falls by 22% over 2022–2060 (World Bank 2022, N300; in the source this is total energy use, and applying it to industry is an author assumption); the same yearly rate is applied to 2050. In the model the measure acts only on fuels and heat; it does not reduce electricity use.
- **Road transport.** The share of electricity in energy use is taken from the IEA NZE 2023 scenario (N084–N086) shifted by ten years: 8% in 2040, 22% in 2045. The shift is an author assumption. An electric vehicle uses 0.33 of the energy of the fuel it replaces (author assumption). In 2050, 66.3% of motor fuel is replaced.

Transport electrification raises generation: 308.8 billion kWh in 2050 against 258.0 in the baseline under high demand.

### Methane

- By 2035 fugitive methane falls by 42% — the NDC target as reported by the IEA Global Methane Tracker 2026 (N117). It needs to be checked against the NDC text.
- By 2050, 25% of fugitive methane remains in oil and gas and 50% in coal — the share abatable with existing technology according to the same IEA publication (N104, N105). These are global estimates; reaching them by 2050 is an author assumption.

## Results

Energy sector emissions, Mt CO2eq. In 2024 — 290.0 Mt in all scenarios.

| Scenario | 2030 high | 2030 low | 2040 high | 2040 low | 2050 high | 2050 low |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 351.2 | 327.2 | 438.0 | 382.4 | 533.1 | 437.8 |
| Official plans | 339.8 | 317.3 | 393.5 | 344.8 | 458.7 | 381.0 |
| Coal to gas | 340.8 | 317.5 | 403.4 | 351.9 | 470.4 | 386.0 |
| Low-carbon power | 336.0 | 314.0 | 374.6 | 330.8 | 421.7 | 352.8 |
| Efficiency | 341.5 | 317.9 | 408.7 | 355.6 | 474.4 | 387.2 |
| Methane | 343.6 | 319.8 | 420.3 | 365.3 | 508.5 | 414.4 |
| Combined | 312.8 | 291.5 | 309.5 | 270.4 | 296.8 | 244.2 |

Difference from the baseline of the same demand variant in 2050 and cumulative difference over 2025–2050, Mt CO2eq:

| Scenario | 2050 high | 2050 low | Cumulative, high | Cumulative, low |
|---|---:|---:|---:|---:|
| Official plans | −74.3 | −56.8 | −930.1 | −761.6 |
| Coal to gas | −62.7 | −51.9 | −757.9 | −658.0 |
| Low-carbon power | −111.3 | −85.1 | −1,341.8 | −1,074.1 |
| Efficiency | −58.7 | −50.6 | −681.3 | −612.8 |
| Methane | −24.6 | −23.4 | −380.3 | −367.0 |
| Combined | −236.2 | −193.7 | −2,847.2 | −2,449.0 |

The Combined scenario by sector group in 2050, Mt CO2eq:

| Group | 2024 | Baseline, high | Combined, high | Baseline, low | Combined, low |
|---|---:|---:|---:|---:|---:|
| Electricity generation | 67.8 | 147.4 | 49.2 | 112.7 | 37.6 |
| Heat production | 73.8 | 124.4 | 81.3 | 107.4 | 69.7 |
| Energy industries own use | 17.9 | 38.4 | 32.4 | 29.4 | 24.8 |
| Industry | 18.4 | 39.6 | 33.4 | 30.4 | 25.6 |
| Transport | 33.0 | 71.0 | 35.1 | 54.4 | 26.9 |
| Buildings and other sectors | 39.8 | 62.0 | 44.1 | 55.7 | 38.6 |
| Fugitive: coal | 10.6 | 16.6 | 5.0 | 14.3 | 4.6 |
| Fugitive: oil and gas | 28.6 | 33.6 | 16.2 | 33.6 | 16.2 |

What follows from the results:

- The order of the scenarios is the same under both demand variants. Among the single scenarios, low-carbon power has the largest effect and methane the smallest. Official plans, coal to gas and efficiency have similar effects and change places under moderate changes in the assumptions ([Section 3.9 of the article](article/07_sensitivity_en.md)).
- Under official plans emissions grow in both variants: 458.7 and 381.0 Mt in 2050 against 290.0 Mt in 2024.
- The Combined scenario lowers emissions against 2024 only under low demand (by 15.8% by 2050); under high demand they are 2.4% higher, but this excess disappears if GDP grows by 2.7% instead of 3.0% per year after 2035.
- The difference between the demand variants in the baseline (95.2 Mt in 2050) is larger than the effect of official plans.
- In the Combined scenario heat production becomes the largest source: 81.3 and 69.7 Mt in 2050. This depends on the adopted allocation of plant fuel: with a heat efficiency of 75%, electricity becomes the largest.

The effects of the single scenarios cannot be added up. The Combined scenario is not their sum: it takes only buildings and heat from the coal-to-gas scenario, and the measures interact (transport electrification raises generation, whose mix is set by another scenario).

## Limitations

- The level of emissions is determined by the demand-growth assumption. The low-demand variant rests on one series from one article, whose model is built differently.
- 2,836 of the 5,914 parameter rows have an author assumption in their basis; the main ones are listed above.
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
```

| File | Content |
|---|---|
| `data/metadata/energy_scenario_levers_kz.csv` | 362 values from Kazakhstan documents (K001–K362) |
| `data/metadata/energy_scenario_levers_international.csv` | 321 values from international sources and earlier models (N001–N321) |
| `data/metadata/leap_energy_scenario_parameters.csv` | 5,914 parameter rows; each names its basis |
| `data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv` | emissions by scenario, year and branch |
| `data/processed/leap_energy_scenario_energy_2024_2050_crt2026.csv` | energy: final use, output, plant fuel input |
| `data/processed/leap_energy_scenario_summary_2024_2050_crt2026.csv` | totals by scenario and reporting year |
| `data/processed/leap_energy_scenario_by_sector_2024_2050_crt2026.csv` | the same by sector group |
| `figures/figure_8_energy_scenario_pathways_2024_2050_crt2026.png` | emissions by scenario in 2030 and 2050 under the two demand variants |
| `figures/figure_9_energy_combined_by_sector_2050_crt2026.png` | Combined scenario against the baseline by sector group, 2050 |

## Checks

- The check scenario `Frozen 2024`, with no parameters, gives 289,997.7 kt in every year.
- In 2024 all 14 scenarios give 289,997.7 kt.
- The sector-group sums equal the scenario totals.

## Sources

- Zhakiyev N., Khamzina A., Zhakiyeva S., De Miglio R., Bakdolotov A., Cosmi C. (2023). Optimization Modelling of the Decarbonization Scenario of the Total Energy System of Kazakhstan until 2060. Energies 16(13), 5142. https://doi.org/10.3390/en16135142 — Table 3, p. 8; Section 3.3, p. 9.
- World Bank Group (2022). Kazakhstan Country Climate and Development Report — Section 3.1.1, p. 30; Section 3.1.3, p. 33.
- IEA (2022). Kazakhstan 2022: Energy Sector Review.
- IEA (2023). Net Zero Roadmap: A Global Pathway to Keep the 1.5 °C Goal in Reach — p. 93.
- IEA (2026). Global Methane Tracker 2026 — pp. 8, 61–62.
- Official documents of Kazakhstan: updated NDC 2023; MNE socio-economic development forecast; long-term forecast for 2026–2035; Comprehensive plan for the development of the gas sector for 2025–2029; Ministry of Energy forecast electricity balance for 2026–2032.

Full references, pages and the verification method of each value are in the lever tables.
