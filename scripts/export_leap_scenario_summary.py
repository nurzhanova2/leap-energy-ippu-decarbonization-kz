"""Summarize the LEAP scenario reconciliation into one results table.

Reads outputs/leap_energy/leap_scenario_reconciliation_2024_2050.csv (written
by scripts/reconcile_leap_energy_scenarios.py from live LEAP values) and writes
outputs/leap_energy/leap_energy_scenario_results_leap_2024_2050.csv: per
scenario and year, the gas masses of the three groups as LEAP calculated them,
the CO2-equivalent (AR5: CO2 = 1, CH4 = 28, N2O = 265) and the difference from
the Python reference in percent. --output-dir names another folder for both files.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
parser.add_argument("--output-dir", type=Path, default=Path("outputs/leap_energy"))
OUT_DIR = parser.parse_args().output_dir
SOURCE = OUT_DIR / "leap_scenario_reconciliation_2024_2050.csv"
TARGET = OUT_DIR / "leap_energy_scenario_results_leap_2024_2050.csv"

rows = list(csv.DictReader(SOURCE.open(encoding="utf-8")))
masses = defaultdict(dict)
totals = {}
for row in rows:
    key = (row["scenario"], int(row["year"]))
    if row["metric"].endswith(" mass kt"):
        gas = row["metric"].split()[0]
        masses[key][(row["group"], gas)] = float(row["leap"])
    elif row["metric"] == "co2eq kt AR5":
        totals[key] = (float(row["python"]), float(row["leap"]), float(row["diff_pct"]))

with TARGET.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["scenario", "year",
                     "demand_co2_kt", "demand_ch4_kt", "demand_n2o_kt",
                     "plants_co2_kt", "plants_ch4_kt", "plants_n2o_kt",
                     "fugitive_co2_kt", "fugitive_ch4_kt", "fugitive_n2o_kt",
                     "co2eq_kt_ar5_leap", "co2eq_kt_ar5_python", "diff_pct"])
    for (scenario, year) in sorted(totals):
        gases = masses[(scenario, year)]
        python, leap, diff = totals[(scenario, year)]
        writer.writerow([scenario, year]
                        + [gases[(group, gas)]
                           for group in ("demand", "plants", "fugitive")
                           for gas in ("co2", "ch4", "n2o")]
                        + [leap, python, diff])

print(f"Wrote {TARGET}")
