# Structure of the joint article

Русская версия: [article_structure.md](article_structure.md).

> **Status (26 December 2026).** The article has been assembled: [manuscript](article_full_en.md), [supplement](article_full_supplement_en.md). Below is the original plan of 23 December; its table and figure numbers and branch letters are the initial ones.

**How the manuscript differs from the plan**

- The main result is now Section 3.7: coverage, sufficiency and compatibility of the official targets. Sections 3.8 (what is missing to reach the reference level) and 3.9 (robustness of the conclusions) were added; the country comparison, with industrial processes, became Section 3.10.
- The Energy numbers in the plan below are the earlier ones; the current ones are in the manuscript.
- The main text has 10 tables: 1 boundary, 2 scenarios, 3 growth, 4 Energy, 5 IPPU, 6 reference levels of the Strategy, 7 targets by source, 8 gap, 9 robustness, 10 IPPU of the countries. The targets of the countries are in Table S35.
- The main text has 11 figures: 1 past emissions, 2 Energy scenarios, 3 from the Baseline to Combined, 4 avoided IPPU emissions, 5 IPPU with growth, 6 targets by source, 7 all targets together, 8 removal of groups, 9 sensitivity, 10 coal plans, 11 IPPU of the countries.
- Supplement: Sections S1–S17, Tables S1–S40, Figures S1–S7.

## In brief

- The article is built around one question: are the official plans enough, and which measures give the largest reduction. Energy becomes the main part, IPPU the second, and the country comparison gives context for the conclusions about plans.
- The detailed IPPU data harmonisation (inventory recalculations, comparison with BNS, 2.A.4) moves to the supplement. Its conclusions stay in the main text.
- The scenarios of the two sectors are shown side by side and are not added up. To make them comparable, a separate calculation was made: IPPU under the same industrial growth as in Energy.
- The proposal has 9 figures and 9 tables in the main text; the rest goes to the supplement.

## 1. Main message and question

### Main message

Kazakhstan's official plans slow the growth of Energy sector emissions but do not stop it. In the official plans scenario they rise from 290.0 Mt CO2eq in 2024 to 458.7 Mt (high demand) or 381.0 Mt (low demand) in 2050. Among the individual groups of measures, low-carbon power gives the largest reduction. Even all the measures considered together leave 296.8 or 244.2 Mt. Industrial process emissions need measures of their own: decarbonising the energy supply does not remove them.

### Research question

**Recommended wording:** which groups of measures reduce Kazakhstan's energy and industrial process emissions the most by 2050, and are the official plans enough to reach a pathway towards carbon neutrality by 2060?

The [research design](../research_design_en.md) asks which measures **and in what order**. The calculation does not give an order of implementation: the model has no costs, capacities or construction times. It shows only the size of an effect and the year in which it appears. The words "in what order" are therefore better removed.

Sub-questions:

1. How did the emissions of the two sectors change in 1990–2024, and how much do they depend on the inventory version?
2. How do Energy sector emissions change to 2050 without new measures and if the official plans are carried out?
3. What reduction does each group of measures give on its own and all together?
4. How do IPPU process emissions change under different depths of reduction and different production growth?
5. How does Kazakhstan differ from six countries in its coal plans and in industrial processes?

### How a calculation to 2050 relates to the 2060 goal

The model ends in 2050 and does not show whether neutrality is reached in 2060. The lines must not be extended to 2060. The link is provided by the Strategy itself, which gives reference levels for intermediate years.

| Year | Strategy: emissions of all sectors excluding land use, Mt (K015–K018) | Strategy: net of removals, Mt (K003–K006) | Energy, Official plans, high / low demand, Mt | Energy, Combined, high / low demand, Mt |
|---|---:|---:|---:|---:|
| 2030 | 344.7 | 324.4 | 339.8 / 317.3 | 312.8 / 291.5 |
| 2040 | 238.3 | 209.9 | 393.5 / 344.8 | 309.5 / 270.4 |
| 2050 | 135.8 | 95.4 | 458.7 / 381.0 | 296.8 / 244.2 |
| 2060 | 45.2 | 0.0 | not calculated | not calculated |

Source: `data/metadata/energy_scenario_levers_kz.csv`; `data/processed/leap_energy_scenario_summary_2024_2050_crt2026.csv`.

