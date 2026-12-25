# Energy: model, scenarios and results

Русская версия: [03_energy.md](03_energy.md).

> **Status (23 December 2026).** Draft of Sections 2.3, 2.4 and 3.2–3.4 of the joint article, following the [plan](../article_structure_en.md). Table and figure numbers follow the plan; Tables 2 and 3 here contain the Energy part only. The scenario set has not yet been agreed with the co-authors.

## 2.3. Energy model

The model covers the whole of IPCC sector 1: fuel combustion (1.A) and fugitive emissions (1.B). The base year is 2024, from the CRT 2026 inventory (Republic of Kazakhstan, 2026a). The model reproduces 289,997.7 of 290,056.5 kt CO2eq; the remainder is small N2O emissions that have no fuel use in the inventory or were left out of the branch plan. All results are in CO2eq with AR5 100-year GWPs (CO2 = 1, CH4 = 28, N2O = 265).

**Demand** is described by 81 fuel branches in 19 subsectors: own use of the energy industries, industry, transport, buildings and other sectors. Fuel use is taken from the inventory; electricity and heat use, which the inventory does not contain, comes from the 2024 fuel and energy balance (Bureau of National Statistics, 2025). In each year, use equals the 2024 value multiplied by an activity index and an intensity factor; substitution moves part of the use from one fuel to another.

**Transformation** comprises electricity generation, heat production and networks. Network losses are 8.56% of electricity supply and 7.97% of heat supply. In 2024, 118.7 TWh of electricity was generated, 58.6% of it from coal and 23.6% from gas; coal accounted for 68.8% of heat production. The inventory does not divide plant fuel between electricity and heat. We divided it in proportion to output, so both modules have the same efficiency, 44.75%. This author assumption does not change the total emissions of the plants, but it determines how much of them is attributed to heat.

**Fugitive emissions** are calculated as 2024 emissions multiplied by a production index and an abatement factor. For coal mining, 72.52% of output follows coal use in the model; the rest corresponds to exports, which are held at the 2024 level (author assumption). Emissions from the oil subsector, venting and flaring follow the oil production forecast to 2029 (Ministry of National Economy, 2024, p. 15), after which the index is constant; emissions of the natural gas subsector are held at the 2024 level.

The emission factors of each branch are derived from the 2024 inventory and do not change. Parameters are interpolated linearly between the given years, as the LEAP function `Interp()` does, and remain constant after the last given year. The boundary with IPPU is that of the inventory: reductant coke, metallurgical gases for sinter, and natural gas for ammonia and pellets are not included in Energy (Republic of Kazakhstan, 2026b, pp. 81, 210, 230, 233).

The calculation was performed in Python with the formulas of the model and repeated in LEAP 2027.1.0.2; the totals of the 14 runs differ by no more than 0.023% ([Section 2.8](02_methods_common_en.md)). The Python results are given below. A check run without scenario parameters returns 289,997.7 kt in every year.

## 2.4. Energy scenarios

The scenarios are exploratory: they show the consequences of explicit assumptions and are not a forecast, a least-cost pathway or an assessment of NDC implementation. The Energy (7) and IPPU (3) scenarios form separate sets because they concern different emission sources: in the model, energy measures are not applied to the IPPU branches. Each of the seven scenarios (Table 2) is calculated under high and low demand.

**Table 2. Energy scenarios.**

| Scenario | Change relative to the Baseline | Main basis |
|---|---|---|
| Baseline | demand grows; technologies and fuel mix as in 2024 | 2024 inventory and energy balance |
| Official plans | electricity generation mix | 15% renewables in 2030 and 50% alternative sources in 2050 (Government of the Republic of Kazakhstan, 2023, pp. 5–6); 27% gas from 2029 (Government of the Republic of Kazakhstan, 2025); 2.4 GW of nuclear power (Ministry of Energy, 2026b); 7% hydropower from 2035 (IEA, 2022, p. 74) |
| Coal to gas | gas instead of coal in electricity, heat and buildings | 38% gas in generation in 2035 (IEA, 2022, p. 74); phase-out of coal heating by 2040 (IEA, 2022, p. 115) |
| Low-carbon power | generation mix of a carbon neutrality scenario | Zhakiyev et al. (2023, Table 3) |
| Efficiency | building retrofits, industrial efficiency, electrification of road transport | World Bank Group (2022, pp. 30, 33); IEA (2022, p. 132; 2023, p. 93) |
| Methane | abatement of fugitive methane | IEA (2026, pp. 8, 61–62) |
| Combined | Low-carbon power, Efficiency and Methane together with gas replacing coal in heat and buildings | basis of the respective scenarios |

