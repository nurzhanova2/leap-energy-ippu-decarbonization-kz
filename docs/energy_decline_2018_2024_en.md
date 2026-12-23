# The fall in Energy emissions in 2018–2024: a check

> **Status (23 December 2026).** Data check for Section 3.1 of the [joint article](article/04_ippu_en.md). The inventory was not corrected; "adjusted" series are the authors' calculations. Unless stated otherwise, the numbers come from `data/processed/energy_decline_2018_2024.csv`, script `scripts/analyze_energy_decline_2018_2024.py`.

## Conclusion

According to CRT 2026, emissions of the sector fell from 366.1 Mt CO2eq in 2018 to 290.1 Mt in 2024, by 76.0 Mt (−20.8%). **This cannot all be treated as an emission reduction.** Category 1.A.5 "Other" lost 69.8 Mt, but it is where the fall appears, not its cause. It combines an unusual CO2 factor, a balancing row of the statistics and a change in gas accounting. A further 14.5 Mt arise because petrol and diesel of the population are counted in the residential sector only up to 2020.

Without 1.A.5 and this fuel, emissions did not fall but rose from 279.0 to 287.2 Mt (+3.0%). The share of real reduction cannot be determined from the available data.

**Table 1. Split of the 2018–2024 change, Mt CO2eq**

| Component | Change | Reliability |
|---|---:|---|
| Excess CO2 of liquid fuel in 1.A.5 | −15.4 | the factor is proven non-physical; the cause is unknown |
| Petrol and diesel of the population in 1.A.4.b | −14.5 | composition proven; double counting proven for part of the petrol |
| Remaining change of 1.A.5 | −54.4 | mainly gas from the balancing row |
| All other categories | +8.3 | growth and decline within the group offset each other |
| **Total** | **−76.0** | |

## 1. Accuracy of the data

- The categories and 1.A.5 fuels in our CSV files match `Table1` and `Table1.A(a)s4` of the CRT 2026 files in all 15 years, 2010–2024. There is no extraction error.
- The 2018 level depends on the submission: 319.6 Mt in CRF 2023, 339.7 Mt in CRT 2025 and 366.1 Mt in CRT 2026 (all with AR5 GWPs). For 1.A.5 the values are 57.2, 57.2 and 72.6 Mt.

## 2. Liquid fuel: two features of CRT 2026

**The factor in 1.A.5.** Consumption is almost the same in CRT 2025 and CRT 2026, but CO2 differs. In CRT 2025 the factor is 72–77 t CO2/TJ in every year.

**Table 2. Liquid fuel in 1.A.5 and 1.A.4.b**

| Year | 1.A.5 factor, CRT 2026, t/TJ | Same, CRT 2025 | Excess CO2 in 1.A.5, Mt | Added to 1.A.4.b, PJ | Petrol and diesel to the population, BNS, PJ | Added to 1.A.4.b, Mt CO2 |
|---|---:|---:|---:|---:|---:|---:|
| 2010 | 104.9 | 73.3 | 7.5 | 100.9 | — | 7.1 |
| 2014 | 268.0 | 72.1 | 9.0 | 206.2 | — | 14.6 |
| 2015 | 430.9 | 72.0 | 14.1 | 214.0 | 214.0 | 15.2 |
| 2016 | 289.5 | 71.6 | 15.0 | 193.5 | 193.5 | 13.7 |
| 2017 | 322.8 | 73.7 | 15.7 | 203.7 | 203.7 | 14.4 |
| 2018 | 224.6 | 72.7 | 15.4 | 205.1 | 205.1 | 14.5 |
| 2019 | 71.5 | 71.5 | 0.0 | 220.1 | 220.1 | 15.6 |
| 2020 | 72.7 | 72.8 | 0.0 | 219.7 | 219.7 | 15.5 |
| 2021 | 76.8 | 76.8 | 0.0 | 0.0 | — | 0.0 |

**Fuel of the population.** The addition to the residential sector equals the petrol and diesel "supplied to the population" in the BNS balance (converted at 44.3 and 43.0 TJ/kt, IPCC 2006). Liquid fuel of transport hardly changed between the submissions. In 2018, road transport (187.2 PJ) and the population (141.8 PJ) together have more petrol than all domestic uses in the balance (207.3 PJ). At least 121.8 PJ of petrol, about 8.4 Mt CO2, is therefore counted twice. There is no such proof for diesel. NID 2026 (p. 94) states that motor fuel from 1.A.4 and 1.A.5 is allocated to transport.

