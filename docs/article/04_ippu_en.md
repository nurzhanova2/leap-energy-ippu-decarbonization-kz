# IPPU: emissions in 1990–2024 and scenarios

Русская версия: [04_ippu.md](04_ippu.md).

> **Status (23 December 2026).** Draft of Sections 3.1 and 3.5 of the joint article, following the [plan](../article_structure_en.md). The methods are in [02_methods_common_en.md](02_methods_common_en.md) and the detailed tables in the [supplement](supplement_en.md).

## 3.1. Emissions in 1990–2024

**Energy.** According to CRT 2026, emissions of the sector fell from 324.2 Mt CO2eq in 1990 to 156.5 Mt in 1999, then rose to a maximum of 366.1 Mt in 2018 and were 290.1 Mt in 2024, 10.5% below 1990. Electricity and heat production (1.A.1.a) remains the largest source: 141.7 Mt, or 48.8% of the sector's emissions in 2024.

The fall of 76.0 Mt after 2018 cannot be treated entirely as an emission reduction. The category "Other" (1.A.5) decreased from 72.6 to 2.8 Mt, and accounting plays a visible part in this change. First, its CO2 factor for liquid fuel was 224.6 t/TJ in 2018 against the usual value of about 73, which gives an excess of 15.4 Mt. Second, almost all gas of this category in 2018 corresponds to the fuel balance row "Other consumption", which the statistical office defines as a balancing estimate; the way associated gas is shown also changed from 2019. In addition, up to 2020 the residential sector included petrol and diesel of the population (14.5 Mt in 2018), part of which is also counted in transport. Without 1.A.5 and this fuel, emissions rose from 279.0 to 287.2 Mt. The available data do not show which part of the fall is real ([check protocol](../energy_decline_2018_2024_en.md)).

For the scenarios, the reliability of the base year matters more. In 2024, 1.A.5 accounts for 1.0% of the sector's emissions, and the sectoral and reference approaches of the inventory differ by 1.3% in CO2, less than in any other year since 2010. The scenarios therefore start from the 2024 level, and the trend after 2018 is used neither to justify them nor as a sign of approaching the Strategy targets.

![Figure 1](../../figures/figure_12_energy_ippu_emissions_1990_2024_crt2026.png)

*Figure 1. Greenhouse gas emissions of the Energy and IPPU sectors, Kazakhstan, selected years 1990–2024, Mt CO2eq (AR5 GWP100). The scales of the two panels differ. Not all extremes of the series are shown: the Energy minimum is 156.5 Mt in 1999 and the maximum 366.1 Mt in 2018; the IPPU minimum is 7.7 Mt in 1996 and the maximum 25.8 Mt in 2024. Source: CRT 2026 (Republic of Kazakhstan, 2026a); authors' calculations.*

**IPPU.** According to CRT 2026, emissions of the sector fell from 18,018.3 kt CO2eq in 1990 to 7,705.1 kt in 1996 and then rose to 25,789.9 kt in 2024. This is the highest value of the whole series: 43.1% above 1990 and 8.0% above 2023. The composition changed at the same time. Metal industry remained the largest category, but its share fell from 76.3% to 47.6%; the share of mineral industry rose from 16.1% to 35.8%; and F-gases, absent from the inventory in 1990, reached 12.0% (Figures S1 and S2).

The historical series depends markedly on the inventory version. CRT 2026 gives lower IPPU emissions than CRT 2025 in every year of 1990–2023: by 20.8% in 1990 and by 10.8% in 2023 (Figure S3). Both submissions use the same GWPs, so the difference is a recalculation. Its main cause is sinter: to remove double counting, the inventory recalculated the whole series, which accounts for 94.1% of the difference in 1990 and 85.2% in 2023. The previous change of cycle, from CRF 2023 to CRT 2025, altered CO2 from mineral, chemical and metal industry by less than 0.3% in 27 of 32 years (Tables S8 and S9).

The recalculation also changes the assessment of the trend: growth from 1996 to 2023 is 210.0% in CRT 2026 against 118.4% in CRT 2025. Series and base levels are therefore comparable only within one submission. This matters for the scenarios as well: on the CRT 2026 base, the Moderate and Ambitious values are 6.5–8.6% lower than on the CRT 2025 base (Table S11).

## 3.5. IPPU scenarios