Source: `data/metadata/leap_energy_scenario_parameters.csv`, which states the basis of every value.

**Two demand variants.** GDP and population are the same in both variants. GDP follows the forecast for 2025–2029 (Ministry of National Economy, 2024, Table 1) and then grows by 3.90% per year to 2035, which is consistent with the official average of 4.5% for 2026–2035 (Ministry of National Economy, 2025). After 2035, 3.0% per year is assumed (author assumption). The variants differ in how energy use responds to this growth (Table 3). Under high demand, electricity use follows the official forecast balance: 163.6 TWh in 2032 (Ministry of Energy, 2026a, p. 3) against 120.0 TWh in 2024 (KEGOC, 2025, p. 21). Under low demand, it follows generation in the reference scenario of Zhakiyev et al. (2023, Table 3). Each series yields an elasticity to GDP, which is also applied to the other energy use of the producing sectors. Residential fuels and heat grow with population.

**Table 3. Growth assumptions in the Energy model (2024 = 1).**

| Quantity | 2030, high | 2030, low | 2050, high | 2050, low |
|---|---:|---:|---:|---:|
| GDP | 1.354 | 1.354 | 2.555 | 2.555 |
| Electricity use | 1.256 | 1.095 | 2.150 | 1.648 |
| Other energy use of producing sectors | 1.281 | 1.175 | 2.150 | 1.648 |
| Population | 1.069 | 1.069 | 1.289 | 1.289 |
| Elasticity to GDP | 0.816 | 0.533 | 0.816 | 0.533 |

Source: model parameters; population is the medium variant (United Nations, 2024). The elasticity of the low variant is calculated over 2024–2050 and that of the high variant over 2024–2032.

**Official plans** covers only the electricity generation mix. We found no quantitative targets for heat-production fuels in the documents collected, so heat, industry, transport and buildings remain as in the Baseline. Three choices are ours: the nuclear plant reaches full output in 2035 with a capacity factor of 0.9; "alternative sources" are read as wind, solar, hydropower and nuclear together; and the "share of gas generation" is read as a share of electricity output. Coal receives the remainder. The national project for coal-fired generation, with about 7.8 GW (Government of the Republic of Kazakhstan, 2026, p. 1), is not modelled separately.

**The other scenarios** also rest on author assumptions.

- In Coal to gas, the growth of the gas share to 2035 is continued at the same pace to 2050 and applied to heat. The source refers to electrification of decentralised heating by 2040; replacing its coal with gas is our assumption.
- Low-carbon power transfers the shares, not the volumes, of generation. In 2050 these are 32.7% gas, 26.2% nuclear, 15.4% wind, 13.1% solar, 6.9% hydropower, 4.4% hydrogen and 1.5% coal. In the source, nuclear power already operates in 2030; we start its output in 2035, as in Official plans, and coal covers its share until then. Both choices are author assumptions and also apply in Combined.
- In Efficiency, 2% of buildings are retrofitted each year, saving 50% of fuel and heat. Fuel and heat use in industry falls at the rate that gives 22% over 2022–2060; the measure is not applied to electricity. Electrification of road transport follows the global IEA scenario with a delay of ten years, and by 2050 replaces 66.3% of motor fuel.
- In Methane, fugitive methane from coal mining and from oil and gas falls by 42% by 2035. The target is cited from IEA (2026, pp. 61–62), where it refers to energy and waste; Kazakhstan's presentation to the UNFCCC limits the same target to the oil and gas sector (Republic of Kazakhstan, 2025, slide 7). The text of the NDC itself has not been checked, so applying the target to coal is an author assumption. By 2050, 25% of methane remains in oil and gas and 50% in coal mining. This is a global technical potential (IEA, 2026, p. 8), and reaching it by 2050 is also an assumption. The 2050 values do not depend on the 2035 target.

## 3.2. Baseline and official plans

