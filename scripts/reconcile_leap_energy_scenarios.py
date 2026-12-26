"""Compare the LEAP results of the 14 energy scenarios with the Python reference.

For every scenario and the years 2024, 2030, 2040 and 2050 the script reads
from LEAP (through LEAPMCPBridge.exe, the same bridge the AI assistant uses):

  * final energy consumption of each demand subsector, TJ;
  * electricity and heat output of each process, TJ;
  * fuel input of each thermal process, TJ;
  * network losses of the transmission module by carrier, TJ;
  * the masses of CO2, CH4 and N2O of three groups: demand, the two
    generation modules together (1.A.1.a) and the fugitive branches (1.B).

It compares them with scripts/analyze_leap_energy_scenarios.py's output files
(data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv and
..._energy_...csv). CO2-equivalents are computed here with AR5 values
(CO2 = 1, CH4 = 28, N2O = 265), not taken from LEAP's own GWP table.
The tolerance is 0.1 percent.

A known, documented difference: the Python model carries the balance line
"own use not placed in an inventory category" (94.972 TJ of electricity,
constant) as an extra demand row; the LEAP area has no branch for it, so
LEAP's electricity generation and plant fuel are about 0.01-0.03 percent
lower. The comparison of demand is made over the real subsectors only.

The scenarios must be calculated in LEAP first (the build script enters the
data; Results must be up to date). Writes
outputs/leap_energy/leap_scenario_reconciliation_2024_2050.csv and prints a
summary; exits with code 1 when any row is out of tolerance.

Usage: python scripts/reconcile_leap_energy_scenarios.py [--scenario NAME ...] [--output-dir DIR]
"""

import argparse
import csv
import json
import os
import queue
import subprocess
import sys
import threading
from collections import defaultdict
from pathlib import Path

RESULTS = Path("data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv")
ENERGY = Path("data/processed/leap_energy_scenario_energy_2024_2050_crt2026.csv")
OUT_DIR = Path("outputs/leap_energy")
OUT_NAME = "leap_scenario_reconciliation_2024_2050.csv"
BRIDGE = os.path.join(os.environ.get("LOCALAPPDATA", ""),
                      "Programs", "LEAP", "LEAPMCPBridge.exe")

YEARS = (2024, 2030, 2040, 2050)
GWP = {"co2": 1.0, "ch4": 28.0, "n2o": 265.0}
TOLERANCE = 0.1  # percent
NOT_ALLOCATED = "Demand\\Energy industries own use\\Not allocated"
EFFECTS = {"co2": "Carbon Dioxide",
           "ch4": "Methane (Combustion and Biogenic)",
           "n2o": "Nitrous Oxide"}
THERMAL = {("Electricity generation", "Coal"), ("Electricity generation", "Natural gas"),
           ("Electricity generation", "Oil products"), ("Electricity generation", "Biomass"),
           ("Heat production", "Coal"), ("Heat production", "Natural gas"),
           ("Heat production", "Oil products"), ("Heat production", "Biomass")}
SCENARIOS = [
    "Baseline (high demand)", "Official plans (high demand)",
    "Coal to gas (high demand)", "Low-carbon power (high demand)",
    "Efficiency (high demand)", "Methane (high demand)", "Combined (high demand)",
    "Baseline (low demand)", "Official plans (low demand)",
    "Coal to gas (low demand)", "Low-carbon power (low demand)",
    "Efficiency (low demand)", "Methane (low demand)", "Combined (low demand)",
]


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


# LEAP refuses "(", ")" and "-" in scenario names, and the reserved words
# "Power" and "Efficiency", so two scenario families are named differently
# in the area: Low-carbon power -> Low carbon generation,
# Efficiency -> Efficient use.
RESERVED_RENAMES = {"Low-carbon power": "Low carbon generation",
                    "Efficiency": "Efficient use"}


def leap_name(scenario):
    for old, new in RESERVED_RENAMES.items():
        scenario = scenario.replace(old, new)
    return scenario.replace("(", "{").replace(")", "}")


def python_name(scenario):
    scenario = scenario.replace("{", "(").replace("}", ")")
    for old, new in RESERVED_RENAMES.items():
        scenario = scenario.replace(new, old)
    return scenario


# Subsectors whose area names differ from the branch plan (characters LEAP
# refuses in names were dropped by the 2026.5 build).
NAME_IN_AREA = {
    "Power and heat plants": "Power_and heat plants",
    "Non-ferrous metals": "Nonferrous metals",
    "Non-metallic minerals": "Nonmetallic minerals",
    "Pulp, paper and print": "Pulp paper and print",
    "Food, beverages and tobacco": "Food beverages and tobacco",
    "Agriculture, forestry and fishing": "Agriculture forestry and fishing",
}


