# Energy

Русская версия: [03_energy.md](03_energy.md).

> Source text for [article_full_en.md](../article_full_en.md); the full text is assembled by `scripts/build_article_full.py`. Edit here, not in the assembled file.

## 2.3. Energy model

The model covers the whole of IPCC sector 1: fuel combustion and fugitive emissions. It leaves out only small N2O emissions that have no fuel use in the inventory or were not included in the branch plan.

**Demand** is described by 81 fuel branches in 19 subsectors: own use of the energy industries, industry, transport, buildings and other sectors. Fuel use is taken from the inventory; electricity and heat use, which the inventory does not contain, comes from the 2024 fuel and energy balance (Bureau of National Statistics, 2025). In each year, use equals the 2024 value multiplied by an activity index and an intensity factor; substitution moves part of the use from one fuel to another.

**Transformation** comprises electricity generation, heat production and networks. Network losses are 8.56% of electricity supply and 7.97% of heat supply. In 2024, 118.7 TWh of electricity was generated, 58.6% of it from coal and 23.6% from gas; coal accounted for 68.8% of heat production. The inventory does not divide plant fuel between electricity and heat. We divided it in proportion to output, so both modules have the same efficiency, 44.75%, for coal and gas alike. Under this split, electricity accounts for 67.8 Mt and heat for 73.8 Mt of the 141.7 Mt emitted by plants in 2024; below, "power plants" means the electricity part only. For boiler houses this efficiency is too low: in the 2024 balance it is 68% (149.5 PJ of heat from 218.4 PJ of fuel), and they supply 38% of heat. Emissions of heat and the effect of measures in it are therefore probably overstated, and those of electricity understated; the case with a heat efficiency of 75% is tested in Section 3.9. Net electricity imports are held at the 2024 level. The equations of the model are given in Section S15 of the supplement.

**Fugitive emissions** are calculated as 2024 emissions multiplied by a production index and an abatement factor. For coal mining, 72.52% of output follows coal use in the model; the rest corresponds to exports, which are held at the 2024 level (author assumption). Emissions from the oil subsector, venting and flaring follow the oil production forecast to 2029 (Ministry of National Economy, 2024, p. 15), after which the index is constant; emissions of the natural gas subsector are held at the 2024 level.

The emission factors of each branch are derived from the 2024 inventory and do not change.

## 2.4. Scenarios and demand growth

The scenarios show the consequences of explicit assumptions and are not a forecast, a least-cost pathway or an assessment of NDC implementation. The Energy (7) and IPPU (3) scenarios form separate sets because they concern different emission sources (Table 2). Each Energy scenario is calculated under low and high demand. Below, where two values are given for Energy, the first refers to low demand and the second to high demand.

**Table 2. Energy and IPPU scenarios.**

| Scenario | Change relative to the Baseline | Main basis |
|---|---|---|
| **Energy** | | |
| Baseline | demand grows; fuel mix, plant efficiency and emission factors as in 2024 | 2024 inventory and energy balance |
| Official plans | electricity generation mix | 15% renewables in 2030 and 50% alternative sources in 2050 (Government of the Republic of Kazakhstan, 2023a, pp. 5–6); 27% gas from 2029 (Government of the Republic of Kazakhstan, 2025); 2.4 GW of nuclear power (Ministry of Energy, 2026b); 7% hydropower from 2035 (IEA, 2022a, p. 74) |
| Coal to gas | gas instead of coal in electricity, heat and buildings | 38% gas in generation in 2035 (IEA, 2022a, p. 74); phase-out of coal heating by 2040 (IEA, 2022a, p. 115) |
| Low-carbon power | generation mix of a carbon neutrality scenario | Zhakiyev et al. (2023, Table 3) |
| Efficiency | building retrofits, industrial efficiency, electrification of road transport | World Bank Group (2022, pp. 30, 33); IEA (2022a, p. 132; 2023, p. 93) |
| Methane | abatement of fugitive methane | IEA (2026a, pp. 8, 61–62): −42% for energy and waste together; assigning it to Energy alone is an author assumption |
| Combined | Low-carbon power, Efficiency and Methane together with gas replacing coal in heat and buildings | basis of the respective scenarios |
| **IPPU** | | |
| Baseline | remaining-emissions factors equal 1.00 | 2024 level |
| Moderate | factors 2030 / 2050: clinker, lime, glass 0.85 / 0.60; metal industry 0.90 / 0.65; chemical industry 0.90 / 0.65 | author assumptions |
| Ambitious | factors 2030 / 2050: clinker, lime, glass 0.70 / 0.30; metal industry 0.75 / 0.35; chemical industry 0.70 / 0.30 | author assumptions |

Source: model parameters; the numerical values for Energy and the basis of each are in Table S14. The factor for category 2.A.4 is 1.00 in all IPPU scenarios.

