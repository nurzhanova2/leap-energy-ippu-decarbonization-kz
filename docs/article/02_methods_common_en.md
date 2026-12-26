# Data and methods: common part

Русская версия: [02_methods_common.md](02_methods_common.md).

> Source text for [article_full_en.md](../article_full_en.md); the full text is assembled by `scripts/build_article_full.py`. Edit here, not in the assembled file.

## 2.1. Inventory and base year

Both models are built on one source, Kazakhstan's greenhouse gas inventory submitted to the UNFCCC in 2026. We use the Common Reporting Tables for 1990–2024 (CRT 2026; Republic of Kazakhstan, 2026a) and the National Inventory Document (NID 2026; Republic of Kazakhstan, 2026b). The base year is 2024, the latest inventory year.

All totals are in CO2eq with 100-year global warming potentials (GWP100) from the IPCC Fifth Assessment Report (AR5): CO2 = 1, CH4 = 28, N2O = 265 (Myhre et al., 2013, Table 8.7). The same GWPs are prescribed for reporting by Parties (UNFCCC, 2019, annex, para. 37).

The coverage of the sectors differs (Table 1). The Energy model reproduces 289,997.8 of 290,056.5 kt CO2eq, or 99.98% of the sector. The IPPU model covers 15 process-emission branches: 22,088.3 of 25,789.9 kt, or 85.6%. Inventory recalculations and the comparison with national statistics are described in the supplement (Sections S7 and S8).

**Table 1. Model boundary and base year 2024, kt CO2eq (AR5 GWP100).**

| Category | Content | Inventory | Model |
|---|---|---:|---:|
| **Energy** | | | |
| 1.A.1.a | power plants and heat production | 141,672.5 | 141,672.4 |
| 1.A, other | other energy industries, industry, transport, buildings and other sectors | 109,132.4 | 109,080.9 |
| 1.B | fugitive emissions from coal, oil and gas production and handling | 39,251.6 | 39,244.5 |
| **Energy, total** | | **290,056.5** | **289,997.8** |
| **IPPU** | | | |
| 2.A | mineral industry: clinker, lime, glass, other process uses of carbonates | 9,225.0 | 9,225.0 |
| 2.B | chemical industry: ammonia, nitric acid, calcium carbide | 665.7 | 665.7 |
| 2.C | metal industry: pig iron, steel, sinter, pellets, ferroalloys, aluminium, zinc | 12,269.5 | 12,197.6 |
| 2.D, 2.F, 2.G | non-energy products from fuels, F-gases, other product use | 3,629.7 | not included |
| **IPPU, total** | | **25,789.9** | **22,088.3** |

Source: CRT 2026 (Republic of Kazakhstan, 2026a); authors' calculations. Within 2.C, the model leaves out lead, CH4 from sinter and PFCs from aluminium (71.8 kt together). Sums may differ in the last digit because of rounding.

## 2.2. Boundary between Energy and IPPU

We do not draw a boundary of our own but keep that of the inventory. Energy includes fuel combustion (1.A), also in industrial furnaces and boilers, and fugitive emissions (1.B). IPPU includes the emissions of the processes themselves: decomposition of carbonates, use of carbon as a reductant, and chemical reactions. A cement plant therefore appears in both models: its fuel in 1.A.2 and the CO2 from limestone in 2.A.1.

The flows that could enter both sectors are metallurgical coke, blast furnace and coke oven gas for sinter, and natural gas for ammonia and pellets. According to NID 2026, they are counted only in IPPU (Republic of Kazakhstan, 2026b, pp. 81, 210, 230, 233; details in Section S1 of the supplement). There is thus no double counting between the two models in the base year. For pellets (363.8 kt, 1.6% of the IPPU boundary) this is not fully confirmed because of discrepancies in the NID text.

The models do not describe the links between the sectors (Section 4.4), so the results are shown side by side and not added up; the exception is the approximate sum under equal growth in Section 3.7.

## 2.5. IPPU model and scenarios

Each of the 15 branches describes one gas from one process. The largest are pig iron (25.4% of the boundary), cement clinker (20.2%), other process uses of carbonates (17.7%) and CO2 from ferroalloys (17.0%); the full list is in Table S1. F-gases are not included: they are released mainly from equipment in use and require a model of the equipment stock rather than of production (IPCC, 2006, Vol. 3, Ch. 7).

The emissions of a branch in year t equal its 2024 emissions multiplied by a production index and by a remaining-emissions factor f(t):

$$E_{i}(t) = E_{i}(2024) \cdot A_{i}(t) \cdot f_{i}(t)$$

Here i is the branch and A the production index (2024 = 1). Factors change linearly between 2024, 2030 and 2050; their values are given in Table 2.

The factors are author assumptions about the depth of reduction, not technological potentials, official targets or the result of cost optimisation. They represent portfolios of known measures: clinker substitution and CO2 capture in the mineral industry; low-carbon reduction, capture and, in part, scrap in metallurgy; N2O abatement and process change in the chemical industry. Section S4 of the supplement compares them with the literature.

