# Common data and methods

Русская версия: [02_methods_common.md](02_methods_common.md).

> **Status (23 December 2026).** Draft of Sections 2.1, 2.2 and 2.5–2.8 of the joint article, following the [plan](../article_structure_en.md). Sections 2.3 and 2.4 are in [03_energy_en.md](03_energy_en.md). Tables 2 and 3 here contain the IPPU part only; at assembly they are to be merged with the tables of the same number in the Energy section. The supplement has not yet been written.

## 2.1. Inventory and base year

Both models are built on one source, Kazakhstan's greenhouse-gas inventory submitted to the UNFCCC in 2026. We use the Common Reporting Tables for 1990–2024 (CRT 2026; Republic of Kazakhstan, 2026a) and the National Inventory Document (NID 2026; Republic of Kazakhstan, 2026b). The base year is 2024, the latest inventory year.

All totals are in CO2eq with 100-year global warming potentials from the IPCC Fifth Assessment Report (AR5): CO2 = 1, CH4 = 28, N2O = 265 (Myhre et al., 2013, Table 8.7). The same GWPs are prescribed for reporting by Parties (UNFCCC, 2019, annex, para. 37).

The coverage of the sectors differs (Table 1). The Energy model reproduces 289,997.7 of 290,056.5 kt CO2eq, or 99.98% of the sector. The IPPU model covers 15 process-emission branches: 22,088.3 of 25,789.9 kt, or 85.6%. Earlier inventory submissions are used only to assess recalculations; that assessment and the comparison of production data with national statistics are given in the supplement.

**Table 1. Model boundary and base year 2024, kt CO2eq (AR5 GWP100).**

| Category | Content | Inventory | Model |
|---|---|---:|---:|
| **Energy** | | | |
| 1.A.1.a | power plants and heat production | 141,672.5 | 141,672.3 |
| 1.A, other | other energy industries, industry, transport, buildings and other sectors | 109,132.4 | 109,080.9 |
| 1.B | fugitive emissions from coal, oil and gas production and handling | 39,251.6 | 39,244.5 |
| **Energy, total** | | **290,056.5** | **289,997.7** |
| **IPPU** | | | |
| 2.A | mineral industry: clinker, lime, glass, other process uses of carbonates | 9,225.0 | 9,225.0 |
| 2.B | chemical industry: ammonia, nitric acid, calcium carbide | 665.7 | 665.7 |
| 2.C | metal industry: pig iron, steel, sinter, pellets, ferroalloys, aluminium, zinc | 12,269.5 | 12,197.6 |
| 2.D, 2.F, 2.G | non-energy products from fuels, F-gases, other product use | 3,629.7 | not included |
| **IPPU, total** | | **25,789.9** | **22,088.3** |

Source: CRT 2026 (Republic of Kazakhstan, 2026a); authors' calculations. Within 2.C, the model leaves out lead, CH4 from sinter and PFCs from aluminium (71.8 kt together). Sums may differ in the last digit because of rounding.

## 2.2. Boundary between Energy and IPPU

We do not draw a boundary of our own but keep that of the inventory. Energy includes fuel combustion (1.A), also in industrial furnaces and boilers, and fugitive emissions (1.B). IPPU includes the emissions of the processes themselves: decomposition of carbonates, use of carbon as a reductant, and chemical reactions. A cement plant therefore appears in both models: its fuel in 1.A.2 and the CO2 from limestone in 2.A.1.

For the flows that could enter both sectors, NID 2026 states the following.

- **Coke** in ferrous and non-ferrous metallurgy is counted in IPPU and excluded from Energy (p. 81). Emissions from producing the coke itself are counted in Energy, in 1.A.1.c (p. 222).
- **Blast-furnace gas, coke-oven gas and coke breeze** for sinter are counted only in IPPU, in 2.C.1.d (p. 230).
- **Natural gas for ammonia**, meaning all gas consumed by the plant, is counted in 2.B.1 and subtracted from 1.A.2.c (p. 210).
- **Natural gas for pellets** is counted in 2.C.1.e and excluded from Energy. However, the category from which it is subtracted is named in three ways: 1.A.2.g (p. 81), 1.A.2.a and 1.A.1 (both p. 233).