def leap_branch(path):
    return "\\".join(NAME_IN_AREA.get(part, part) for part in path.split("\\"))


class Bridge:
    def __init__(self, exe=BRIDGE):
        self.process = subprocess.Popen([exe], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL,
                                        text=True, encoding="utf-8")
        self.lines = queue.Queue()
        threading.Thread(target=self._reader, daemon=True).start()
        self.counter = 0
        if self.request("initialize", {
                "protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "reconcile_leap_energy_scenarios",
                               "version": "1.0"}}) is None:
            sys.exit("ERROR: the LEAP MCP bridge did not answer; is LEAP running?")
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _reader(self):
        for line in self.process.stdout:
            self.lines.put(line)

    def _send(self, payload):
        self.process.stdin.write(json.dumps(payload) + "\n")
        self.process.stdin.flush()

    def request(self, method, params, timeout=600):
        self.counter += 1
        rid = self.counter
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        import time
        end = time.time() + timeout
        while True:
            try:
                line = self.lines.get(timeout=max(0.1, end - time.time()))
            except queue.Empty:
                return None
            try:
                answer = json.loads(line)
            except ValueError:
                continue
            if answer.get("id") == rid:
                return answer

    def call(self, tool, arguments, timeout=600):
        answer = self.request("tools/call", {"name": tool, "arguments": arguments}, timeout)
        if answer is None:
            sys.exit(f"ERROR: {tool} timed out")
        if "error" in answer:
            sys.exit(f"ERROR: {tool}: {answer['error'].get('message')}")
        result = answer["result"]
        text = "".join(c.get("text", "") for c in result.get("content", []))
        if result.get("isError"):
            sys.exit(f"ERROR: {tool}: {text}")
        return json.loads(text)

    def values(self, branch, variable, scenarios, unit=None, effect=None, fuel=None):
        """Yearly values for several scenarios: {scenario: {year: value}}.

        Scenario names are translated to LEAP's (parentheses are disallowed
        there, the area uses braces) and back.
        """
        arguments = {"branch": branch, "variable": variable,
                     "scenarios": ",".join(leap_name(s) for s in scenarios),
                     "first_year": YEARS[0], "last_year": YEARS[-1]}
        if unit:
            arguments["unit"] = unit
        if effect:
            arguments["filter"] = f"Effect={effect}"
        if fuel:
            arguments["filter"] = f"Fuel={fuel}"
        answer = self.call("get_values", arguments)
        years = answer["years"]
        return {python_name(series["scenario"]): dict(zip(years, series["values"]))
                for series in answer["series"]}

    def close(self):
        self.process.terminate()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--scenario", action="append", default=[],
                        help="scenario to check; default: all 14")
    parser.add_argument("--bridge", default=BRIDGE,
                        help="path to LEAPMCPBridge.exe (default: under LOCALAPPDATA)")
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR,
                        help="folder for the comparison table (default outputs/leap_energy)")
    options = parser.parse_args()
    out = options.output_dir / OUT_NAME
    wanted = options.scenario or SCENARIOS
    unknown = [name for name in wanted if name not in SCENARIOS]
    if unknown:
        parser.error(f"unknown scenarios: {unknown}")

    # ---- the Python reference -------------------------------------------------
    sector_use = defaultdict(float)      # (scenario, year, subsector) -> TJ
    output = defaultdict(float)          # (scenario, year, module, process) -> TJ
    plant_fuel = defaultdict(float)      # (scenario, year, module, process) -> TJ
    losses = defaultdict(float)          # (scenario, year, module) -> TJ
    for row in read(ENERGY):
        scenario, year = row["scenario"], int(row["year"])
        if scenario not in SCENARIOS or year not in YEARS:
            continue
        value = float(row["value_tj"])
        if row["flow"] == "final energy use" and row["branch"] != NOT_ALLOCATED:
            sector_use[(scenario, year, row["branch"])] += value
        elif row["flow"] == "output":
            output[(scenario, year, row["branch"], row["fuel_or_process"])] = value
        elif row["flow"] == "plant fuel input":
            plant_fuel[(scenario, year, row["branch"], row["fuel_or_process"])] = value
        elif row["flow"] == "network losses":
            losses[(scenario, year, row["branch"])] = value

    masses = defaultdict(float)          # (scenario, year, group, gas) -> kt
    for row in read(RESULTS):
        scenario, year = row["scenario"], int(row["year"])
        if scenario not in SCENARIOS or year not in YEARS:
            continue
        branch = row["branch"]
        if branch.startswith("Demand"):
            group = "demand"
        elif branch.startswith("Transformation"):
            group = "plants"
        else:
            group = "fugitive"
        for gas in GWP:
            masses[(scenario, year, group, gas)] += float(row[f"{gas}_kt"])

    subsectors = sorted({key[2] for key in sector_use})
    processes = sorted({(key[2], key[3]) for key in output})

    # ---- LEAP -----------------------------------------------------------------
    bridge = Bridge(options.bridge)
    rows = []

    def compare(scenario, year, group, metric, python, leap):
        if abs(python) < 1e-9 and abs(leap) < 1e-9:
            diff = 0.0
        elif abs(python) < 1e-9:
            diff = float("inf")
        else:
            diff = 100.0 * (leap - python) / python
        rows.append({"scenario": scenario, "year": year, "group": group,
                     "metric": metric, "python": round(python, 4),
                     "leap": round(leap, 4), "diff_pct": round(diff, 4),
                     "ok": "yes" if abs(diff) <= TOLERANCE else "NO"})

    for part in range(0, len(wanted), 7):
        batch = wanted[part:part + 7]

        for subsector in subsectors:
            series = bridge.values(leap_branch(subsector), "Final Energy Demand",
                                   batch, unit="Terajoule")
            for scenario in batch:
                for year in YEARS:
                    compare(scenario, year, "demand", f"use {subsector}",
                            sector_use[(scenario, year, subsector)],
                            series[scenario][year])

        for module, process in processes:
            branch = f"Transformation\\{module}\\Processes\\{process}"
            series = bridge.values(branch, "Outputs by Output Fuel", batch,
                                   unit="Terajoule")
            for scenario in batch:
                for year in YEARS:
                    compare(scenario, year, "plants", f"output {module}\\{process}",
                            output[(scenario, year, module, process)],
                            series[scenario][year])
            if (module, process) in THERMAL:
                series = bridge.values(branch, "Inputs", batch, unit="Terajoule")
                for scenario in batch:
                    for year in YEARS:
                        compare(scenario, year, "plants", f"fuel {module}\\{process}",
                                plant_fuel[(scenario, year, module, process)],
                                series[scenario][year])

        for module, carrier in (("Electricity generation", "Electricity"),
                                ("Heat production", "Heat")):
            into = bridge.values("Transformation\\Transmission and distribution",
                                 "Inputs", batch, unit="Terajoule", fuel=carrier)
            delivered = bridge.values("Transformation\\Transmission and distribution",
                                      "Outputs by Output Fuel", batch,
                                      unit="Terajoule", fuel=carrier)
            for scenario in batch:
                for year in YEARS:
                    compare(scenario, year, "losses", f"network losses {carrier}",
                            losses[(scenario, year, module)],
                            into[scenario][year] - delivered[scenario][year])

        groups = {"demand": ["Demand"],
                  "plants": ["Transformation\\Electricity generation",
                             "Transformation\\Heat production"],
                  "fugitive": ["Non Energy\\Fugitive"]}
        leap_mass = defaultdict(float)
        for group, branches in groups.items():
            for gas, effect in EFFECTS.items():
                for branch in branches:
                    series = bridge.values(branch, "Pollutant Loadings", batch,
                                           unit="Thousand Metric Tonnes",
                                           effect=effect)
                    for scenario in batch:
                        for year in YEARS:
                            leap_mass[(scenario, year, group, gas)] += series[scenario][year]
        for scenario in batch:
            for year in YEARS:
                for group in groups:
                    for gas in GWP:
                        compare(scenario, year, group, f"{gas} mass kt",
                                masses[(scenario, year, group, gas)],
                                leap_mass[(scenario, year, group, gas)])
                python_total = sum(masses[(scenario, year, group, gas)] * GWP[gas]
                                   for group in groups for gas in GWP)
                leap_total = sum(leap_mass[(scenario, year, group, gas)] * GWP[gas]
                                 for group in groups for gas in GWP)
                compare(scenario, year, "total", "co2eq kt AR5",
                        python_total, leap_total)

    bridge.close()

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    bad = [row for row in rows if row["ok"] == "NO"]
    for row in rows:
        if row["metric"] == "co2eq kt AR5":
            print(f"{row['scenario']}  {row['year']}  Python {row['python']:,.1f}"
                  f"  LEAP {row['leap']:,.1f}  {row['diff_pct']:+.4f}%")
    print(f"\n{len(rows)} comparisons, {len(bad)} out of tolerance ({TOLERANCE}%)"
          f" -> {out}")
    if bad:
        worst = sorted(bad, key=lambda r: abs(r["diff_pct"]), reverse=True)[:10]
        for row in worst:
            print(f"  FAIL {row['scenario']} {row['year']} {row['metric']}:"
                  f" Python {row['python']} LEAP {row['leap']} {row['diff_pct']:+.3f}%")
        sys.exit(1)


if __name__ == "__main__":
    main()
