# Kazakhstan Energy — LEAP base-year (2024) results

Computed in LEAP 2027.1.0.2 (area 'Kazakhstan Energy', scenario Baseline, 25.12.2026).
Every row below is a value LEAP itself calculated; the plan values come from
`data/processed/leap_energy_branch_plan_2024_crt2026.csv`
(reconciliation: `scripts/reconcile_leap_energy_base_year.py` and, for the
transformation and fugitive parts, `scripts/reconcile_leap_energy_scenarios.py`).
CO2-equivalents are computed from gas masses with AR5 GWPs (CO2 = 1, CH4 = 28,
N2O = 265) outside LEAP, because LEAP's own GWP table uses 273 for N2O.

| Metric | LEAP | Plan | Difference |
|---|---:|---:|---:|
| Demand final energy, TJ | 2 228 507.2 | 2 228 507.2 | 0.000% |
| Demand combustion CO2, kt | 106 474.4 | 106 474.4 | 0.000% |
| Demand combustion N2O, kt | 4.4993 | 4.4993 | 0.000% |
| Electricity generation, TJ | 427 275.1 | 427 379.7 | −0.024% |
| Heat production, TJ | 396 195.9 | 396 195.5 | +0.000% |
| Plant fuel input (1.A.1.a), TJ | 1 698 441 | 1 698 640 | −0.012% |
| 1.A.1.a CO2, kt | 141 077.1 | 141 093.7 | −0.012% |
| 1.A.1.a CH4, kt | 2.4943 | 2.4945 | −0.009% |
| 1.A.1.a N2O, kt | 1.9204 | 1.9207 | −0.013% |
| 1.A.1.a CO2-eq (AR5), kt | 141 655.9 | 141 672.5 | −0.012% |
| Fugitive 1.B CO2-eq (AR5), kt | 39 244.5 | 39 244.5 | 0.000% |
| Energy sector CO2-eq (AR5), kt | 289 981.2 | 289 997.9 | −0.006% |

The −0.01…−0.02% rows stem from one known simplification: the balance line
"own use not placed in an inventory category" (94.972 TJ of electricity) is a
constant demand row in the plan and the Python model but has no branch in the
LEAP area, so LEAP generates about 104 TJ less electricity. The inventory
(CRT 2026) total for the sector is 290 056.5 kt CO2-eq; the plan itself covers
289 997.9 kt of it, and LEAP now computes all of what the plan covers: demand,
both transformation modules and the 16 fugitive branches.

## Per-sector CO2 (kt, LEAP)

| Sector | CO2 kt |
|---|---:|
| Energy industries own use | 17 792.2 |
| Industry | 18 302.7 |
| Transport | 32 186.8 |
| Other sectors | 38 192.6 |
| Electricity generation | 67 533.6 |
| Heat production | 73 543.5 |
