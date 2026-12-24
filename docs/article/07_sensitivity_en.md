# How far the conclusions depend on the assumptions

Русская версия: [07_sensitivity.md](07_sensitivity.md).

> **Status (24 December 2026).** Draft section of the joint article. Proposed place: Section 3.9, after [Section 3.8](06_gap_en.md); the numbers of the table and figure (9) are provisional. This is a sensitivity analysis, not new scenarios: the set of seven scenarios, their parameters and their results are unchanged. The calculation was done in Python; it was not entered in LEAP.

## 3.9. Robustness of the Energy conclusions

The main conclusion is robust: none of the 27 tested assumptions alone brings Combined down to the reference level of 135.8 Mt CO2eq in 2050. The growth of emissions in Official plans is robust too: among single assumptions, only an almost complete absence of demand growth stops it. The order of the middle scenarios and the leading role of heat are less certain: they change when assumptions change moderately.

**Method.** We changed one assumption at a time and recalculated the scenarios with the same model under both demand variants. Almost all ranges are illustrative author assumptions; five rest partly or fully on sources (Table S21 of the [supplement](supplement_en.md)). To make the comparison independent of the width of the ranges, we also changed by ±20% every assumption whose reference value is not zero. For each conclusion we then found the nearest value at which it stops holding; the search also went beyond the ranges, up to set bounds. No probabilities were assigned.

**Table 9. Which conclusions about 2050 hold.** The first value is for low demand and the second for high demand.

| Conclusion | When one assumption changes | What changes it |
|---|---|---|
| Combined is above 135.8 Mt | holds | only all favourable values at once: 128.9 Mt under low demand; under high demand 138.3 Mt, and the conclusion holds |
| Combined is the lowest of the seven scenarios | holds | unchanged in the extreme cases as well |
| Official plans is above the 2024 level | holds in the tested range | an elasticity of demand to GDP below 0.12 and 0.08 of the reference, that is, almost no demand growth; or all favourable values at once |
| Low-carbon power has the largest effect among single scenarios | depends on nuclear output | a nuclear share below 21% and 11% of the assumed one; or 68% of alternative sources in Official plans |
| Heat is the largest remainder of Combined | depends on two assumptions | a nuclear share below 33% and 49% of the assumed one if coal replaces it; or an efficiency of heat above 63% and 59% in the split of plant fuel |
| Order of all seven scenarios | does not hold | Official plans, Coal to gas and Efficiency change places; a plant efficiency of 46.2% and 48.2% instead of 44.7% is enough, for example |
| Combined is below the 2024 level under low demand and above it under high demand | does not hold under high demand | under high demand, GDP growth of 2.7% instead of 3.0% per year after 2035 is enough; under low demand, almost no nuclear output |

Source: `data/processed/energy_scenario_sensitivity_2030_2050_crt2026.csv`; authors' calculations. "Nuclear share of the assumed one" is the ratio to its share in the scenario.

**What matters most.** The link between demand and GDP growth comes first in all scenarios (Figure 9). Changing the elasticity by 40% in both directions shifts Combined by −31.3…+38.2 Mt under low demand and by −59.5…+80.8 Mt under high demand. Nuclear output is second in Combined: without it, emissions are higher by 49.0 and 64.1 Mt if coal replaces it and by 27.9 and 36.5 Mt if gas does. GDP growth after 2035 is third: at 2% and 4% instead of 3% per year, emissions change by −13.0…+13.9 and −25.4…+28.3 Mt. In Official plans, GDP growth after 2035 and the share of alternative sources share second and third place. With an equal change of 20%, plant efficiency stands next to the elasticity: it has the largest effect under low demand and the second largest under high demand. The picture for 2030 is similar: the elasticity changes Combined by −10.5…+11.2 and −20.0…+22.0 Mt, while the nuclear plant is not yet running.

![Figure 9](../../figures/figure_15_energy_scenario_sensitivity_2050_crt2026.png)

