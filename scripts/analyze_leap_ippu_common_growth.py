"""IPPU scenarios under the industrial growth used in the Energy scenarios.

The three main IPPU scenarios (leap_ippu_scenario_results_2024_2050_crt2026.csv)
keep production at the 2024 level, while the Energy scenarios let industry grow.
This script puts both sectors on the same growth assumption. It is a separate
calculation in Python: the main scenarios and the LEAP import workbook are not
changed, and nothing here has been entered in LEAP.

Emissions = 2024 emissions x activity index x f(t):
- 2024 emissions and the factors f2030 and f2050 are those of the main scenarios
  (data/metadata/leap_scenario_parameters_crt2026.csv, 2.A.4 at f = 1.00);
- f(t) follows the Interp() rule of the LEAP expressions;
- the activity index is the one the Energy scenarios apply to every industrial
  subsector (Demand\\Industry\\*, scenario Baseline, high and low demand),
  linear between the years given in the parameter table, as in
  analyze_leap_energy_scenarios.py.

Applying one energy-demand index to the physical output of all 15 branches is an
author assumption. The Energy and IPPU totals are not added up.

The script stops if an index of 1 does not reproduce the main scenarios.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

METADATA = Path("data/metadata")
PROCESSED = Path("data/processed")
BASE_YEAR = 2024
YEARS = list(range(BASE_YEAR, 2051))
REPORT_YEARS = [2024, 2030, 2035, 2040, 2045, 2050]
GWP = {"CO2": 1, "CH4": 28, "N2O": 265}  # AR5 GWP100
SCENARIOS = {"Baseline": None, "Moderate mitigation": "moderate", "Ambitious mitigation": "ambitious"}
DEMAND = ["high demand", "low demand"]
INDUSTRY = "Demand\\Industry\\"


def read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def interpolate(points: dict[int, float], year: int) -> float:
    """Linear between the given years, constant after the last one."""
    known = sorted(points)
    if year >= known[-1]:
        return points[known[-1]]
    right = next(y for y in known if y >= year)
    if right == year:
        return points[year]
    left = max(y for y in known if y < year)
    return points[left] + (points[right] - points[left]) * (year - left) / (right - left)


def industry_index(parameters: list[dict], demand: str) -> dict[int, float]:
    """The common activity index of the industrial subsectors in the Energy Baseline."""
    by_subsector = defaultdict(lambda: {BASE_YEAR: 1.0})
    for row in parameters:
        if (row["scenario"] == f"Baseline ({demand})" and row["parameter"] == "activity_index"
                and row["target"].startswith(INDUSTRY)):
            by_subsector[row["target"]][int(row["year"])] = float(row["value"])
    if not by_subsector:
        raise SystemExit(f"No industrial activity index for {demand}")
    first, *others = by_subsector.values()
    if any(other != first for other in others):
        raise SystemExit(f"Industrial subsectors have different indices ({demand}); one common index cannot be used")
    return {year: interpolate(first, year) for year in YEARS}


def main() -> None:
    branches = read(METADATA / "leap_scenario_parameters_crt2026.csv")
    parameters = read(METADATA / "leap_energy_scenario_parameters.csv")
    main_scenarios = {(r["scenario"], int(r["year"]), r["process"], r["gas"]): float(r["emissions_kt_co2eq_ar5"])
                      for r in read(PROCESSED / "leap_ippu_scenario_results_2024_2050_crt2026.csv")}
    index = {demand: industry_index(parameters, demand) for demand in DEMAND}

    detail, totals = [], defaultdict(float)
    checked = 0
    for demand in DEMAND:
        for scenario, prefix in SCENARIOS.items():
            for year in YEARS:
                for branch in branches:
                    f = 1.0 if prefix is None else interpolate(
                        {BASE_YEAR: 1.0, 2030: float(branch[f"{prefix}_f2030"]), 2050: float(branch[f"{prefix}_f2050"])}, year)
                    constant = float(branch["base_t"]) / 1000 * GWP[branch["gas"]] * f
                    if abs(constant - main_scenarios[scenario, year, branch["process"], branch["gas"]]) > 1e-5:
                        raise SystemExit(f"Index 1 does not reproduce the main scenario: {scenario}, {year}, {branch['process']}")
                    checked += 1
                    kt = constant * index[demand][year]
                    totals[demand, scenario, year, "total"] += kt
                    totals[demand, scenario, year, branch["group"]] += kt
                    totals["constant", scenario, year, "total"] += constant
                    detail.append({"demand_variant": demand, "scenario": scenario, "year": year, "process": branch["process"],
                                   "group": branch["group"], "gas": branch["gas"],
                                   "activity_index_vs_2024": round(index[demand][year], 6), "f": round(f, 6),
                                   "emissions_kt_co2eq_ar5": round(kt, 6)})

    summary = []
    for demand in DEMAND:
        for scenario in SCENARIOS:
            base = totals[demand, scenario, BASE_YEAR, "total"]
            for year in REPORT_YEARS:
                value = totals[demand, scenario, year, "total"]
                baseline = totals[demand, "Baseline", year, "total"]
                summary.append({
                    "demand_variant": demand, "scenario": scenario, "year": year,
                    "activity_index_vs_2024": round(index[demand][year], 6),
                    "co2eq_kt_ar5": round(value, 1),
                    "change_from_2024_percent": round((value / base - 1) * 100, 1) + 0.0,
                    "difference_from_baseline_kt": round(value - baseline, 1) + 0.0,
                    "constant_production_kt": round(totals["constant", scenario, year, "total"] / len(DEMAND), 1),
                    "mineral_kt": round(totals[demand, scenario, year, "Mineral industry"], 1),
                    "metal_kt": round(totals[demand, scenario, year, "Metal industry"], 1),
                    "chemical_kt": round(totals[demand, scenario, year, "Chemical industry"], 1)})

    write(PROCESSED / "leap_ippu_common_growth_results_2024_2050_crt2026.csv", detail)
    write(PROCESSED / "leap_ippu_common_growth_summary_2024_2050_crt2026.csv", summary)
    print(f"Index 1 reproduces the main scenarios ({checked} values checked).")
    for row in summary:
        if row["year"] in (2030, 2050):
            print(f"{row['demand_variant']:<12}{row['scenario']:<22}{row['year']}  {row['co2eq_kt_ar5']:>9,.1f} kt  "
                  f"{row['change_from_2024_percent']:+.1f}% vs 2024")


if __name__ == "__main__":
    main()