**The version "terajoules were moved but CO2 was not" is not confirmed for 1.A.5.** The terajoules hardly changed between submissions. The excess CO2 in 2016–2018 is close to the CO2 of the population's fuel, but in 2012–2014 it is much smaller, and in 2019–2020 it is absent although the addition to 1.A.4.b remains. This is a coincidence, not a proven link.

## 3. Gas in 1.A.5

In 2018 gas in this category amounted to 647.8 PJ and 36.3 Mt CO2, in 2020 for 2.0 PJ, and in 2024 for zero.

- **Where it came from.** Two rows of the BNS balance under "Other consumption", associated petroleum gas (10,644 million m³) and stripped gas (7,897 million m³), give 644.9 PJ, or 99.5% of 1.A.5 gas in 2018. In 2015–2019 they explain 95–100%.
- **What the row is.** In the balances for 2015 and 2016 BNS explains that "Other consumption" is an estimate made to balance the items. It is not measured combustion. NID 2026 (p. 55) notes "substantial errors" in it (our translation).
- **Where it went.** From 2019 the balance shows associated gas as "commercial output"; its volume fell from 32,785 to 20,606 million m³, and the output of stripped gas disappeared from the table. In 2020 "Other consumption" of associated gas also became zero. Other inventory categories did not absorb this gas: all gas in the sectoral approach fell from 1,230 PJ in 2018 to 583 PJ in 2020.
- **Did gas consumption fall?** The sources disagree. The reference approach of the inventory shows a fall from 1,149 to 794 PJ in 2018–2019, but it uses the same associated gas series with the new definition. The BNS balance in IEA format, by contrast, shows growth of primary gas consumption from 780 to 842 PJ.

## 4. Independent checks of the trend

- **Reference approach:** CO2 fell from 275.7 to 244.4 Mt (−11.4%), and in the sectoral approach from 321.3 to 247.6 Mt. The gap between them narrowed from 45.5 to 3.2 Mt. The reference approach also depends on the new definition of associated gas.
- **Balance in IEA format:** primary consumption of fossil fuels was 3,074 PJ in 2018 and 3,046 PJ in 2023 (−0.9%). Some sheets of this workbook are marked "UNOFFICIAL" and the series fluctuates strongly (2,255 PJ in 2015), so this is indirect evidence.

## 5. Changes by category

**Table 3. Emissions by category, CRT 2026, Mt CO2eq**

| Category | 2018 | 2024 | Change | Note |
|---|---:|---:|---:|---|
| 1.A.1.a Electricity and heat | 109.5 | 141.7 | +32.1 | part of the growth may be coverage |
| 1.A.1.b, 1.A.1.c Refining, extraction | 24.7 | 17.9 | −6.8 | |
| 1.A.2.a Iron and steel | 28.3 | 8.7 | −19.6 | steel output did not fall |
| 1.A.2, other | 16.4 | 9.7 | −6.6 | non-ferrous metals have no coal in 2024 |
| 1.A.3 Transport | 26.7 | 33.0 | +6.4 | |
| 1.A.4 Other sectors | 46.3 | 36.9 | −9.4 | 2018 includes 14.5 Mt of the population's fuel |
| 1.A.5 Other | 72.6 | 2.8 | −69.8 | |
| 1.B Fugitive emissions | 41.5 | 39.3 | −2.3 | |

- **Power plants.** Gas in 1.A.1.a in 2018 (225.6 PJ) nearly equals the sum of natural and stripped gas in the balance. Associated gas used for electricity and heat (95.7 PJ) is not part of this sum.
- **Iron and steel.** Steel production was 4,006 kt in 2018 and 4,113 kt in 2024. The fall of 19.6 Mt therefore cannot be explained by output. The 2018 level was also recalculated: 19.6 Mt in CRT 2025 against 28.3 Mt in CRT 2026.
- **Non-ferrous metals.** Coal (61.0 PJ in 2023) is absent in 2024 from both the inventory and the balance, while coal of power plants grew by 76.7 PJ. This looks like a transfer but is not proven.

**Table 4. Change to 2024 from different start years, %**

