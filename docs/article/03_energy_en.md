# Energy

Русская версия: [03_energy.md](03_energy.md).

> Source text for [article_full_en.md](../article_full_en.md); the full text is assembled by `scripts/build_article_full.py`. Edit here, not in the assembled file.

## 2.3. Energy model

The model covers the whole of IPCC sector 1: fuel combustion and fugitive emissions. It leaves out only small N2O emissions that have no fuel use in the inventory or were not included in the branch plan.

**Demand** is described by 81 fuel branches in 19 subsectors: own use of the energy industries, industry, transport, buildings and other sectors. Fuel use is taken from the inventory; electricity and heat use, which the inventory does not contain, comes from the 2024 fuel and energy balance (Bureau of National Statistics, 2025). In each year, use equals the 2024 value multiplied by an activity index and an intensity factor; substitution moves part of the use from one fuel to another.

**Transformation** comprises electricity generation, heat production and networks. Network losses are 8.56% of electricity supply and 7.97% of heat supply. In 2024, 118.7 TWh of electricity was generated, 58.6% of it from coal and 23.6% from gas; coal accounted for 68.8% of heat production. The inventory does not divide plant fuel between electricity and heat. We divided it by plant type in the 2024 balance: boiler houses and condensing plants keep their own fuel, and the fuel of combined heat and power (CHP) plants is divided in proportion to the output of the two kinds of energy. The efficiency of electricity generation is then 40.91% and that of heat 48.97%; it is the same for coal and gas. Of the 141.7 Mt emitted by plants in 2024, electricity accounts for 74.2 Mt and heat for 67.5 Mt; below, "power plants" means the electricity part only. The division of CHP fuel is a convention, so other splits are tested in Section 3.9. Net electricity imports are held at the 2024 level. The equations of the model are given in Section S15 of the supplement.

**Fugitive emissions** are calculated as 2024 emissions multiplied by a production index and an abatement factor. For coal mining, 72.52% of output follows coal use in the model; the rest corresponds to exports, which are held at the 2024 level (author assumption). Emissions from the oil subsector, venting and flaring follow the oil production forecast to 2029 (Ministry of National Economy, 2024, p. 15), after which the index is constant; emissions of the natural gas subsector are held at the 2024 level.

The emission factors of each branch are derived from the 2024 inventory and do not change.

## 2.4. Scenarios and demand growth

The scenarios show the consequences of explicit assumptions and are not a forecast or a least-cost pathway. The Energy (7) and IPPU (3) scenarios concern different emission sources (Table 2). Each Energy scenario is calculated under low and high demand. Below, where two values are given for Energy, the first refers to low demand and the second to high demand.

**Table 2. Energy and IPPU scenarios.**

| Scenario | Change relative to the Baseline | Main basis |
|---|---|---|
| **Energy** | | |
| Baseline | demand grows; fuel mix, plant efficiency and emission factors as in 2024 | 2024 inventory and energy balance |
| Official plans | electricity generation mix | 15% renewables in 2030 and 50% alternative sources in 2050 (Government of the Republic of Kazakhstan, 2023a, pp. 5–6); 27% gas from 2029 (Government of the Republic of Kazakhstan, 2025a); 2.4 GW of nuclear power in 2035 (Ministry of Energy, 2026b), 6.0 in 2040 and 8.4 in 2050 (President of the Republic of Kazakhstan, 2026); 7% hydropower from 2035 (IEA, 2022a, p. 74) |
| Coal to gas | gas instead of coal in electricity, heat and buildings | 38% gas in generation in 2035 (IEA, 2022a, p. 74); phase-out of coal heating by 2040 (IEA, 2022a, p. 115) |
| Low-carbon power | generation mix of a carbon neutrality scenario | Zhakiyev et al. (2023, Table 3); limits for nuclear, hydropower and hydrogen from the official plan and projection (Table S14) |
| Efficiency | building retrofits, industrial efficiency, electrification of road transport | World Bank Group (2022, pp. 30, 33); IEA (2022a, p. 132; 2023, p. 93) |
| Methane | abatement of fugitive methane | NDC 3.0: −42% for energy and waste together, a conditional target (Republic of Kazakhstan, 2026c, PDF p. 94; IEA, 2026a, pp. 8, 61–62); assigning it to Energy alone is an author assumption |
| Combined | Low-carbon power, Efficiency and Methane together with gas replacing coal in heat and buildings | basis of the respective scenarios |
| **IPPU** | | |
| Baseline | remaining-emissions factors equal 1.00 | 2024 level |
| Moderate | factors 2030 / 2050: clinker, lime, glass 0.85 / 0.60; metal industry 0.90 / 0.65; chemical industry 0.90 / 0.65 | author assumptions |
| Ambitious | factors 2030 / 2050: clinker, lime, glass 0.70 / 0.30; metal industry 0.75 / 0.35; chemical industry 0.70 / 0.30 | author assumptions |

