# What is missing to reach the reference level

Русская версия: [06_gap.md](06_gap.md).

> **Status (23 December 2026).** Draft of Section 3.8 of the joint article under the [plan](../article_structure_en.md), with Table 8 and Figure 8. This is a back-calculation from the Strategy level, not one more scenario: the set of seven Energy and three IPPU scenarios and their results are unchanged.

## 3.8. What is missing to reach the 2050 reference level

For Energy to fall to 135.8 Mt CO2eq in 2050, the measures of Combined would need a further cut of 108.4 Mt under low demand and 161.0 Mt under high demand (here and below, the first value is for low demand and the second for high demand). This is 44.4% and 54.2% of the emissions that remain in Combined. No single group of sources provides a cut of this size.

**Method.** The level of 135.8 Mt covers all sectors without land use (President of the Republic of Kazakhstan, 2023, Table 2, p. 17 of the English text). The weakest condition gives this whole level to Energy. We then left 20, 40 and 60 Mt to the other sectors as a parameter; for scale, they emitted 70.4 Mt in 2020 (ibid., Table 1, p. 8). These are illustrative values, not a forecast and not a result of our IPPU model.

The extra cuts are placed on top of Combined and recalculated with the same model, so the links are included: less coal means lower mining emissions, except for the exported part, and more electrification means more generation. Two extreme methods are used. In the first, an energy carrier without emissions, supplied from outside the model boundary, replaces the emitting source. In the second, electricity generated with the Combined mix replaces fuels and heat. The ranges in Table 8 show the difference between the two methods.

**Table 8. Conditions under which Energy falls to the reference level in 2050, by the amount taken by other sectors.**

| Indicator | Demand | 0 Mt | 20 Mt | 40 Mt | 60 Mt |
|---|---|---:|---:|---:|---:|
| Left for Energy, Mt CO2eq | both | 135.8 | 115.8 | 95.8 | 75.8 |
| Excess in Combined, Mt CO2eq | low | 108.4 | 128.4 | 148.4 | 168.4 |
| | high | 161.0 | 181.0 | 201.0 | 221.0 |
| Average change from 2024, % per year | both | −2.9 | −3.5 | −4.2 | −5.0 |
| Equal cut of all groups beyond Combined, % | low | 44.2–49.5 | 52.4–57.6 | 60.6–65.4 | 68.8–73.0 |
| | high | 54.1–59.4 | 60.8–65.8 | 67.6–72.0 | 74.3–78.1 |
| Cut of the remaining groups if industry and fugitive emissions are cut by at most 50%, % | low | 44.2–49.5 | 53.0–59.0 | 63.1–68.3 | 73.1–77.3 |
| | high | 55.0–61.0 | 63.2–68.6 | 71.5–75.9 | 79.7–83.1 |
| The same if industry and fugitive emissions are not cut beyond Combined, % | low | 54.5–59.1 | 64.5–68.7 | 74.6–77.9 | 84.6–86.9 |
| | high | 66.1–70.2 | 74.3–77.7 | 82.5–85.0 | 90.7–92.1 |
| Smallest number of the eight groups to be removed fully | low | 2–3 | 3 | 4 | 4 |
| | high | 3 | 4 | 4 | 5 |
| Demand index at which the measures of Combined are enough (2024 = 1) | — | 0.61 | 0.42 | 0.23 | none above 0.1 |

Source: `data/processed/energy_gap_to_strategy_2040_2050_crt2026.csv`; authors' calculations. Groups: electricity, heat, energy industries' own use, industry, transport, buildings and other sectors, fugitive emissions from coal, fugitive emissions from oil and gas. The percentage cut is the share of emitting energy that is replaced and, for fugitive emissions, the share of the emissions themselves. The limits of 0% and 50% are illustrative author assumptions.

