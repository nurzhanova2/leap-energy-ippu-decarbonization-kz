# Runbook: building the Energy sector in LEAP

Russian version: [leap_energy_build_runbook.md](leap_energy_build_runbook.md).

Instructions and context for future sessions: how the Energy sector is built in
LEAP by the script, which LEAP quirks had to be handled, and which scenarios are
in the model. Applies to the area **`Kazakhstan Energy`**. Sections 1–6 cover
the demand tree built in LEAP 2026.5.0.1 over COM (2026-11-27); section 7 covers
the plants, fugitive branches, IPPU and scenarios added in LEAP 2027.1.0.2
through the MCP interface (2026-12-25).

## 1. What and why

- Builds the energy **demand** tree (IPCC 1.A excluding 1.A.1.a): 4 sectors,
  19 sub-sectors, 81 fuel branches, 149 CO2/CH4/N2O effects. Base year 2024,
  GWP AR5. Values from `data/processed/leap_energy_branch_plan_2024_crt2026.csv`.
- The model lives in a **separate, computable area `Kazakhstan Energy`**, not in
  the IPPU area. Reason: the pre-existing IPPU area does not compute in LEAP (its
  `Non Energy` branches return zero), and adding the energy sector to it makes the
  calculation fail. `Kazakhstan Energy` is a copy of the bundled **Freedonia**
  example (the engine needs its effect and fuel dictionary) with the demo branches
  removed.

## 2. Requirements

- Windows; LEAP 2026.5.0.1 installed and **licensed** (an area will not save
  without a license). The online "login failed" message at start-up does not
  block calculation.
- Python 3 + `pywin32` (`win32com`, `win32gui`), `openpyxl` (for xlsx).

## 3. How to run

```bash
# from the repository root
python scripts/build_leap_energy_model.py          # builds and saves the area
```

The script launches `leap.exe`, dismisses the start-up dialog and attaches. After
building it prints *"REOPEN the area and Calculate"*.

**To get results the area MUST be reopened and calculated:**
- in the GUI: Area → Open Area → `Kazakhstan Energy`, then the **Results** view
  (calculation runs automatically); **or**
- from Python: a new process attaches to LEAP, `ActiveScenario="Baseline"`,
  `Calculate()`, read `Branch(path).Variable(var).Value(2024, unit, "")`.

The LEAP result (matches the plan): final energy **2,228,507.2 TJ**, combustion
CO2 **106,474.4 kt**, N2O **4.4993 kt**. Export in
`outputs/leap_energy/kazakhstan_energy_demand_results_2024.{csv,xlsx}`.

## 4. Context: LEAP COM quirks that had to be found

These rules are the result of debugging; without them calculation via COM does
not work. They are encoded in `scripts/build_leap_energy_model.py`.

1. **Starting the engine.** An external `Dispatch("LEAP.LEAPApplication")` starts
   an "unstarted" instance (`ProgramStarted=False`) that **does not calculate**.
   A fully started `leap.exe` is needed: `connect_leap` launches it, dismisses the
   start-up dialog (including "Tip of the Day" — disabled by the registry key
   `ShowTipsOnStartUp=0`) and attaches via the ROT (`GetActiveObject`).
2. **Effect by ID, not name.** In `AddEffect`/`AddNonEnergySectorEffect` the
   effect argument is the integer **ID** (CO2=2, biogenic CO2=1, CH4=4, N2O=8).
   Passing the name creates a broken effect and the calculation fails with a
   "Range check error".
3. **Units by numeric ID.** Intensity unit is Terajoule (id 18); the activity
   index unit is "Unspecified Unit" (id 92). Set via `DataUnitID` and the numeric
   `AcUnit` argument of `AddCategory`/`AddTechnology`.
4. **Activity = 1 at every level** (absolute "Unspecified Unit"): then
   `Final Energy Demand = Final Energy Intensity` (the plan consumption as-is).
5. **Calculate only after save + reopen.** Calling `Calculate()` in the same
   process that built or edited the tree raises a spurious "Range check error".
   Order: *build → `SaveArea()` → reopen the area → `Calculate()`* (reopen = a new
   `GetActiveObject`/new process, or the GUI). In the GUI this happens naturally.
6. **Reading results.** Only `Variable.Value(year, unit, "")` — the empty filter
   is required. Per-gas filter: `"effect=Carbon Dioxide"`,
   `"effect=Methane (Combustion and Biogenic)"`, `"effect=Nitrous Oxide"`.
   `leap.ResultValue(...)` and `Variable.ResultValue(...)` return zero/error.
7. **Delete the Freedonia `Non Energy` branches.** They carry broken
   `!Missing Branch!` references that make the calculation fail. The script
   deletes them **after** building demand (deleting before the build also
   provokes the range-check).
