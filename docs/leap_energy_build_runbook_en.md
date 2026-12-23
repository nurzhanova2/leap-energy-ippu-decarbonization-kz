# Runbook: building the Energy sector in LEAP

Russian version: [leap_energy_build_runbook.md](leap_energy_build_runbook.md).

Instructions and context for future sessions: how the Energy sector is built in
LEAP by the script, which LEAP quirks had to be handled, and which scenarios are
in the model. Applies to the area **`Kazakhstan Energy`** (LEAP 2026.5.0.1,
Windows). Established 2026-11-27.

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
1.B = 39,244.5 (39,251.6); energy total 289,997.9 (290,056.5), 99.98% coverage.

- **Fugitive 1.B** was built structurally (7 sources, 16 `Non Energy` branches)
  but LEAP does not compute it (the Non-Energy mechanism limitation, as with
  IPPU). Kept as a separate backup; the value is reconciled deterministically.
- **Generation 1.A.1.a** was not completed in LEAP: the COM method `AddModule`
  does not create transformation modules. The generation feedstock matches
  (1,698,640 TJ) but the plan has no exact generation emission factors.

Details and backup checksums are in the 2026-11-27 entry of
`docs/data_acquisition_log_en.md`.