**Which groups matter most.** Heat gives the most: replacing it fully lowers the emissions of Combined by 70.4 and 82.2 Mt, or by 63.8 and 74.5 Mt if electricity with the Combined mix replaces it. Yet even electricity and heat without emissions are not enough: 136.0 Mt remains under low demand, 0.2 Mt above the level, and 165.3 Mt under high demand (Figure 8). Under low demand, adding any third group is enough. Under high demand, transport, buildings, industry or own use would do, but fugitive emissions would not. If other sectors take 60 Mt, four groups have to be removed fully under low demand and five under high demand.

![Figure 8](../../figures/figure_14_energy_gap_to_strategy_2050_crt2026.png)

*Figure 8. Energy emissions in 2050 when groups of sources are removed fully and one after another beyond Combined. The order of the groups is illustrative. Fugitive emissions remain in the last step. The Strategy level is without land use. Source: authors' calculations.*

**Electrification without clean generation gives less.** Moving industrial fuels to electricity with the Combined mix lowers emissions by 12.6 and 16.4 Mt instead of 25.9 and 33.9 Mt with a carrier without emissions. The load on the power system rises at the same time. Generation in Combined in 2050 is 236.3 and 309.0 TWh against 118.7 TWh in 2024; with heat, transport and buildings moved fully to electricity it would be 380.0 and 479.9 TWh.

**The role of demand.** Low and high demand differ by 52.7 Mt. But the absence of demand growth alone does not close the gap: with demand at its 2024 level, the measures of Combined leave 176.2 Mt. They would reach the level if the demand index fell to 0.61, that is, 39% below 2024. If demand does not grow, the extra equal cut of all groups is 22.8–26.7% instead of 44.2–49.5% under low demand and 54.1–59.4% under high demand.

**Pace.** Even if the whole level is given to Energy, its emissions have to fall by 2.9% per year on average from 2024 to 2050; in Combined they change by −0.7% and +0.1% per year. The gap in 2040 is smaller: 32.1 and 71.2 Mt against 238.3 Mt. Closing it needs a fall of 1.2% per year, while emissions in Combined change by −0.4% and +0.4% per year.

**Limitations.** The model has no costs, capacities, construction times or power system reliability. The calculation therefore does not choose the best set of measures and does not show whether the level can be reached; it states the conditions under which the sum adds up. Removing a group fully is an arithmetic limit, not a proposal. The main author assumptions are:

- one unit of replaced energy needs 0.33 units of electricity for heat, transport and buildings and 1.0 for industry and own use; one value is used for all transport, including aviation;
- plant fuel is split between electricity and heat in proportion to output; this determines how much of the emissions falls to each of the two groups, but not their sum in the base year;
- the new carriers cause no emissions within the country, and emissions from producing them are not counted;
- CO2 capture is not treated separately; in this calculation it is equivalent to a cut of the group concerned;
- when the demand index changes, residential fuels and heat still follow population, while coal exports and fugitive emissions from oil and gas stay as in Combined;
- the Strategy levels for 2040 and 2050 are indicative and rest on an earlier inventory.

## Draft for the discussion: what this means for policy

> **Note.** A paragraph for Section 4 (Discussion); move it there when the article is assembled and delete it here.

The back-calculation shifts attention from electricity alone to heat and final energy use. Within this model, even fully carbon-free electricity and heat do not bring Energy down to the 2050 level, although they almost reach it under low demand. Plans that describe only the electricity mix in detail therefore leave most of the remainder open. Three findings do not depend on the order of measures used here. First, heat production is the largest single remainder and needs a trajectory of its own. Second, electrification and clean generation are needed together: each gives less alone. Third, demand growth sets the size of the task, but restraining it does not replace the other measures. How the 2050 level is divided between sectors also matters: every 20 Mt left to other sectors raises the required cut of all Energy groups by about 6–8 percentage points. The calculation does not show which of these conditions are feasible or what they cost.

## References for this section

President of the Republic of Kazakhstan. (2023). The full entry is in [05_strategy_countries_en.md](05_strategy_countries_en.md#references-for-this-section).