8. **GWP.** The 100-year GWP result uses LEAP's own GWP table, not the effect
   `GWP100` property (setting it does not change the result). So the gas masses
   from LEAP are exact and CO2-eq (AR5) is computed in
   `scripts/reconcile_leap_energy_base_year.py` (CO2=1, CH4=28, N2O=265).
9. **Creating structure.** `AddCategory`/`AddTechnology`/`AddEffect` return the
   new branch — use it immediately (a full-path lookup right after creation is
   unreliable).

## 5. Scenarios in the model

**No new scenarios were created.** The `Kazakhstan Energy` area is a Freedonia
copy and carries its template scenarios: `Current Accounts` and the derived
`Baseline`, `Mitigation`, `Efficient Lighting`, `Efficient Refrigerators`,
`CNG Buses`, `Gas and Renewables`, `Efficient Industry`, `Biogas Digestion`.

The energy branches are set as **constants in Current Accounts** and are
**inherited by every scenario** — i.e. energy stays at the 2024 base-year level in
all scenarios. This matches the plan: energy scenario assumptions are not yet
developed, so energy is held at the base year. The scenario names remain the
Freedonia ones; they do not affect the energy results (calculating Baseline or any
other scenario gives the same demand numbers). The IPPU scenarios
(Baseline / Moderate / Ambitious) are in a different area and were not changed.

If project-specific energy scenarios are needed later, add them on top of the
constants (override the branch expressions in the relevant scenario); deleting the
template scenarios via COM is not recommended (deleting the base scenario crashed
LEAP).

## 6. Reconciliation and what is not in LEAP

`scripts/reconcile_leap_energy_base_year.py` reproduces the base year from the
plan and reconciles it with the CRT 2026 cadastre: fuel combustion 1.A = demand
109,080.9 + generation 141,672.5 = 250,753.4 kt (cadastre 250,804.9); fugitive
1.B = 39,244.5 (39,251.6); energy total 289,997.9 (290,056.5). The plan covers
99.98% of the cadastre; that is the plan's coverage, not LEAP's.

The two 2026-11-27 conclusions about "engine limitations" proved wrong and were
resolved in LEAP 2027 (section 7): the Non Energy zeros were caused by comma
list separators in expressions under a Russian locale, and modules are created
by `AddBranch(..., "Module", ...)`.

- **Fugitive 1.B** was rebuilt in LEAP 2027 and is computed by the program:
  39,244.5 kt CO2-eq (AR5), an exact match.
- **Generation 1.A.1.a** was built in LEAP 2027: 141,655.9 kt CO2-eq against
  141,672.5 in the plan (−0.012%; the unallocated own-use line of 94.972 TJ has
  no branch in the area). The plant emission factors are in the plan (the
  `Historical Production` rows, columns `co2_t_per_tj`, `ch4_kg_per_tj`,
  `n2o_kg_per_tj`) — the 2026-11-27 note that they were missing was a mistake.

Details and backup checksums are in the 2026-11-27 and 2026-12-25 entries of
`docs/data_acquisition_log_en.md`.

## 7. LEAP 2027: plants, fugitive, IPPU and the 14 scenarios (2026-12-25)

The work went through the MCP interface of LEAP 2027.1.0.2 (Settings → Scripts
& AI, level "Add and edit anything"). The rules without which nothing works:

1. **The list separator is ";".** The computer uses a Russian locale (decimal
   comma), so LEAP rejects `Interp(2024, 100, 2030, 200)`; the correct form is
   `Interp(2024; 100; 2030; 200)`. This was the cause of the "Non Energy zeros"
   in 2026.5 (expressions with commas silently evaluated to zero there).
2. **Forbidden characters and words in names.** Parentheses, commas and hyphens
   are not allowed in names; function and variable names (`Power`,
   `Efficiency`) are reserved. The area's scenarios are therefore called
   `Baseline {high demand}` and so on, `Low-carbon power` → `Low carbon
   generation`, `Efficiency` → `Efficient use`; the mapping lives in
   `scripts/build_leap_energy_scenarios.py` and
   `scripts/reconcile_leap_energy_scenarios.py` (`RESERVED_RENAMES`,
   `NAME_IN_AREA`).
3. **Compute CO2-eq outside LEAP** from gas masses (`Pollutant Loadings`,
   filter `Effect=...`; methane is `Methane (Combustion and Biogenic)`):
   LEAP's GWP table uses 273 for N2O instead of 265 (AR5).

The structure (created with the MCP tools; every call is recorded in LEAP's
"AI changes.log", numbers from
`data/processed/leap_energy_branch_plan_2024_crt2026.csv`):