**Two demand variants.** GDP and population are the same in both variants. GDP follows the forecast for 2025–2029 (Ministry of National Economy, 2024, Table 1) and then grows by 3.90% per year to 2035, which is consistent with the official average of 4.5% for 2026–2035 (Ministry of National Economy, 2025). After 2035, 3.0% per year is assumed (author assumption). The variants differ in how energy use responds to this growth (Table 3). Under low demand, electricity use follows generation in the reference scenario of Zhakiyev et al. (2023, Table 3). Under high demand, it follows the official forecast balance: 163.6 TWh in 2032 (Ministry of Energy, 2026a, p. 3) against 120.0 TWh in 2024 (KEGOC, 2025, p. 21). Each series yields an elasticity to GDP (the percentage by which use grows when GDP grows by 1%), which is also applied to the other energy use of the producing sectors. Only residential fuels and heat grow with population. We did not use the historical elasticity because it is unstable: in the series of the Bureau of National Statistics it is 0.14 for 2010–2024 and 1.08 for 2015–2024. The first value captures the step in the statistics in 2013–2015 (Section 3.2) and is probably too low. Both cases are tested in Section 3.9. In 2025, primary energy use grew by 7.7%, against 2.3% and 3.7% in the model; one year is not a trend, but it does not support the low variant.

**Table 3. Growth assumptions (2024 = 1).**

| Quantity | 2030, low | 2030, high | 2050, low | 2050, high |
|---|---:|---:|---:|---:|
| GDP | 1.354 | 1.354 | 2.555 | 2.555 |
| Population | 1.069 | 1.069 | 1.289 | 1.289 |
| Electricity use | 1.095 | 1.256 | 1.648 | 2.150 |
| Other energy use of producing sectors; IPPU output with common growth | 1.175 | 1.281 | 1.648 | 2.150 |
| IPPU output in the main scenarios | 1.000 | 1.000 | 1.000 | 1.000 |
| Elasticity of energy use to GDP | 0.533 | 0.816 | 0.533 | 0.816 |

Source: model parameters; population is the medium variant (United Nations, 2024). The elasticity of the low variant is calculated over 2024–2050 and that of the high variant over 2024–2032.

**Official plans** represents the measurable targets for the electricity generation mix, not the whole policy of the country. We found no quantitative targets for heat-production fuels in the documents collected. Heat, industry, transport and buildings remain as in the Baseline: this is a property of the scenario design, not a result. The NDC target of cutting the energy intensity of GDP by 50% from the 2008 level by 2050 (Government of the Republic of Kazakhstan, 2023a, p. 5) is not part of the scenario but is tested separately (Section 3.2). Table S26 lists all the targets found and the reasons for including or excluding them. The national project for coal-fired generation, with about 7.8 GW (Government of the Republic of Kazakhstan, 2026, p. 1), is not modelled.

Three choices are ours: the nuclear plant reaches full output in 2035 with a capacity factor of 0.9, and its share is constant afterwards; "alternative sources" are read as wind, solar, hydropower and nuclear together; and the "share of gas generation" is read as a share of electricity output. Coal receives the remainder. With a constant share, nuclear output grows with demand and reaches 25.4 and 27.5 TWh in 2050, which corresponds to 3.2 and 3.5 GW instead of the official 2.4 GW (Table S28). This does not affect the 2050 emissions of Official plans, because the share of alternative sources is set as one sum.

**The other scenarios** also rest on author assumptions (Section S11 of the supplement). The main ones are as follows.

- **Coal to gas:** the growth of the gas share to 2035 is continued at the same pace to 2050 and applied to heat; gas replaces coal in buildings.
- **Low-carbon power:** the shares, not the volumes, of generation are taken from the source; in 2050 gas supplies 32.7%, nuclear 26.2%, wind and solar together 28.5%, and coal 1.5%. Nuclear power starts in 2035, and coal covers its share until then.
- **Efficiency:** 2% of buildings are retrofitted each year, saving 50% of fuel and heat; electrification of road transport follows the global IEA scenario with a delay of ten years and by 2050 replaces 66.3% of motor fuel.
- **Methane:** fugitive methane falls by 42% by 2035; by 2050, 25% of methane remains in oil and gas and 50% in coal mining.

## 3.2. Baseline and official plans

Without new measures, Energy emissions rise from 290.0 Mt CO2eq in 2024 to 327.2–351.2 Mt in 2030 and 437.8–533.1 Mt in 2050 (Figure 2, Table 4). The increase by 2050 is 51.0–83.8%. Power plants and heat production account for more than half of the increase: 78.3 of 147.8 Mt under low demand and 130.1 of 243.1 Mt under high demand. Transport adds another 21.4–38.0 Mt.

![Figure 2](../../figures/figure_8_energy_scenario_pathways_2024_2050_crt2026.png)

*Figure 2. Energy emissions in seven scenarios under two demand variants, 2030 and 2050, Mt CO2eq (AR5 GWP100). Dashed line: Energy in 2024; dotted line: reference level of the Strategy for all sectors together. Source: authors' calculations.*