*Figure 9. Change in Energy emissions in 2050 when one assumption changes, high demand, Mt CO2eq (GWP100 AR5). The nine largest effects are shown. Under each name: the value that lowers emissions, the reference and the value that raises them. The ranges are mostly illustrative. Source: authors' calculations.*

**Heat.** The conclusion about heat depends on how plant fuel is split, because the inventory gives it as one sum. We split it in proportion to output, so heat and electricity have the same efficiency. If heat is given fuel at an efficiency of 75%, the average for boilers in the Electricity Sector Concept (Government of the Republic of Kazakhstan, 2023, Section 2.5), emissions in 2024 do not change, but electricity becomes the largest remainder of Combined: 54.1 and 70.8 Mt against 41.6 and 48.5 Mt for heat. The sum of the two groups changes less: 95.7 and 119.3 Mt instead of 107.3 and 130.5 Mt. It is therefore safer to speak of heat and electricity together.

**Start of nuclear output.** A move from 2035 to 2040 does not change 2050 in the model but adds 76.6 and 93.5 Mt to the cumulative emissions of Combined, and a move to 2045 adds 190.9 and 235.7 Mt, if coal covers the output before the start.

**Extreme cases.** If all assumptions take their favourable values at once, Combined gives 128.9 and 138.3 Mt and Official plans 226.6 and 242.2 Mt. With all unfavourable values, Combined gives 554.0 and 799.3 Mt. These are extreme cases, not a likely interval: nothing supports such a coincidence.

**Replacing fuels with electricity.** Sources support the ratios we use only in part.

- *Road transport, 0.33.* Electric vehicles are two to four times as efficient as vehicles with combustion engines (IEA, 2023, p. 117), which gives 0.25–0.50. An electric car uses about 70% less energy (IEA, 2026, p. 106), and a heavy truck 1.6 instead of 3.5 kWh/km (ibid., p. 276). If petrol and LPG are assigned to cars and diesel to trucks, the average weighted by the fuel use of 2024 is 0.33. The ratio is supported.
- *Buildings, 0.33.* Heat pumps are three to five times as efficient as fossil fuel boilers (IEA, 2023, p. 117), that is, 0.20–0.33. We took the cautious end. Air-source heat pumps are less efficient in cold climates (IEA, 2022, p. 20); we found no value for Kazakhstan.
- *District heat, 0.33.* Here finished heat is replaced, not fuel. A coefficient of performance of 2–5 (Madeddu et al., 2020, Table 1) gives 0.20–0.50; an electric boiler gives about 1.0.
- *Industry and own use, 1.0.* Electric boilers have an efficiency of 0.95–0.99 and electric furnaces 0.50–0.95 (ibid.). Almost full electrification of EU industry would lower final energy use by 20% (ibid., p. 10), which corresponds to 0.8 on average. The value of 1.0 is cautious but has not been checked for Kazakhstan.

The scenarios use only the first ratio, and its effect is small: −1.5…+3.2 and −2.0…+4.2 Mt in Combined. The others are needed only for [Section 3.8](06_gap_en.md). There, the equal cut of all groups through electrification is 49.5% and 59.4%, and with the lower and upper ratios it is 47.8–51.9% and 57.7–61.5%. If heat and buildings move to direct electric heating, 53.0% and 62.4% are needed.

**Limitations.** The assumptions were changed independently, although in reality they are linked: GDP growth, for example, affects the pace of plant construction. We tested parameter values, not the structure of the model: it has no costs, capacities or load profile. The share of generation from hydrogen was tested, but the energy needed to produce it is not counted. Net electricity imports, population growth and inventory recalculations were not tested. The ranges have to be agreed with the co-authors.

## References for this section

Keys of the entries in [references.bib](../references.bib): `iea2022heatpumps`, `iea2023nze`, `iea2026evoutlook`, `madeddu2020electrification`, `kazakhstan2023powerconcept`.