Without new measures, Energy emissions rise from 290.0 Mt CO2eq in 2024 to 327.2–351.2 Mt in 2030 and 437.8–533.1 Mt in 2050 (here and below, the first value refers to low demand and the second to high demand; Figure 2, Table 4). The increase by 2050 is 51.0–83.8%. Technologies are frozen in the Baseline, so growth is determined entirely by demand. Power plants and heat production account for more than half of the increase: 78.3 of 147.8 Mt under low demand and 130.1 of 243.1 Mt under high demand. Transport adds another 21.4–38.0 Mt.

![Figure 2](../../figures/figure_8_energy_scenario_pathways_2024_2050_crt2026.png)

*Figure 2. Energy emissions in seven scenarios under two demand variants, 2030 and 2050, Mt CO2eq (AR5 GWP100). Source: authors' calculations.*

Official plans slow the growth but do not stop it: emissions reach 317.3–339.8 Mt in 2030 and 381.0–458.7 Mt in 2050, 31.4–58.2% above 2024. Relative to the Baseline, 2050 emissions are 56.8–74.3 Mt lower. This is less than the difference between the two demand variants of the Baseline itself (95.2 Mt): the rate of demand growth affects the result more than the plans do.

There are two reasons. First, growth in generation absorbs the improvement in its mix. The coal share of electricity falls from 58.6% to 21.9%, but generation rises from 118.7 to 197.2–258.0 TWh. As a result, power plant emissions change from 67.8 Mt only to 58.3–76.3 Mt. Second, the plans as read here do not affect the other sources. Their emissions reach 322.7–382.4 Mt in 2050 and alone exceed the 2024 level of the whole sector. Under the adopted allocation of plant fuel, therefore, even fully carbon-free electricity would not return the sector to that level if everything else develops as in the Baseline. This conclusion concerns the plans that could be expressed as model parameters, not the whole of the country's climate policy.

## 3.3. Contribution of the groups of measures

The ranking of measures by their effect in 2050 is the same in both demand variants (Table 4). However, Official plans, Coal to gas and Efficiency have similar effects and change places under moderate changes in the assumptions ([Section 3.9](07_sensitivity_en.md)). No single group of measures returns emissions to the 2024 level.

**Table 4. Energy emissions by scenario, Mt CO2eq (AR5 GWP100); 290.0 in 2024.**

| Scenario | 2030, low | 2030, high | 2040, low | 2040, high | 2050, low | 2050, high | Difference from Baseline in 2050, low | Difference from Baseline in 2050, high |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 327.2 | 351.2 | 382.4 | 438.0 | 437.8 | 533.1 | — | — |
| Official plans | 317.3 | 339.8 | 344.8 | 393.5 | 381.0 | 458.7 | −56.8 | −74.3 |
| Coal to gas | 317.5 | 340.8 | 351.9 | 403.4 | 386.0 | 470.4 | −51.9 | −62.7 |
| Low-carbon power | 314.0 | 336.0 | 330.8 | 374.6 | 352.8 | 421.7 | −85.1 | −111.3 |
| Efficiency | 317.9 | 341.5 | 355.6 | 408.7 | 387.2 | 474.4 | −50.6 | −58.7 |
| Methane | 319.8 | 343.6 | 365.3 | 420.3 | 414.4 | 508.5 | −23.4 | −24.6 |
| Combined | 291.5 | 312.8 | 270.4 | 309.5 | 244.2 | 296.8 | −193.7 | −236.2 |

Source: `data/processed/leap_energy_scenario_summary_2024_2050_crt2026.csv`; authors' calculations. The effects of individual scenarios are not additive.

**Low-carbon power** has the largest individual effect: −85.1 to −111.3 Mt in 2050. The coal share of generation falls to 1.5%, and power plant emissions fall from 112.7–147.4 Mt in the Baseline to 31.4–41.1 Mt, although generation is the same. Lower coal demand also reduces fugitive emissions from coal mining by 3.8–5.0 Mt. The remaining power plant emissions come mainly from gas, which supplies almost a third of generation. Even so, emissions of the whole sector remain 21.6–45.4% above the 2024 level, because heat production, transport and direct fuel combustion continue to grow.