**The main reference level is emissions excluding land use (135.8 Mt in 2050).** The model calculates emissions without removals, so this comparison is closer in coverage. The [country comparison](country_comparison_en.md) currently uses only the net target of 95.4 Mt; the article should add the other one.

What can be stated: in 2040 and 2050 the Energy sector alone is above the Strategy's reference level for all sectors together in every scenario considered.

What cannot be stated:

- that Kazakhstan will or will not reach neutrality in 2060;
- that the 2030 NDC is or is not being met: the model does not cover the whole economy;
- that the difference is an exact "gap": the Strategy is built on an earlier inventory (Energy in 1990 — 316.92 Mt, K020; in CRT 2026 — 324.2 Mt), and its values for 2040 and 2050 are indicative;
- that a deeper reduction is impossible: the scenarios do not exhaust all measures.

## 2. Sections of the article

The target length of the main text is 8,000–9,000 words without references (a suggestion of the author of this structure; no journal has been chosen). The current IPPU-only manuscript, including references, has about 12,400 words.

| Section | Content | Source of material | What to do |
|---|---|---|---|
| Abstract | question, method, 4–5 main numbers | all results | write anew, last |
| **1. Introduction** | | | |
| 1.1 Context | emissions of the two sectors, the 2060 goal | manuscript, Sect. 1; `energy_scenario_levers_kz.csv` | rewrite |
| 1.2 What is known | energy system models of Kazakhstan; studies of IPPU | manuscript, Sect. 1; `literature_review_en.md` | shorten: the IAM review to one paragraph; add literature on energy and the transition away from coal |
| 1.3 Gap, question, contribution | how the article differs from Zhakiyev et al. (2023) and Khamzina et al. (2026) | manuscript, Sect. 1; Section 1 of this file | write anew |
| **2. Data and methods** | | | |
| 2.1 Inventory and base year | CRT 2026, 2024, AR5 GWP | manuscript, 2.1 and 2.4; `leap_energy_model_structure_en.md` | merge and shorten |
| 2.2 Sector boundary | what is in 1.A, 1.B and IPPU; is there double counting | manuscript, 2.3; `energy_methodology_review_en.md` | write anew |
| 2.3 Energy model | demand, transformation, fugitive emissions | `leap_energy_scenarios_2024_2050_en.md`; `leap_energy_model_structure_en.md` | write anew from the protocol |
| 2.4 Energy scenarios | 7 scenarios, 2 demand variants, their basis | `leap_energy_scenarios_2024_2050_en.md` | write anew; parameters go to the supplement |
| 2.5 IPPU model and scenarios | 15 branches, 3 scenarios, factors | manuscript, 2.3, 2.5–2.8 | shorten; 2.7, 2.8 and part of 2.9 go to the supplement |
| 2.6 Common production growth | IPPU under the industrial growth of the Energy part | Section 3 of this file; manuscript, 2.9 | the calculation is ready; write the text |
| 2.7 Comparison with the Strategy and countries | reference levels, indicators, rules | Section 1 of this file; `country_comparison_en.md` | write anew |
| 2.8 How the calculation was done | what was done in LEAP and what in Python | manuscript, 2.5; Energy protocol | write anew, separately for each sector |
| **3. Results** | | | |
| 3.1 Emissions in 1990–2024 | two sectors; effect of recalculations | manuscript, 3.1–3.3; `unfccc_energy_emissions_1990_2024_crt2026.csv` | shorten IPPU to 2–3 paragraphs; write Energy anew |
| 3.2 Energy: baseline and official plans | why emissions grow | Energy protocol | write anew |
| 3.3 Energy: contribution of groups of measures | gas, low-carbon power, efficiency, methane | Energy protocol | write anew |
| 3.4 Energy: combined scenario | what remains by 2050; the role of heat | Energy protocol; `leap_energy_scenario_by_sector_2024_2050_crt2026.csv` | write anew |
| 3.5 IPPU | three scenarios; the same under common growth | manuscript, 3.5–3.6 | shorten; add the new calculation |
| 3.6 Comparison with the Strategy's reference levels | the table of Section 1 | `energy_scenario_levers_kz.csv` | write anew |
| 3.7 Kazakhstan and six countries | current position, targets, coal plans, industrial processes | `country_comparison_en.md` | shorten; indicator tables go to the supplement |
| 3.8 What is missing to reach the 2050 reference level | back-calculation beyond Combined; not a scenario | `energy_gap_to_strategy_2040_2050_crt2026.csv` | draft ready: `article/06_gap_en.md` |
| 3.9 Robustness of the Energy conclusions | which conclusions hold under other assumptions | `energy_scenario_sensitivity_2030_2050_crt2026.csv` | draft ready: `article/07_sensitivity_en.md` |
| **4. Discussion** | | | |
| 4.1 Are the official plans enough | demand growth offsets the effect | 3.2, 3.6, 3.7 | write anew |
| 4.2 Which measures matter most | size and timing of effects; heat as the remainder | 3.3, 3.4 | write anew |
| 4.3 Why IPPU needs its own measures | factors versus growth; literature | manuscript, 4.4–4.5 | shorten |
| 4.4 Links between the sectors | electricity and hydrogen for metallurgy, coke, CCS | Section 3 of this file | write anew |
| 4.5 Inventory uncertainty | recalculations, 2.A.4.d, boundaries | manuscript, 4.1–4.3 | shorten to 1–2 paragraphs |
| 4.6 Limitations | no costs, capacities or technologies; author assumptions | manuscript, 4.7; both protocols | merge |
| **5. Conclusions** | answers to the five sub-questions | Sections 3–4 | write anew |
| Supplement | IPPU data harmonisation, factors, parameters, country indicators | manuscript, 2.2, 2.7–2.9, 3.2–3.4, 3.6 | move almost unchanged |