According to the inventory description, then, there is no double counting between the two models in the base year. For pellets this is stated, but the discrepancy in the NID text leaves it not fully confirmed; the amount concerned is 363.8 kt, or 1.6% of the IPPU boundary. The last three items also show that the "process" emissions of the inventory include some fuel combustion: the sinter, ammonia and pellet branches are not process chemistry alone.

A shared boundary does not make the sectors independent. The models do not describe the links between them: the additional demand for electricity and hydrogen if metallurgy is transformed, and the lower emissions from coke making and coal mining if less coke is used. For this reason, and because coverage differs, the results of the two sectors are shown side by side and are not summed.

## 2.5. IPPU model and scenarios

Each of the 15 branches describes one gas from one process. The largest are pig iron (25.4% of the boundary), cement clinker (20.2%), other process uses of carbonates (17.7%) and CO2 from ferroalloys (17.0%); the full list is in the supplement. F-gases are not included: they are released mainly from equipment in use and require a model of the equipment stock rather than of production (IPCC, 2006, Vol. 3, Ch. 7).

The emissions of a branch in year t equal its 2024 emissions multiplied by a production index and by a remaining-emissions factor f(t). A factor of 0.85, for example, means that emissions per unit of output are 15% lower than in 2024. Factors change linearly between 2024, 2030 and 2050. In the main scenarios the production index equals one.

**Table 2 (IPPU part). IPPU scenarios: remaining-emissions factors, 2030 / 2050 (2024 = 1).**

| Process group | Baseline | Moderate | Ambitious |
|---|---:|---:|---:|
| Clinker, lime, glass (2.A.1–2.A.3) | 1.00 / 1.00 | 0.85 / 0.60 | 0.70 / 0.30 |
| Other process uses of carbonates (2.A.4) | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| Metal industry (2.C) | 1.00 / 1.00 | 0.90 / 0.65 | 0.75 / 0.35 |
| Chemical industry (2.B) | 1.00 / 1.00 | 0.90 / 0.65 | 0.70 / 0.30 |

Source: author assumptions; `data/metadata/leap_scenario_parameters_crt2026.csv`.

The factors are author assumptions about the depth of reduction, not technological potentials, official targets or the result of cost optimisation. They represent portfolios of known measures: clinker substitution and CO2 capture in the mineral industry; use of scrap, low-carbon reduction and capture in metallurgy; N2O abatement and process change in the chemical industry. The factors are compared with the literature in the supplement.

No reduction is assumed for category 2.A.4. Almost all of it (97.3%) is the use of limestone and dolomite (2.A.4.d), which the inventory defines as a residual: domestic sales less known consumption in other production (Republic of Kazakhstan, 2026b, pp. 203–204). The final consumers are not identified, so no specific measure can be assigned to them.

## 2.6. Production growth

In the main IPPU scenarios production stays at the 2024 level. This isolates the effect of the factors, but it makes the scenarios incomparable with the Energy model, in which industry grows. The three IPPU scenarios were therefore calculated again with the growth used in Energy, separately for low and high demand; the factors were not changed. The main scenarios are retained.

**Table 3 (IPPU part). Production growth assumptions in IPPU (2024 = 1).**

| Calculation | 2030, high | 2030, low | 2050, high | 2050, low |
|---|---:|---:|---:|---:|
| Main scenarios | 1.000 | 1.000 | 1.000 | 1.000 |
| Common-growth calculation | 1.281 | 1.175 | 2.150 | 1.648 |

Source: `data/metadata/leap_energy_scenario_parameters.csv`; `data/processed/leap_ippu_common_growth_summary_2024_2050_crt2026.csv`.

The common-growth index is taken from the Energy model (Section 2.4), where it is derived from the GDP forecast and describes the energy use of the producing sectors. It corresponds to an average of 1.9% per year under low demand and 3.0% under high demand. Applying it to the physical output of all 15 branches is an author assumption. For comparison, in 2012–2024 the physical output of the branches with data grew by 2.2% per year on average, but the rates of individual industries differed widely (supplement). For 2.A.4 the index is applied to the emissions themselves, because no comparable output indicator exists.