Source: model parameters; the numerical values for Energy and the basis of each are in Table S14. The factor for category 2.A.4 is 1.00 in all IPPU scenarios.

**Two demand variants.** GDP and population are the same in both variants. GDP follows the forecast for 2025–2029 (Ministry of National Economy, 2024, Table 1) and then grows by 3.90% per year to 2035, which is consistent with the official average of 4.5% for 2026–2035 (Ministry of National Economy, 2025). After 2035, 3.0% per year is assumed (author assumption). The variants differ in how energy use responds to this growth (Table 3). Under low demand, electricity use follows generation in the reference scenario of Zhakiyev et al. (2023, Table 3). Under high demand, it follows the official forecast balance: 163.6 TWh in 2032 (Ministry of Energy, 2026a, p. 3) against 120.0 TWh in 2024 (KEGOC, 2025, p. 21). Each series yields an elasticity to GDP (the percentage by which use grows when GDP grows by 1%), which is also applied to the other energy use of the producing sectors. Only residential fuels and heat grow with population. We did not use the historical elasticity because it is unstable: in the series of the Bureau of National Statistics it is 0.14 for 2010–2024 and 1.08 for 2015–2024. Starting in 2016 or 2017 gives 0.55–0.57, close to the low variant, and starting in 2018 gives 0.01. The extreme cases are tested in Section 3.9. A test of the rule on the past gives a mixed result: for 2015–2024 it understates primary energy by 14.3% and 7.2%, while final use is reproduced almost exactly under low demand (−0.1%) and overstated by 8.2% under high demand (Table S40). Growth may be faster than in the model: in 2025 primary energy use grew by 7.7%, against 2.3% and 3.7% in the model.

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

**Official plans** contains the official targets that we could enter in the model as measures; all of them concern the electricity generation mix. The Green Economy Concept as amended in 2024 also gives numbers for the energy intensity of GDP, buildings, industry and coal-fired generation (President of the Republic of Kazakhstan, 2024). NDC 3.0 adds targets for 2035: −42% for fugitive methane (a conditional target) and at least 20% renewable and 35% low-carbon sources in generation (Republic of Kazakhstan, 2026c, PDF pp. 73, 94). These targets are not in the scenario: some name a result without measures, and the 2035 shares were found after it was built. Meeting them is tested separately (Section 3.7). Heat, industry, transport and buildings remain as in the Baseline: this is a property of the scenario design, not a result. Table S26 lists all the targets found. The national coal generation project, about 7.8 GW (Government of the Republic of Kazakhstan, 2026a, p. 1), is not in the scenarios and is examined in Section 3.7.

Three choices are ours. Nuclear plants run from 2035 with a capacity factor of 0.9, and their capacity grows linearly: 2.4, 6.0 and 8.4 GW, or 18.9, 47.3 and 66.2 TWh, in 2035, 2040 and 2050. "Alternative sources" are read as wind, solar, hydropower and nuclear together. The "share of gas generation" is read as a share of electricity output; coal receives the remainder.