Already written and checked: all IPPU material, the Energy protocol and the country comparison text. There is no article text on Energy yet.

Two documents are partly out of date:

- `scenario_rationale_en.md` applies the mineral-group factors to all carbonates in its table of definitions and calls the 2024 base an approximation from 2023. The article follows Table 3 of the manuscript: CRT 2026 base, factor 1.00 for 2.A.4.
- The manuscript contains the words "journal version", "archived conference version" and "archive"; they should be replaced with "CRT 2026 base" and "CRT 2025 base".

## 3. How to combine the IPPU and Energy scenarios

### What the documents show

**Boundary and double counting in the base year.** Both models are taken from one inventory (CRT 2026, 2024, AR5 GWP), and the boundary between them is the one used in the inventory.

| Flow | Where it is counted | Source |
|---|---|---|
| Coke as a reducing agent | IPPU only | NID 2026, p. 81 |
| Blast furnace and coke oven gas, coke breeze for sinter | IPPU only (2.C.1.d) | NID 2026, p. 230 |
| Coke production | Energy (1.A.1.c) | NID 2026, p. 222 |
| Natural gas for ammonia | IPPU (2.B.1), subtracted from 1.A.2.c | NID 2026, p. 210 |
| Natural gas for pellets | IPPU (2.C.1.e); the NID is inconsistent about which Energy category it is subtracted from | NID 2026, pp. 81, 233 |
| Fuel combustion in cement and other industries | Energy (1.A.2) | manuscript, 2.3 |

Pages are given according to the [review of inventory methods](energy_methodology_review_en.md). Conclusion: according to the documents there is no double counting in the base year; for pellet gas this is not fully confirmed. Within IPPU, a possible overlap of 2.A.4.d with lime remains.

**Coverage differs.** Energy is reproduced almost completely: 289,997.7 of 290,056.5 kt. IPPU is covered at 85.6%: 22,088.3 of 25,789.9 kt. The 3,701.5 kt outside the IPPU model are mostly F-gases.

**Production growth is inconsistent — this is the main problem.**

| Assumption | 2050 index (2024 = 1) | Average per year |
|---|---:|---:|
| IPPU, main scenarios | 1.000 | 0% |
| IPPU, sensitivity analysis: 1.5% per year | 1.473 | 1.5% |
| Energy, industry, low demand | 1.648 | 1.9% |
| Energy, industry, high demand | 2.150 | 3.0% |

Source: `leap_ippu_sensitivity_growth_rates_crt2026.csv`, `leap_energy_scenario_parameters.csv`; the average rates for Energy are calculated from the indices. In one article, steel and cement would have growing fuel use and constant process emissions at the same time. Both Energy variants are above the growth range that the manuscript calls plausible (up to 1.5% per year). The historical growth of physical output — 2.2% per year in 2012–2024 — lies between them.