No reduction is assumed for category 2.A.4. Almost all of it (97.3%) is the use of limestone and dolomite, which the inventory defines as a residual: domestic sales less known consumption in other production (Republic of Kazakhstan, 2026b, pp. 203–204). The final consumers are not identified, so no specific measure can be assigned to them.

## 2.6. Production growth in IPPU

In the main IPPU scenarios production stays at the 2024 level. This isolates the effect of the factors, but it makes the scenarios incomparable with the Energy model, in which industry grows. The three scenarios were therefore calculated again with the growth used in Energy, separately for low and high demand; the factors were not changed.

The common-growth index is taken from the Energy model (Table 3), where it is derived from the GDP forecast and describes the energy use of the producing sectors. It corresponds to an average of 1.9% per year under low demand and 3.0% under high demand. Applying it to the physical output of all 15 branches (for 2.A.4, to the emissions themselves) is an author assumption. In 2012–2024 the output of the branches with data grew by 2.2% per year on average (Table S7).

## 2.7. Comparison with the Strategy, check of the targets and country comparison

**Reference levels of the Strategy.** The model ends in 2050 and does not show whether carbon neutrality is reached in 2060. The scenarios are linked to the 2060 goal by the intermediate levels of the Strategy on Achieving Carbon Neutrality (President of the Republic of Kazakhstan, 2023, Table 2). The main reference is emissions of all sectors excluding land use: 344.7 Mt CO2eq in 2030, 238.3 Mt in 2040 and 135.8 Mt in 2050. The net levels, including removals, are 324.4, 209.9 and 95.4 Mt.

The comparison follows two rules.

1. Energy alone is compared with the reference level for all sectors. If Energy alone is above it, the scenario is incompatible with that level. If it is below, no conclusion about compliance can be drawn, because the other sectors are not included.
2. The difference is not interpreted as an exact gap. The Strategy rests on an earlier inventory: it gives Energy emissions of 316.92 Mt in 1990 (Table 1 of the Strategy), against 324.2 Mt in CRT 2026.

**What counts as a target.** A target is a date and a number in an official document that concern the energy, technology or emissions of a named source and show how deep the change is.

- Conditional targets are counted, but the result without them is given alongside. There are two: methane (with international support) and the exit from coal ("where such technologies are available").
- Targets and limits for the whole economy (the NDC, the Strategy, the energy intensity of GDP, the limit of the emissions trading system) name no source and are not in the classes.
- CO2 capture at all operating thermal plants by 2050 (President of the Republic of Kazakhstan, 2024, Section 3.4) is stated "taking into account" technical and economic possibility and without a capture rate. It is a measure, not a target; its effect is shown separately.

**Coverage and sufficiency.** Each Energy branch has a class: A, a numerical target of its own to 2050; B, a target to 2035; C, a source touched indirectly; D, no target found; E, a source not named separately. Heat is in class C; readings that count all heat, or only the heat for buildings and industry, are also shown. The shares are weighted by emissions, as in Nascimento et al. (2022, p. 165). All targets are then met at the same time: added to Official plans are methane −42% by 2035 and, by 2050, energy use of buildings −20% per person, energy intensity of industry −40% and an exit from 80% of coal-fired output (Section S16 of the supplement). Unlike work on whether policy is enough to fulfil pledges (Fransen et al., 2023, p. 752), we check whether the targets themselves would be enough.

**Six countries.** Kazakhstan is compared with Poland and South Africa (coal-based power systems with transition plans), Russia and Azerbaijan (commodity exporters), and Uzbekistan and Kyrgyzstan (neighbouring countries). Power sector indicators are taken from the Ember (2026) dataset, and emissions per person and the energy intensity of GDP from the Our World in Data (2026a, 2026b) datasets; they do not equal the totals of national inventories. Targets and plans are taken from official documents.

Coal plans are compared by the change within each series: some countries plan generation, others capacity.

## 2.8. How the calculations were performed

**Energy.** All 14 scenario variants were calculated in LEAP 2027.1.0.2 (Heaps, 2022) and in Python with the same structure. The totals for 2024, 2030, 2040 and 2050 differ by no more than 0.027%, and individual process-level rows by up to 0.101%. The generation shares of plants and the methane from coal mining were entered into LEAP as ready-made series from the Python calculation; the program computes the rest itself.

**IPPU.** The three main scenarios were calculated in LEAP 2027.1.0.2 and in Python; the totals differ by no more than 0.001%. The variants with common growth were calculated only in Python.

**Only in Python** were the check of the targets (Section 3.7), the gap to the Strategy reference level (Section 3.8), the sensitivity analysis (Section 3.9) and the country comparison also carried out.

The tables and figures give the Python results. A reconciliation with LEAP tests only the arithmetic, not the assumptions.