The second choice has an awkward result. The sum of alternative sources is fixed (50% in 2050), so in this scenario new nuclear output displaces wind and solar, not coal: 18.6 and 44.7 TWh are left for them in 2050. This is our reading of the target. Under the other reading, in which nuclear power is added to wind and solar and displaces coal, 2050 emissions are 341.8 and 421.4 Mt instead of 377.1 and 455.0 Mt.

**The other scenarios** also rest on author assumptions (Section S11 of the supplement). The main ones are as follows.

- **Coal to gas:** the growth of the gas share to 2035 is continued at the same pace to 2050 and applied to heat; gas replaces coal in buildings.
- **Low-carbon power:** the shares, not the volumes, of generation are taken from the source; in 2050 gas supplies 32.7 and 34.4%, nuclear 26.2 and 25.7%, wind and solar together 28.5%, and coal 1.5%. Nuclear power does not exceed the official capacity, nor hydropower the official projection, and hydrogen appears after 2035. Coal gives the missing output before 2035 and gas afterwards.
- **Efficiency:** 2% of buildings are retrofitted each year, saving 50% of fuel and heat; electrification of road transport follows the global IEA scenario with a delay of ten years and by 2050 replaces 66.3% of motor fuel.
- **Methane:** fugitive methane falls by 42% by 2035; by 2050, 25% of methane remains in oil and gas and 50% in coal mining.

## 3.2. Baseline and official plans

Without new measures, Energy emissions rise from 290.0 Mt CO2eq in 2024 to 327.1–351.8 Mt in 2030 and 439.2–536.3 Mt in 2050 (Figure 2, Table 4). The increase by 2050 is 51.5–84.9%. Power plants and heat production account for more than half of the increase: 79.7 of 149.2 Mt under low demand and 133.2 of 246.3 Mt under high demand. Transport adds another 21.4–38.0 Mt.

![Figure 2](../../figures/figure_8_energy_scenario_pathways_2024_2050_crt2026.png)

*Figure 2. Energy emissions in seven scenarios under two demand variants, 2030 and 2050, Mt CO2eq (AR5 GWP100). Dashed line: Energy in 2024; dotted line: reference level of the Strategy for all sectors together. Source: authors' calculations.*

Official plans slow the growth but do not stop it: emissions reach 316.2–339.3 Mt in 2030 and 377.1–455.0 Mt in 2050, 30.0–56.9% above 2024. Relative to the Baseline, 2050 emissions are 62.1–81.3 Mt lower. This is less than the difference between the two demand variants of the Baseline itself (97.1 Mt): the rate of demand growth affects the result more than the plans do.

First, growth in generation absorbs the improvement in its mix: the coal share of electricity falls from 58.6% to 21.9%, but generation rises from 118.7 to 197.2–258.0 TWh. As a result, power plant emissions change from 74.2 Mt only to 63.8–83.4 Mt. Second, the scenario by design leaves the other sources as in the Baseline. Their emissions reach 313.3–371.5 Mt in 2050 and alone exceed the 2024 level of the whole sector.

**The target for the energy intensity of GDP** does not change this conclusion. The Green Economy Concept requires cuts of 15, 25 and 35% from the 2021 level by 2030, 2040 and 2050 (President of the Republic of Kazakhstan, 2024, Table 1). In Official plans, primary energy intensity in 2050 is lower by 40.5% under low demand and by 27.8% under high demand (Table S27): in the first case the target is met without additional measures, in the second it requires them. But the target is relative: it allows about 411 Mt in 2050.

## 3.3. Contribution of the groups of measures

By 2050 Low-carbon power reduces emissions most and Methane least, whatever the split of plant fuel. The split changes the distance between the measures: with a heat efficiency of 75%, the effect of Low-carbon power is 122.4–157.3 Mt instead of 93.0–119.6 Mt (Table S29). The order of the three middle groups also depends on other assumptions (Section 3.9). No single group returns emissions to the 2024 level (Tables 4 and S15).

