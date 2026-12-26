# LEAP Energy-sector outputs

Outputs of the Energy sector model in LEAP (area `Kazakhstan Energy`, GWP AR5).
The demand tree was built in LEAP 2026.5.0.1 by `scripts/build_leap_energy_model.py`
(2026-11-27 entry in `docs/data_acquisition_log_en.md`). On 25.12.2026, in
LEAP 2027.1.0.2, the transformation modules (1.A.1.a), the 16 fugitive branches
(1.B), the 15 IPPU branches with their three mitigation scenarios and the
14 Energy scenarios were added through LEAP's MCP interface; the scenarios are
entered by `scripts/build_leap_energy_scenarios.py` and reconciled by
`scripts/reconcile_leap_energy_scenarios.py` (2026-12-25 log entry).

> **The Energy reconciliation files belong to the previous version of the scenarios (25.12.2026).** On 26.12.2026 the scenarios were recalculated in Python (plant efficiencies, nuclear, hydropower, hydrogen) and have not been entered into LEAP yet, so the Python columns of these files do not match the current files in `data/processed/`. What to change in LEAP is in the [runbook](../../docs/leap_energy_build_runbook_en.md#what-to-change-in-leap-after-the-recalculation-of-26122026). The IPPU reconciliation is not affected.

Files:

- `kazakhstan_energy_demand_results_2024.csv` / `.xlsx` — demand (IPCC 1.A excl.
  1.A.1.a) per fuel branch computed in LEAP 2026.5.0.1: final energy (TJ) and gas
  masses (CO2, CH4, N2O, t). Totals: final energy 2,228,507.2 TJ, CO2 106,474.4 kt.
- `base_year_results_2024.md` — base-year summary: what LEAP 2027 computes
  against the branch plan (demand, plants, fugitive), with the differences.
- `leap_energy_scenario_results_leap_2024_2050.csv` — gas masses by group
  (demand / plants / fugitive) and CO2-eq (AR5) as LEAP calculated them for the
  14 scenarios at 2024/2030/2040/2050, next to the Python reference and the
  difference in percent (written by `scripts/export_leap_scenario_summary.py`).
- `leap_scenario_reconciliation_2024_2050.csv` — the full Python / LEAP /
  difference-% table: 2,968 comparisons (sector demand, process outputs, plant
  fuel, network losses, gas masses).
- `leap_ippu_scenario_reconciliation_2024_2050.csv` — the IPPU check: the gas
  mass of each of the 15 IPPU branches as LEAP calculated it (Pollutant
  Loadings), converted to CO2-eq (AR5) and compared with
  `data/processed/leap_ippu_scenario_results_2024_2050_crt2026.csv` for
  Baseline / Moderate / Ambitious at 2024, 2030 and 2050: 144 comparisons
  including the 9 totals, all within the 0.1% tolerance (written by
  `scripts/reconcile_leap_ippu_scenarios.py`).
- `build_leap_energy_scenarios_changes.jsonl` — every expression the build
  script entered into LEAP, per scenario.
- `backups/` — LEAP area backups with SHA-256 (NOT tracked in git; they are
  binary and contain license data). See the data-acquisition log for the file
  names and checksums.

Computed in LEAP 2027.1.0.2 (25.12.2026): demand, both transformation modules
and the fugitive branches — the whole plan coverage of 289,997.9 kt CO2-eq
(the plan covers 99.98% of the cadastre total 290,056.5 kt; the remaining
0.02% is outside the model, not a LEAP limitation). LEAP's base-year total is
289,981.2 kt (−0.006% from the plan: the unallocated own-use line of 94.972 TJ
of electricity has no branch in the area). The two coal-mining fugitive series
depend on the model's own coal use and are entered as ready-made series from
the Python calculation; everything else LEAP computes itself.