| Start year | CRT 2026 | Without 1.A.5 | Without 1.A.5 and the population's fuel | Reference approach, CO2 |
|---|---:|---:|---:|---:|
| 2010 | +3.3 | +27.8 | +32.0 | +10.9 |
| 2013 | 0.0 | +18.3 | +25.0 | +9.0 |
| 2014 | −19.0 | −7.0 | −2.4 | +6.7 |
| 2015 | −15.9 | +1.7 | +7.5 | +10.0 |
| 2017 | −17.2 | +1.1 | +6.5 | −1.0 |
| 2018 | −20.8 | −2.1 | +3.0 | −11.4 |
| 2019 | −8.4 | −0.2 | +5.5 | −4.7 |
| 2020 | −3.3 | +3.5 | +9.6 | +7.7 |
| 2021 | +12.3 | +12.2 | +12.2 | +17.0 |
| 2022 | −1.0 | +2.6 | +2.6 | +3.7 |

The fall is marked only from 2014–2019. The jump of 2013–2014 (290.0 → 358.3 Mt) coincided with a change of the balance format, to which the NID (p. 55) relates the excess of the sectoral over the reference approach.

**The year 2021 (258.2 Mt) should not be used as a starting point.** Gas in 1.A.1 drops to 25.2 PJ against 359.2 PJ in 2020 and 391.9 PJ in 2022. The sectoral approach has 252.1 PJ of gas in total and the reference approach 648.1 PJ, while in the BNS balance transformation, own use and final consumption alone took 730.6 PJ. The missing gas corresponds to roughly 22–27 Mt CO2.

## 6. Three levels of conclusions

**Proven by the data**

1. The numbers were extracted correctly; the fall is in the inventory itself.
2. The liquid fuel factor of 1.A.5 in 2010–2018 (105–431 t/TJ) is impossible for oil products and is absent from CRT 2025; the excess in 2018 is 15.4 Mt.
3. The addition to the residential sector up to 2020 equals the population's fuel in the balance; in 2018 at least 121.8 PJ of petrol is counted twice.
4. Gas in 1.A.5 in 2018 is the balancing row for associated and stripped gas; the way associated gas is shown changed in 2019.
5. The size and sign of the trend depend on the start year and on the treatment of 1.A.5.

**Probable**

1. Most of the fall of 1.A.5 gas reflects a change in accounting, not less combustion.
2. Diesel of the population is also counted twice.
3. Part of the growth of power plants and of the fall in metallurgy is a transfer of fuel between categories.
4. The low level of 2021 is caused by incomplete allocation of gas.

**Unknown**

1. Why CO2 of liquid fuel in 1.A.5 rose in CRT 2026. NID 2026 (p. 95) reports a recalculation of "Other sectors" but not of 1.A.5.
2. How much associated and stripped gas was actually burned.
3. Where the coal of 1.A.5 was allocated (−12.6 Mt CO2).
4. What the 2018–2024 change would be with uniform definitions.

The 2023 inventory review report is missing from `data/raw/`: the file was not downloaded. No replies to reviewers on 1.A.5 were found in NID 2026.

## 7. What this means for the article

- **The 2024 base is suitable for the scenarios.** The share of 1.A.5 is 1.0%, and the sectoral and reference approaches differ by 1.3% in CO2, less than in any other year since 2010.
- **Caveats on the base.** The liquid fuel factor of 1.A.5 in 2024 is 50.8 t/TJ, lower than usual; with the 2023 factor emissions would be 1.1 Mt (0.4%) higher. The split of coal between power plants and non-ferrous metals is unreliable; this does not affect the sector total.
- **Growth in Baseline.** It can be described as growth from the 2024 level. It should not be said to "replace an achieved reduction" or "reverse the trend".
- **Strategy.** The comparison of levels in 2030, 2040 and 2050 starts from 2024 and does not change. The fall after 2018 should not be cited as a sign of progress towards the targets.
- **1990.** The comparison of −10.5% is arithmetically correct, but the series between these years should be used with caution.

## 8. Noticed along the way, not corrected

- In CRT 2026 coal of petroleum refining (1.A.1.b) in 2022 and 2023 is exactly equal to coal of non-ferrous metals (1.A.2.b): 77.8 and 61.0 PJ. CRT 2025 has no coal in 1.A.1.b in these years. A repetition of 7.6 and 6.0 Mt CO2 is possible; it is part of the recalculation of 2023.
- In CRT 2026 diesel and liquefied petroleum gas of cars (1.A.3.b.i) in 2018 have the same consumption, 21.4 PJ, and the same factor.

## Sources

CRF 2023, CRT 2025 and CRT 2026 of the Republic of Kazakhstan; NID 2026, pp. 54–55, 63, 70, 81, 84–88, 94–95; BNS fuel and energy balances for 2015–2020 (archives `bns_energy_balance_*_ru.rar`) and 2021–2024; BNS balance in IEA format for 2014–2023.