**Table 4. Energy emissions by scenario, Mt CO2eq (AR5 GWP100); 290.0 in 2024.**

| Scenario | 2030, low | 2030, high | 2040, low | 2040, high | 2050, low | 2050, high | Difference from Baseline in 2050, low | Difference from Baseline in 2050, high |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 327.1 | 351.8 | 383.0 | 439.9 | 439.2 | 536.3 | — | — |
| Official plans | 316.2 | 339.3 | 334.1 | 382.2 | 377.1 | 455.0 | −62.1 | −81.3 |
| Coal to gas | 317.4 | 341.4 | 352.3 | 404.9 | 386.8 | 472.6 | −52.4 | −63.7 |
| Low-carbon power | 320.9 | 346.3 | 327.6 | 373.4 | 346.2 | 416.7 | −93.0 | −119.6 |
| Efficiency | 318.4 | 342.8 | 358.1 | 412.6 | 392.9 | 482.8 | −46.3 | −53.5 |
| Methane | 319.6 | 344.2 | 366.0 | 422.2 | 415.8 | 511.7 | −23.4 | −24.6 |
| Combined | 299.6 | 324.4 | 270.0 | 311.4 | 242.4 | 304.8 | −196.8 | −231.5 |

Source: authors' calculations. The effects of individual scenarios are not additive.

**Low-carbon power** lowers 2050 emissions by 93.0–119.6 Mt. Power plant emissions fall from 123.2–161.2 Mt in the Baseline to 34.4–47.1 Mt with the same generation. Even so, emissions of the whole sector remain 19.4–43.7% above the 2024 level, because heat production, transport and direct fuel combustion continue to grow.

In 2030 the same scenario is the weakest of the single ones: emissions are only 6.2–5.6 Mt below the Baseline. Nuclear power is not yet running, hydropower output hardly grows in the official projection (11.6 TWh, against 11.3 in 2024), there is no hydrogen, and coal gives 53.3–54.5% of generation. The effect of the mix comes after 2035.

**The other measures:**

- **Coal to gas** lowers emissions by 52.4–63.7 Mt but needs 70.5 and 85.4 billion m³ of natural gas in 2050, against 24.8 in 2024. Marketable gas output was 27.4 billion m³ in 2025 (Table S30). This means large imports or new production. The model leaves out additional gas leaks.
- **Efficiency** lowers emissions by 46.3–53.5 Mt. Transport emissions fall by 27.5–35.9 Mt, but the additional electricity, generated with the 2024 mix, adds 24.3–31.7 Mt.
- **Methane** lowers emissions by 23.4–24.6 Mt.

## 3.4. Combined scenario

Under low demand the combined scenario lowers emissions; under high demand it only brings them almost back to the present level. In Combined, 2050 emissions are 242.4–304.8 Mt, 196.8–231.5 Mt below the Baseline. Under low demand this is 16.4% below 2024; under high demand it is 5.1% above, with a peak of 338.5 Mt in 2034, before nuclear power starts. The result rests on two conditions (Section 4.2): nuclear power reaches 7.8 and 8.4 GW, that is, the official programme is carried out almost or completely, and natural gas use rises from 24.8 to 52.3 and 68.2 billion m³. This is not the limit of what is possible: Combined has no CO2 capture and no electrification of industry, and coal still provides 34.8% of heat in 2050. The largest contributions come from power plants (81.3–97.0 Mt), heat production (34.4–39.3 Mt) and transport (27.5–35.9 Mt; Figure 3).

![Figure 3](../../figures/figure_9_energy_combined_by_sector_2050_crt2026.png)

*Figure 3. From the Baseline to Combined by sector group, 2050, Mt CO2eq (AR5 GWP100). Source: authors' calculations.*

The largest part of the remainder is heat and electricity together: 105.6–138.6 Mt, 44–45% of sector emissions (Table S16). In the main calculation more of it falls to heat: 63.7–74.3 Mt against 41.9–64.3 Mt from power plants. This order is not robust (Section 3.9), so we speak of the two sources together.