Official plans slow the growth but do not stop it: emissions reach 317.3–339.8 Mt in 2030 and 381.0–458.7 Mt in 2050, 31.4–58.2% above 2024. Relative to the Baseline, 2050 emissions are 56.8–74.3 Mt lower. This is less than the difference between the two demand variants of the Baseline itself (95.2 Mt): the rate of demand growth affects the result more than the plans do.

There are two reasons. First, growth in generation absorbs the improvement in its mix. The coal share of electricity falls from 58.6% to 21.9%, but generation rises from 118.7 to 197.2–258.0 TWh. As a result, power plant emissions change from 67.8 Mt only to 58.3–76.3 Mt. Second, the scenario by design leaves the other sources as in the Baseline. Their emissions reach 322.7–382.4 Mt in 2050 and alone exceed the 2024 level of the whole sector.

**The target for the energy intensity of GDP** does not change this conclusion: it is relative and does not limit absolute emissions. The NDC does not define the indicator, so we took three series of the Bureau of National Statistics. On the published series, the −50% target for 2050 is met already in the Baseline: energy intensity is 64–65% below 2008 under low demand and 55–57% below under high demand (Table S27). But this result depends on the step of 2013–2015, when primary energy use fell from 81.6 to 54.8 Mtoe while GDP grew by 5%. A break in the series is likely, although not proven. If the whole step is removed (the upper bound of the correction), primary energy intensity falls by only 43.8% and 30.4% in the Baseline and by 45.2% and 32.7% in Official plans, and this indicator misses the target.

## 3.3. Contribution of the groups of measures

Low-carbon power reduces emissions most and Methane least. Official plans, Coal to gas and Efficiency have similar effects, and their order depends on the assumptions (Section 3.9). No single group returns emissions to the 2024 level (Table 4; annual and cumulative differences are in Table S15).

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

Source: authors' calculations. The effects of individual scenarios are not additive.

**Low-carbon power** lowers 2050 emissions by 85.1–111.3 Mt. Power plant emissions fall from 112.7–147.4 Mt in the Baseline to 31.4–41.1 Mt with the same generation. Even so, emissions of the whole sector remain 21.6–45.4% above the 2024 level, because heat production, transport and direct fuel combustion continue to grow.

This result shows the possible effect of the mix, not a feasible construction schedule. In 2030 emissions are only 13.2–15.2 Mt below the Baseline, because without nuclear power coal still supplies 46.2% of generation.

**The other measures:**

- **Coal to gas** lowers emissions by 51.9–62.7 Mt but needs 70.0 and 84.4 billion m³ of natural gas in 2050, against 24.8 in 2024. Marketable gas output was 27.4 billion m³ in 2025 (Table S30). The boundaries of these figures differ, but a difference of this size means large imports or new production. The model does not include additional fugitive emissions from greater gas use, so the effect may be overstated. On the other hand, coal and gas have the same assumed efficiency, although new gas plants are usually more efficient.
- **Efficiency** lowers emissions by 50.6–58.7 Mt. Transport emissions fall by 27.5–35.9 Mt, but the additional electricity, generated with the 2024 mix, adds 22.2–29.0 Mt. Electrification delivers a climate benefit mainly together with the decarbonisation of generation.
- **Methane** lowers emissions by 23.4–24.6 Mt. The effect hardly depends on demand, since most of it occurs in oil and gas, where the production index does not depend on domestic demand.

## 3.4. Combined scenario

The combined scenario halts the growth but does not deliver a deep reduction. In Combined, 2050 emissions are 244.2–296.8 Mt, 193.7–236.2 Mt below the Baseline, provided that nuclear power reaches 7.8 and 10.2 GW instead of the official 2.4 GW (Section 4.2). Under low demand this is 15.8% below 2024; under high demand it is 2.4% above, with a peak of 323.4 Mt in 2034, before nuclear power starts; this excess disappears if GDP grows by 2.7% instead of 3.0% per year after 2035. This is not the limit of what is possible: Combined has no CO2 capture and no electrification of industry, and coal still provides 34.8% of heat in 2050. The largest contributions come from power plants (75.0–98.2 Mt), heat production (37.7–43.1 Mt) and transport (27.5–35.9 Mt; Figure 3).

![Figure 3](../../figures/figure_9_energy_combined_by_sector_2050_crt2026.png)

*Figure 3. From the Baseline to Combined by sector group, 2050, Mt CO2eq (AR5 GWP100). Source: authors' calculations.*

The largest part of the remainder is heat and electricity together: 107.3–130.5 Mt, about 44% of sector emissions (Table S16). Under the adopted split of plant fuel, more of it falls to heat: 69.7–81.3 Mt against 37.6–49.2 Mt from power plants. This order depends on the split (Section 3.9).

Decarbonising electricity alone is not enough: in Low-carbon power, power plants and heat production together emit 138.8–165.5 Mt in 2050, against 141.7 Mt in 2024.