1. `Transformation`: `AddBranch(..., "Module")` → the module
   `Transmission and distribution` (properties `SimpleModule=true`,
   `EfficiencyMethod=1`; processes Electricity and Heat with `Losses` 8.563 and
   7.9693 — percent of the supply fed into the grid, as in the plan: LEAP takes
   losses from the module input). Then `Electricity generation` and
   `Heat production` (detailed modules, output fuels Electricity and Heat;
   `AddBranch(..., "Process", "Fuel=...")`). The Current Accounts process
   shares are exact, from the plan's `Historical Production` (the plan's
   `Process Share` column is rounded); thermal efficiency 44.7478 (previous
   version, new values below), renewables 100. Effects are `AddBranch(..., "Effect", "Effect=...")` on the process's
   feedstock-fuel branch; the CH4 and N2O units switched to kg/TJ
   (`EffectNumUnitID=1`). Electricity imports are the generation module's
   output-fuel `Import Target`, 8,593.801 TJ in every year (the module's import
   unit switched to TJ, `ImportsUnitID=18`); dispatch is `PercentShare` (the
   default).
2. `Non Energy\Fugitive`: 7 source categories, under each a `Non Energy` branch
   per gas (`Effect=...`); the 2024 loadings are constants from the plan (CO2
   in t, CH4/N2O in kg).
3. `Non Energy\IPPU`: the 15 branches in three industries, as in the import
   workbook `outputs/leap_ippu_import/Kazakhstan_IPPU_LEAP_import_crt2026.xlsx`;
   the four scenarios' expressions entered with ";". The scenarios
   `Moderate mitigation` and `Ambitious mitigation` are based on Baseline;
   energy in them stays at the 2024 constants by inheritance.
4. The `Nuclear` and `Hydrogen` processes in the generation module have 100%
   efficiency and no effects (as in the Python model; a simplification for
   hydrogen).

The Energy scenarios are entered and checked by a pair of scripts (LEAP must be
running with the area open):

```bash
python scripts/build_leap_energy_scenarios.py --all      # 14 scenarios, 1,068 expressions
# calculate in LEAP (Results view) or with the calculate tool
python scripts/reconcile_leap_energy_scenarios.py        # 2,968 comparisons, 0.1% tolerance
python scripts/export_leap_scenario_summary.py           # summary into outputs/leap_energy/
```

Expressions are `Interp` over every year 2024–2050 with ";"; activity and
intensity indices are computed from the parameter file with the Python model's
rules, the process shares by year come from the Python energy file, and the two
coal-mining fugitive series (0.7252 link to the model's own coal use) are
entered as ready-made series from the results file: LEAP data cannot reference
LEAP's own results. The LEAP and Python totals differ by at most 0.023%;
16 process-level rows (Low-carbon power and Combined, 2030) reach 0.101%
because the source share table sums to 100.08% (Python produces more than
demand, LEAP exactly the demand).

### What to change in LEAP after the recalculation of 26.12.2026

Status: done on 26.12.2026. 1,068 expressions were entered and the area was calculated; 2,968 comparisons, totals differ by no more than 0.027%, and 14 process-level rows of 2030 by 0.100–0.101% (shares sum to 100.08%). The files are in `outputs/leap_energy/recalculated/`. The steps below describe what was done.

1. Make a backup of the area `Kazakhstan Energy`.
2. In Current Accounts change the efficiency of 8 processes: in `Electricity generation` Coal, Natural gas, Oil products and Biomass from 44.7478 to **40.9112**; in `Heat production` the same four to **48.9654**. The script does not enter efficiencies, it only prints these values. Other base-year data do not change.
3. Enter the scenarios again. 86 of the 1,068 expressions change: 30 generation shares (Official plans, Low-carbon power, Combined) and 56 coal fugitive series (all scenarios). No new branches or processes are needed.
4. Calculate the area and reconcile. Another folder keeps the previous reconciliation files; the calculation in LEAP is started between the first and the second command:

```bash
python scripts/build_leap_energy_scenarios.py --all --output-dir outputs/leap_energy/recalculated
python scripts/reconcile_leap_energy_scenarios.py --output-dir outputs/leap_energy/recalculated
python scripts/export_leap_scenario_summary.py --output-dir outputs/leap_energy/recalculated
```

5. Control: 2024 is about 289,981 kt, as before; for 2050 see the table of the [scenario protocol](leap_energy_scenarios_2024_2050_en.md#results).

The Freedonia template scenarios (`Mitigation`, `Efficient Lighting` and the
rest) do not belong to the model; they were not deleted because deleting
scenarios crashed LEAP 2026.5, and they are not used in the results.
