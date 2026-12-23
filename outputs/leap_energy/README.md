# LEAP Energy-sector outputs

Base-year (2024) outputs of the Energy sector built in LEAP 2026.5.0.1
(area `Kazakhstan Energy`, GWP AR5). Built by `scripts/build_leap_energy_model.py`;
reconciled by `scripts/reconcile_leap_energy_base_year.py`. See the 2026-11-27
entry in `docs/data_acquisition_log_en.md` for method and limitations.

Files:

- `kazakhstan_energy_demand_results_2024.csv` / `.xlsx` — demand (IPCC 1.A excl.
  1.A.1.a) per fuel branch computed in LEAP: final energy (TJ) and gas masses
  (CO2, CH4, N2O, t). Totals: final energy 2,228,507.2 TJ, CO2 106,474.4 kt.
- `base_year_results_2024.md` — per-sector summary table.
- `backups/` — LEAP area `.leap` backups with SHA-256 (NOT tracked in git; they
  are binary and contain license data). See the data-acquisition log for the
  file names and checksums.

Not computed in LEAP (engine limitations), reconciled deterministically:
fugitive 1.B (39,244.5 kt) and generation 1.A.1.a (141,672.5 kt). Full base-year
coverage 289,997.9 of cadastre 290,056.5 kt CO2-eq (99.98%).