This result shows the possible effect of the mix, not a feasible construction schedule. Before 2035 the effect is small: in 2030 emissions are 13.2–15.2 Mt below the Baseline, because without nuclear power coal still supplies 46.2% of generation. In 2035 nuclear power takes 11.4% of generation at once, and emissions drop in a step. This follows from the assumption that the whole capacity starts in one year; values from 2035 onwards do not depend on how nuclear power is replaced before it starts. The energy needed to produce hydrogen for power plants is not included in the model either.

**The other measures** have a weaker effect or are limited by their interaction with the power sector.

- **Coal to gas** lowers emissions by 51.9–62.7 Mt. Gas itself remains a source of CO2, and the model does not include additional fugitive emissions from greater gas use, so the effect may be overstated.
- **Efficiency** lowers emissions by 50.6–58.7 Mt. Transport emissions fall by 27.5–35.9 Mt, but the additional electricity, generated with the 2024 mix, adds 22.2–29.0 Mt. Electrification delivers a climate benefit mainly together with the decarbonisation of generation.
- **Methane** lowers emissions by 23.4–24.6 Mt. The effect hardly depends on demand, since most of it occurs in oil and gas, where the production index does not depend on domestic demand.

## 3.4. Combined scenario

In Combined, 2050 emissions are 244.2–296.8 Mt, 193.7–236.2 Mt below the Baseline. Under low demand this is 15.8% below 2024; under high demand it is 2.4% above: emissions peak at 323.4 Mt in 2034, before nuclear power starts, hardly change between 2035 and 2040, and only then decline slowly. The excess under high demand is not robust: it disappears if GDP grows by 2.7% instead of 3.0% per year after 2035 ([Section 3.9](07_sensitivity_en.md)). Together, the measures considered halt the growth but do not deliver a deep reduction. The largest contributions come from power plants (−75.0 to −98.2 Mt), heat production (−37.7 to −43.1 Mt) and transport (−27.5 to −35.9 Mt; Figure 3).

![Figure 3](../../figures/figure_9_energy_combined_by_sector_2050_crt2026.png)

*Figure 3. From the Baseline to Combined by sector group, 2050, Mt CO2eq (AR5 GWP100). Source: authors' calculations.*

The composition of the remaining emissions changes. Under the adopted allocation of plant fuel, **heat production** becomes the largest source: 69.7–81.3 Mt, or 27.4–28.5% of sector emissions, against 37.6–49.2 Mt from power plants. Retrofits lower heat production relative to the Baseline, but in 2050 coal still provides 34.8% of its output and gas 61.7%. Buildings and other sectors follow (38.6–44.1 Mt), then transport (26.9–35.1 Mt), industry (25.6–33.4 Mt) and own use of the energy industries (24.8–32.4 Mt). Fugitive emissions fall to 20.8–21.2 Mt.

The leading role of heat reflects both a gap in the plans and the design of the model. We found no quantitative targets for heat-production fuels, and the pace of the shift to gas in this sector is an author assumption. The allocation of plant fuel between electricity and heat is conventional. Moreover, the model does not describe the link between the two products at combined heat and power plants: lower thermal generation does not change the fuel or efficiency of heat production. If more fuel were allocated to electricity, the effect of low-carbon generation would grow and the remainder in heat production would shrink. With a heat efficiency of 75%, electricity becomes the largest remainder instead ([Section 3.9](07_sensitivity_en.md)). It is therefore more reliable to consider heat and electricity together. Under the adopted allocation, decarbonising electricity alone is not enough: in Low-carbon power, power plants and heat production together emit 138.8–165.5 Mt in 2050, against 141.7 Mt in 2024.

Other simplifications also limit the results. The model has no capacities, load curve, requirements for integrating renewables or costs, and plant efficiency is constant. Low demand rests on one series from one study. An author assumption is part of the basis of 2,836 of the 5,914 parameter rows, mainly because the rate of GDP growth after 2035 applies to them.

## References for this section

Entry keys in [references.bib](../references.bib): `zhakiyev2023optimization`, `kazakhstan2023ndc`, `kazakhstan2025fmcp`, `kazakhstan2025gasplan`, `kazakhstan2026coal`, `kazakhstan2026crt`, `kazakhstan2026nid`, `moe2026balance`, `moe2026report`, `mne2024forecast`, `mne2025longterm`, `kegoc2025annual`, `bns2025balance`, `un2024wpp`, `worldbank2022ccdr`, `iea2022kazakhstan`, `iea2023nze`, `iea2026methane`.