**Links that neither model contains:**

- a shift of metallurgy to hydrogen, electric furnaces or CO2 capture would raise energy demand; the Energy scenarios do not include this demand;
- lower coke use would reduce emissions from coke production (1.A.1.c) and fugitive emissions from coal mining; this is not included;
- "efficiency" appears in both parts but refers to different emissions: fuel combustion in Energy and processes in IPPU. There is no double counting, but these may be the same projects.

### Recommended option: side by side, under common growth, without a sum

1. **Leave the three IPPU scenarios of the manuscript unchanged.** They remain a calculation at constant production.
2. **Use a separate IPPU calculation under common growth** (done on 23 December 2026, [protocol](leap_scenarios_2023_2050_en.md#common-growth-with-energy)). The activity of all 15 branches is multiplied by the yearly industry index of the Energy model, separately for high and low demand; the Baseline, Moderate and Ambitious factors stay the same. This gives 6 series in a separate file.
3. **Match scenarios by meaning instead of listing all pairs.**

| Energy | IPPU under the same demand variant | Purpose |
|---|---|---|
| Baseline | Baseline | development without new measures |
| Official plans | no separate counterpart; show Baseline alongside | no official factors for IPPU were found in the collected documents |
| Coal to gas, Low-carbon power, Efficiency, Methane | not matched | these are Energy measures |
| Combined | Moderate and Ambitious as a range | deep reduction in both sectors |

4. **Show them in two panels with different scales.** Do not give a joint total: the sectors have different coverage, the links between them are not calculated, and other sectors are not included.

Results for 2050, kt CO2eq (`leap_ippu_common_growth_summary_2024_2050_crt2026.csv`):

| IPPU factors | No growth (in the manuscript) | Low demand (×1.648) | High demand (×2.150) |
|---|---:|---:|---:|
| Baseline | 22,088 | 36,403 | 47,499 |
| Moderate | 15,463 | 25,484 | 33,252 |
| Ambitious | 9,979 | 16,445 | 21,458 |

The IPPU conclusion becomes more cautious: Moderate does not keep emissions at the 2024 level under either demand variant, and under high demand even Ambitious leaves process emissions almost at the 2024 level. Limitation: one index for all industries is a simplification of the Energy model. It describes the growth of energy use; for physical output it is an author assumption.

### Main alternative: two independent blocks

Leave both parts as they are, state the different growth openly and show IPPU growth only through the existing sensitivity analysis. But the reader cannot compare the sectors under the same conditions, and a reviewer is likely to ask why industry both grows and does not grow in one article.

## 4. Figures and tables

Files and current numbers do not change until the article is assembled. The letter S marks the supplement.

### Figures

| Old number | Content | New number | Where | What is needed |
|---|---|---|---|---|
| none | Energy and IPPU emissions, 1990–2024 | 1 | main text | build; agree the chart type with the user |
| 8 | Energy: 7 scenarios, 2030 and 2050 | 2 | main text | ready |
| 9 | from Baseline to Combined by sector, 2050 | 3 | main text | ready |
| 5 | IPPU: avoided emissions by group | 4 | main text | bring to the common palette |
| none | IPPU under common growth | 5 | main text | the calculation is ready; build |
| 10 | coal share and emissions per kWh, 2000 and 2025 | 6 | main text | ready |
| 11 | coal in country plans | 7 | main text | ready |
| 14 | Energy: what is left when groups are removed beyond Combined, 2050 | 8 | main text | ready |
| 15 | Energy: effect of single assumptions, 2050 | 9 | main text | ready |
| 16 | IPPU per person and structure, seven countries | 10 (temporary number) | main text | ready |
| 1 | total IPPU emissions | S1 | supplement | replaced in the text by the new Figure 1 |
| 2 | IPPU composition by category | S2 | supplement | unchanged |
| 3 | recalculation CRT 2025 → CRT 2026 | S3 | supplement | unchanged |
| 4 | IPPU pathways | S4 | supplement | the legend covers the Baseline line |
| 6 | IPPU: growth and factors | S5 | supplement | the note is cut off on the right; remove "stage 2" |
| 7 | IPPU: effect of assumptions | S6 | supplement | unchanged |

### Tables

| Old number | Content | New number | Where |
|---|---|---|---|
| manuscript 1 (shortened) and the Energy base year | boundary and base year of the two sectors | 1 | main text |
| manuscript 3 and the list of Energy scenarios | definitions of the 7 + 3 scenarios | 2 | main text |
| part of manuscript 6 and the demand variants | growth assumptions | 3 | main text |
| "Results" of the Energy protocol | emissions in 7 scenarios | 4 | main text |
| manuscript 12 and the calculation under common growth | IPPU scenarios without growth and under common growth | 5 | main text |
| Section 1 of this file | the Strategy's reference levels and Energy | 6 | main text |
| emission targets of the country comparison | targets of seven countries | 7 | main text |
| none | conditions under which Energy falls to the 2050 reference level | 8 | main text |
| none | which conclusions hold under other assumptions | 9 | main text |
| manuscript 1 (in full) | 15 IPPU branches | S1 | supplement |
| 2 | two base levels | S2 | supplement |
| 4 | composition of 2.A.4 | S3 | supplement |
| 5 | literature-based factors | S4 | supplement |
| 6 (in full) | IPPU growth variants | S5 | supplement |
| 7 | forecast industries and branches | S6 | supplement |
| 8 | growth by branch, 2012–2024 | S7 | supplement |
| 9 | three reporting cycles | S8 | supplement |
| 10 | recalculations by subcategory | S9 | supplement |
| 11 | comparability with BNS | S10 | supplement |
| 13 | scenarios on two bases | S11 | supplement |
| 14 | factors and growth variants | S12 | supplement |
| 15 | ranges from growth and from factors | S13 | supplement |
| Energy protocol | parameters of the official plans | S14 | supplement |
| Energy protocol | difference from the baseline and cumulative difference | S15 | supplement |
| Energy protocol | combined scenario by sector group | S16 | supplement |
| country comparison | indicators today | S17 | supplement |
| country comparison | changes over 2000–2025 | S18 | supplement |
| country comparison | coal plans and Kazakhstan's scenarios | S19 | supplement |
| Section 3.8 | conditions for the reference level, full table | S20 | supplement |
| Section 3.9 | Energy assumptions, ranges and effects | S21 | supplement |
| Section 3.7 | IPPU in seven countries | 10 (temporary number) | main text |
| Section 3.7 | sources of IPPU data by country | S22 | supplement |
| Section 3.7 | IPPU of the countries by category | S23 | supplement |
| Section 3.7 | boundary between fuel and processes | S24 | supplement |
| Section 3.7 | industry in the plans of the countries | S25 | supplement |

## 5. Title options

1. **Recommended.** *Are official plans enough? Energy and industrial process emission scenarios for Kazakhstan to 2050 on the way to carbon neutrality* / «Достаточно ли официальных планов? Сценарии выбросов энергетики и промышленных процессов Казахстана до 2050 г. на пути к углеродной нейтральности»
2. *Decarbonisation pathways for energy and industrial processes in Kazakhstan to 2050: scenarios and a comparison with six countries* / «Пути декарбонизации энергетики и промышленных процессов Казахстана до 2050 г.: сценарии и сравнение с шестью странами»
3. *Mitigation measures for energy and industrial process emissions in Kazakhstan: exploratory scenarios based on the 2026 inventory* / «Меры сокращения выбросов энергетики и промышленных процессов Казахстана: исследовательские сценарии на основе кадастра 2026 г.»

The word LEAP is now acceptable in the title: the main scenarios of both sectors have also been calculated in LEAP 2027.1.0.2. The sensitivity analysis and the country comparison, however, were done only in Python, so the options above do not contain it; the co-authors decide.

## 6. What the user and the co-authors decide

| No. | Question | Recommendation |
|---|---|---|
| 1 | One article with a supplement, or a separate place for the IPPU data harmonisation? | One article; the data harmonisation goes to the supplement. |
| 2 | Keep the words "in what order" in the question? | Remove them: without costs and timing an order is not justified. |
| 3 | Do the IPPU calculation under common growth? | Decided on 23 December 2026: yes. The calculation is done, the three main scenarios are unchanged. |
| 4 | Show the sum of the two sectors? | No; two panels side by side. |
| 5 | Keep seven scenarios and two demand variants? | Yes; discuss Baseline, Official plans, Low-carbon power and Combined in detail, the others in a table. |
| 6 | Which demand variant is the main one? | Neither: show both as a range. The low one relies on a single series from Zhakiyev et al. (2023). |
| 7 | Are costs needed? | Not in this article; name them as a limitation and further work. |
| 8 | Reference level for 2050: 135.8 Mt excluding land use or 95.4 Mt net? | 135.8 Mt as the main one, 95.4 Mt alongside for completeness. |
| 9 | Wait for the Energy calculation in LEAP? | Settled on 25.12.2026: the 14 scenarios were calculated in LEAP 2027.1.0.2 and reconciled with Python; Section 2.8 is updated. |
| 10 | How to describe the IPPU implementation in LEAP? | Settled on 25.12.2026: Non Energy branches are calculated in LEAP 2027.1.0.2; the earlier zeros came from the comma in expressions under Russian computer settings ([model structure](leap_energy_model_structure_en.md)). |
| 11 | Which journal? | Choose it before shortening the text: length, supplement and reference style depend on it. |
| 12 | Title and order of authors? | Title: option 1; the order of authors is for the co-authors to decide. |

## 7. Order of writing

So that sessions do not edit the same file, each section is written in separate files of a new folder `docs/article/` (`X.md` and `X_en.md`). The current manuscript does not change until assembly. Only one session at a time edits `docs/references.bib` and the indexes.

| Fork | Task | Files | Depends on | Done when |
|---|---|---|---|---|
| branch B — **done** | IPPU calculation under common growth | a new script in `scripts/`; a new CSV in `data/processed/`; an addition to `leap_scenarios_2023_2050.md` and `_en.md` | question 3 | with an index of 1 it reproduces 22,088 / 15,463 / 9,979; the 2050 values match the control values; old files are unchanged |
| branch C | Methods: data, boundary, growth, way of calculation (2.1, 2.2, 2.5–2.8) | `docs/article/02_methods_common*.md` | questions 1–4, 8; branch B for 2.6 | Tables 1–3 exist; every NID page is checked against the PDF |
| branch D | Energy: methods and results (2.3, 2.4, 3.2–3.4) | `docs/article/03_energy*.md` | questions 5–6 | numbers are checked against the CSV; the methane target (−42% by 2035) is checked against the NDC text or marked as taken from the IEA |
| branch E | IPPU: short section and supplement (IPPU part of 3.1, 3.5) | `docs/article/04_ippu*.md`, `docs/article/supplement*.md` | branch B; question 1 | Tables S1–S13 are moved with no change in numbers; the words "journal version" and "conference version" are gone |
| branch F | Strategy and countries (3.6, 3.7) | `docs/article/05_strategy_countries*.md` | question 8 | the C… and K… rows used are checked against the PDFs; countries are not ranked |
| branch G | Figures: new 1 and 5, fixes to old 5, 4 and 6 | figure scripts; new files in `figures/` | branch B; the user's agreement on chart types | notes are not cut off, the palette is common; the CRT 2025 figures are byte-identical |
| branch J — **done** (H in the plan) | Sensitivity of Energy to author assumptions | `scripts/analyze_energy_scenario_sensitivity.py`; `docs/article/07_sensitivity*.md` | branch D | the change in 2050 is shown for the main assumptions; the totals of the 14 scenarios are unchanged |
| branch K — **done** | IPPU comparison with six countries | `scripts/analyze_country_ippu_comparison.py`; insert in `docs/article/05_strategy_countries*.md`; S22–S25 | — | category sums match the total; different years and GWP sets are marked; no judgement of "who is better" |
| branch L, M, N — **done** (I in the plan) | Introduction, discussion, conclusions, abstract; references | `docs/article/01_introduction*.md`, `06_discussion*.md`; `docs/references.bib` | branches C–F, H | the five sub-questions are answered; every reference is in the `.bib` and has been opened |
| branch O — **done** (J in the plan) | Assembly and checking | the new manuscript RU/EN; `scripts/check_manuscript_numbers.py` | all others; questions 11–12 | the number check passes for the whole text; figure and table numbers follow Section 4 |

**Branch B was completed on 23 December 2026.** Branches C, D, E, F and G can start next; each needs answers to the questions in the "Depends on" column.

Before submission, one point must be explained or named as a limitation: why Energy in 2023 was recalculated from 278,537 kt (CRT 2025) to 297,894 kt (CRT 2026). The reason by category has not been established.