**With constant production**, the emissions included in the model fall from 22,088 kt CO2eq in 2024 to 15,463 kt in 2050 in Moderate and to 9,979 kt in Ambitious, that is, by 30.0% and 54.8% (Table 5). Metal industry avoids the most emissions: 4,269.2 of 6,625.2 kt in Moderate and 7,928.5 of 12,109.7 kt in Ambitious in 2050 (Figure 4). These shares follow from the base values and the factors and do not show which technology is more feasible.

**Table 5. IPPU scenarios with constant production and with growth in common with Energy, kt CO2eq (AR5 GWP100); 22,088 in 2024. The change from 2024 is in brackets.**

| Scenario | Year | Constant production | Common growth, low demand | Common growth, high demand |
|---|---|---:|---:|---:|
| Baseline | 2030 | 22,088 (0.0%) | 25,959 (+17.5%) | 28,290 (+28.1%) |
| Moderate | 2030 | 20,006 (−9.4%) | 23,511 (+6.4%) | 25,623 (+16.0%) |
| Ambitious | 2030 | 17,247 (−21.9%) | 20,269 (−8.2%) | 22,089 (0.0%) |
| Baseline | 2050 | 22,088 (0.0%) | 36,403 (+64.8%) | 47,499 (+115.0%) |
| Moderate | 2050 | 15,463 (−30.0%) | 25,484 (+15.4%) | 33,252 (+50.5%) |
| Ambitious | 2050 | 9,979 (−54.8%) | 16,445 (−25.5%) | 21,458 (−2.9%) |

Source: `data/processed/leap_ippu_common_growth_summary_2024_2050_crt2026.csv`; authors' calculations. The 15 model branches only; no reduction is assumed for 2.A.4.

![Figure 4](../../figures/figure_5_leap_ippu_avoided_emissions_2024_2050_crt2026.png)

*Figure 4. Avoided emissions relative to the Baseline by process group in 2030 and 2050 with constant production, kt CO2eq (AR5 GWP100). Source: authors' calculations.*

**With the same growth as in Energy**, the picture is different: the main conclusion depends on production growth. In the Baseline, emissions in 2050 reach 36,403 kt under low demand and 47,499 kt under high demand. The factors reduce them in the same proportion as before, by 30.0% in Moderate and by 54.8% in Ambitious relative to the Baseline, but from a higher level.

- **Moderate does not hold emissions at the 2024 level** under either demand variant: in 2050 they are 15.4% and 50.5% higher.
- **Ambitious lowers them markedly only under low demand**, by 25.5%. Under high demand, emissions rise to 23,146 kt in 2037 and by 2050 return almost to the initial level (−2.9%).

![Figure 5](../../figures/figure_13_ippu_common_growth_2050_crt2026.png)

*Figure 5. IPPU emissions in 2050 in the three scenarios with constant production and with common growth with Energy, kt CO2eq (AR5 GWP100). The dashed line is the 2024 level (22,088). Only the 15 model branches; applying the energy-use index to output is an author assumption. Source: `data/processed/leap_ippu_common_growth_summary_2024_2050_crt2026.csv`; authors' calculations.*

The condition can be expressed as a growth rate. Emissions in 2050 stay at the 2024 level if production grows on average by 1.4% per year with the Moderate factors and by 3.1% with the Ambitious factors. The indices of the Energy model correspond to 1.9% and 3.0% per year. Common growth thus exceeds what Moderate can offset and nearly exhausts what Ambitious can.

The sensitivity analysis (Tables S12 and S13) shows the same limit from another side. In 2050 the factors matter 2.2–2.7 times more than growth only if production grows by no more than 1.5% per year. At 2.0% per year the ratio falls to 1.6, and at 2.8% growth and factors have the same effect. Common growth under low demand lies between the first two cases, and under high demand it is beyond the point of equality. It cannot be claimed that the factors always matter more than growth.

Growth here is an author assumption: the index of energy use of the producing sectors is applied to the output of all 15 branches. The physical output of the branches with data grew by 2.2% per year in 2012–2024, that is, between the two variants, but the rates of individual industries differed widely (Table S7). The result shows the consequence of such growth and is not a forecast of output.

## References for this section

Entry keys in [references.bib](../references.bib): `kazakhstan2023crf`, `kazakhstan2025crt`, `kazakhstan2026crt`, `kazakhstan2026nid`.