The common-growth calculation thus shows what happens to process emissions if output grows together with energy use; it is not a forecast of steel, cement or ammonia production. Variants with other growth rates are considered in the sensitivity analysis (supplement).

## 2.7. Comparison with the Strategy and with other countries

**Reference levels of the Strategy.** The model ends in 2050 and does not show whether carbon neutrality is reached in 2060; the scenario lines are not extended to that year. The link to the 2060 goal is provided by the intermediate levels of the Strategy on Achieving Carbon Neutrality (President of the Republic of Kazakhstan, 2023, Table 2). The main reference is emissions of all sectors excluding land use (LULUCF): 344.7 Mt CO2eq in 2030, 238.3 Mt in 2040 and 135.8 Mt in 2050. The models do not include removals, so this indicator is closer to them in coverage. The net levels, including removals, are given alongside: 324.4, 209.9 and 95.4 Mt.

The comparison follows three rules.

1. Energy alone is compared with the reference level for all sectors. If Energy alone is above it, the scenario is incompatible with that level. If it is below, no conclusion about compliance can be drawn, because the other sectors are not included.
2. The difference is not interpreted as an exact gap. The Strategy rests on an earlier inventory: it gives Energy emissions of 316.92 Mt in 1990 (Table 1), against 324.2 Mt in CRT 2026. The Strategy itself calls the 2040 and 2050 levels indicative.
3. Implementation of the nationally determined contribution (NDC) is not assessed: the models do not cover the whole economy.

**Six countries.** Kazakhstan is compared with Poland and South Africa (coal-based power systems with transition plans), Russia and Azerbaijan (commodity exporters), and Uzbekistan and Kyrgyzstan (neighbouring countries). The authors chose the countries by these features; they are not a statistical sample. Power sector indicators are taken from the Ember dataset (2026), and emissions per person and the energy intensity of GDP from the Our World in Data datasets (2026a, 2026b). They do not equal the totals of national inventories. Targets and plans are taken from the official documents of the countries.

The comparison is descriptive: countries are not ranked and compliance with commitments is not assessed. Targets are set in different forms, with different base years and different treatment of removals, so their percentages are not compared directly. Coal plans are compared by the change within each series, because some countries plan generation and others capacity. For Kazakhstan, this comparison uses the model scenarios, not an official forecast.

## 2.8. How the calculations were performed

The calculations for the two sectors were performed differently, and we describe them separately.

**IPPU, main scenarios.** The model is implemented in LEAP 2027.1.0.2 (Heaps, 2022): each branch is represented by the variable `Non Energy Effect Loading`, and the scenarios by the expression `Interp(2024, base, 2030, base × f2030, 2050, base × f2050)`. The same expressions were calculated in Python. The totals of the three scenarios for 2024, 2030 and 2050 differ between LEAP and Python by no more than 0.001%. The CRT 2026 values and the expressions are written to the LEAP import workbook, which is kept in the repository.

**IPPU with common growth.** The calculation was performed in Python; these variants were not entered in LEAP. With an index of one, it reproduces the main scenarios.

**Energy.** All seven scenarios under two demand variants were calculated twice: in Python with the formulas of the model and in LEAP 2027.1.0.2, where demand, electricity and heat production, networks and fugitive emissions were built. The totals for 2024, 2030, 2040 and 2050 differ by no more than 0.023%. The tables and figures give the Python results. The reconciliation confirms that the calculation is correct, not the assumptions themselves: the two calculations share their input data. The shares of plants in generation and the fugitive emissions from coal mining, which depend on coal use, were entered in LEAP as ready series from the Python calculation. In both cases CO2eq is calculated from the masses of gases with AR5 GWPs.

**Only in Python** were the sensitivity analysis (Section 3.9), the gap to the Strategy reference level (Section 3.8) and the country comparison carried out.

Neither model contains random variables or optimisation: the same parameters always give the same result. The parameters, scripts and results are kept in the project repository.

## References for this section

Entry keys in [references.bib](../references.bib): `kazakhstan2026crt`, `kazakhstan2026nid`, `myhre2013anthropogenic`, `unfccc2019decision18cma1`, `ipcc2006guidelines`, `kazakhstan2023strategy2060`, `heaps2022leap`, `ember2026yearly`, `owid2026co2`, `owid2026energy`.
