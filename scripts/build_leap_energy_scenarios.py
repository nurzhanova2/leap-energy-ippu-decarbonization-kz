"""Enter the 14 energy-sector scenarios into LEAP 2027 through its MCP bridge.

The script reads only the project CSV files and writes expressions into the
open LEAP area (`Kazakhstan Energy`) through LEAPMCPBridge.exe (stdio JSON-RPC,
the same bridge the AI assistant uses). It does not invent numbers:

  * base-year values and branch paths come from
    data/processed/leap_energy_branch_plan_2024_crt2026.csv;
  * scenario assumptions come from
    data/metadata/leap_energy_scenario_parameters.csv;
  * process shares by year and the two coal-linked fugitive series, which
    depend on the model's own coal use, are taken ready-made from the Python
    reference calculation (data/processed/leap_energy_scenario_energy_*.csv
    and ..._results_*.csv), as the work plan prescribes.

For every scenario the script computes the yearly series with the same rules
as scripts/analyze_leap_energy_scenarios.py (linear interpolation between
given years, constant after the last one, base-year value by default) and
enters each changed series as one Interp() expression listing every year
2024-2050, with ";" as the list separator (the computer uses a decimal
comma locale, so "," would be refused by LEAP 2027).

Usage (LEAP must be running with the area open and AI assistants allowed):
  python scripts/build_leap_energy_scenarios.py --scenario "Baseline (high demand)"
  python scripts/build_leap_energy_scenarios.py --all
  python scripts/build_leap_energy_scenarios.py --all --dry-run   # JSONL only

Plant efficiencies are base-year data and are NOT entered here: the script
prints the values of the branch plan, and they must be set in Current Accounts
of the area first. --output-dir keeps the change log of an earlier run.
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

PLAN = Path("data/processed/leap_energy_branch_plan_2024_crt2026.csv")
PARAMETERS = Path("data/metadata/leap_energy_scenario_parameters.csv")
RESULTS = Path("data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv")
ENERGY = Path("data/processed/leap_energy_scenario_energy_2024_2050_crt2026.csv")
BRIDGE = os.path.join(os.environ.get("LOCALAPPDATA", ""),
                      "Programs", "LEAP", "LEAPMCPBridge.exe")
OUT_DIR = Path("outputs/leap_energy")

BASE_YEAR, LAST_YEAR = 2024, 2050
YEARS = range(BASE_YEAR, LAST_YEAR + 1)
MODULES = {"Electricity generation": "Electricity", "Heat production": "Heat"}
GAS_BRANCH = {"co2": "Carbon Dioxide", "ch4": "Methane", "n2o": "Nitrous Oxide"}
GAS_RESULT_COLUMN = {"co2": "co2_kt", "ch4": "ch4_kt", "n2o": "n2o_kt"}
GAS_LOADING_PER_KT = {"co2": 1000.0, "ch4": 1_000_000.0, "n2o": 1_000_000.0}
COAL_LINKED = ("Coal mining underground", "Coal mining surface")
ABBREVIATIONS = {
    "Baseline (high demand)": "BHD", "Official plans (high demand)": "OHD",
    "Coal to gas (high demand)": "GHD", "Low-carbon power (high demand)": "LHD",
    "Efficiency (high demand)": "EHD", "Methane (high demand)": "MHD",
    "Combined (high demand)": "CHD",
    "Baseline (low demand)": "BLD", "Official plans (low demand)": "OLD",
    "Coal to gas (low demand)": "GLD", "Low-carbon power (low demand)": "LLD",
    "Efficiency (low demand)": "ELD", "Methane (low demand)": "MLD",
    "Combined (low demand)": "CLD",
}
MODEL_NAME = "build script"


# LEAP refuses "(", ")" and "-" in scenario names, and any reserved word
# (the function name "Power", the variable name "Efficiency"), so the names
# that carry them are adjusted; the braces mirror part 1's branch renames.
RESERVED_RENAMES = {"Low-carbon power": "Low carbon generation",
                    "Efficiency": "Efficient use"}


def leap_name(scenario):
    for old, new in RESERVED_RENAMES.items():
        scenario = scenario.replace(old, new)
    return scenario.replace("(", "{").replace(")", "}")


# The 2026.5 build dropped the characters LEAP refuses in branch names, so a few
# subsectors are named differently in the area than in the branch plan.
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
REASON = ("Часть 4: сценарии энергетики из data/metadata/leap_energy_scenario_parameters.csv; "
          "доли процессов и утечки угля — из файлов Python-расчёта")


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(value):
    """Format a number for a LEAP expression: decimal point, 12 significant digits."""
    text = format(float(value), ".12g")
    return text


def interp_expression(series):
    """One Interp() over every year 2024-2050 with ';' separators."""
    pairs = "; ".join(f"{year}; {number(series[year])}" for year in YEARS)
    return f"Interp({pairs})"


def almost_equal(a, b, rel=1e-12):
    scale = max(abs(a), abs(b), 1e-30)
    return abs(a - b) <= rel * scale


# ---- base year from the branch plan -----------------------------------------
demand_base = {}       # (subsector path, fuel branch) -> TJ
fugitive_base = {}     # (source, gas) -> loading in the branch's own unit
plan_paths = {}        # (subsector path, fuel branch) -> full branch path

plant_efficiency = {}
for row in read(PLAN):
    parts = row["branch_path"].split("\\")
    if row["branch_type"] == "process" and row["variable"] == "Efficiency" and float(row["value"]) < 100:
        plant_efficiency[row["branch_path"]] = float(row["value"])
    if row["branch_type"] == "technology":
        path, fuel = "\\".join(parts[:-1]), parts[-1]
        demand_base[(path, fuel)] = float(row["value"])
        plan_paths[(path, fuel)] = row["branch_path"]
    elif row["branch_type"] == "effect":
        source, gas_name = parts[2], parts[3]
        gas = {"Carbon Dioxide": "co2", "Methane": "ch4", "Nitrous Oxide": "n2o"}[gas_name]
        fugitive_base[(source, gas)] = float(row["value"])

# ---- scenario parameters -----------------------------------------------------
points = defaultdict(lambda: defaultdict(dict))
ratios = {}
for row in read(PARAMETERS):
    key = (row["parameter"], row["target"], row.get("from_fuel", ""), row.get("to_fuel", ""))
    points[row["scenario"]][key][int(row["year"])] = float(row["value"])
    if row.get("substitution_ratio"):
        ratios[(row["scenario"], key)] = float(row["substitution_ratio"])

SCENARIOS = list(ABBREVIATIONS)
missing = [name for name in SCENARIOS if name not in points]
if missing:
    sys.exit(f"ERROR: scenarios not in the parameter file: {missing}")


def interpolate(series, year, default):
    if not series:
        return default
    known = dict(series)
    known.setdefault(BASE_YEAR, default)
    years = sorted(known)
    if year >= years[-1]:
        return known[years[-1]]
    later = next(y for y in years if y > year)
    earlier = max(y for y in years if y <= year)
    share = (year - earlier) / (later - earlier)
    return known[earlier] + share * (known[later] - known[earlier])


# ---- ready-made series from the Python reference calculation ------------------
process_output = defaultdict(dict)   # (scenario, module, year) -> process -> TJ
for row in read(ENERGY):
    if row["flow"] == "output" and row["scenario"] in ABBREVIATIONS:
        key = (row["scenario"], row["branch"], int(row["year"]))
        process_output[key][row["fuel_or_process"]] = float(row["value_tj"])

coal_fugitive = defaultdict(dict)    # (scenario, source, gas) -> year -> loading
for row in read(RESULTS):
    if row["scenario"] not in ABBREVIATIONS:
        continue
    branch = row["branch"]
    if not branch.startswith("Non Energy\\Fugitive\\"):
        continue
    source = branch.split("\\")[2]
    if source not in COAL_LINKED:
        continue
    for gas, column in GAS_RESULT_COLUMN.items():
        if (source, gas) in fugitive_base:
            loading = float(row[column]) * GAS_LOADING_PER_KT[gas]
            coal_fugitive[(row["scenario"], source, gas)][int(row["year"])] = loading


# ---- expressions for one scenario ---------------------------------------------
def scenario_changes(scenario):
    given = points[scenario]

    def value(parameter, target, year, default, from_fuel="", to_fuel=""):
        return interpolate(given.get((parameter, target, from_fuel, to_fuel)), year, default)

    changes = []

    # activity levels of the subsectors
    subsectors = sorted({path for path, fuel in demand_base})
    activity = {}
    for path in subsectors:
        series = {year: value("activity_index", path, year,
                              value("activity_index", "Demand", year, 1.0))
                  for year in YEARS}
        activity[path] = series
        if not all(almost_equal(v, 1.0) for v in series.values()):
            changes.append({"branch": leap_branch(path), "variable": "Activity Level",
                            "expression": interp_expression(series)})

    # final energy intensities: demand use with shifts, divided by activity
    use_by_year = {}
    for year in YEARS:
        use = {}
        for (path, fuel), base in demand_base.items():
            intensity = value("intensity_factor", f"{path}\\{fuel}", year,
                              value("intensity_factor", path, year, 1.0))
            use[(path, fuel)] = base * activity[path][year] * intensity
        for (parameter, target, from_fuel, to_fuel), series in given.items():
            if parameter != "fuel_shift":
                continue
            fraction = interpolate(series, year, 0.0)
            moved = use.get((target, from_fuel), 0.0) * fraction
            ratio = ratios.get((scenario, (parameter, target, from_fuel, to_fuel)), 1.0)
            use[(target, from_fuel)] = use.get((target, from_fuel), 0.0) - moved
            use[(target, to_fuel)] = use.get((target, to_fuel), 0.0) + moved * ratio
        use_by_year[year] = use

    branches = sorted({key for year in YEARS for key in use_by_year[year]})
    for path, fuel in branches:
        if (path, fuel) not in demand_base:
            sys.exit(f"ERROR: shift introduces a fuel with no branch in the plan: {path}\\{fuel}")
        base = demand_base[(path, fuel)]
        series = {year: use_by_year[year][(path, fuel)] / activity[path][year]
                  for year in YEARS}
        if all(almost_equal(v, base) for v in series.values()):
            continue
        changes.append({"branch": leap_branch(plan_paths[(path, fuel)]),
                        "variable": "Final Energy Intensity",
                        "expression": interp_expression(series)})

    # process shares by year, from the reference energy file
    for module in MODULES:
        names = sorted({name for year in YEARS
                        for name in process_output[(scenario, module, year)]})
        if not names:
            sys.exit(f"ERROR: no output rows for {scenario} / {module} in {ENERGY}")
        for name in names:
            series = {}
            for year in YEARS:
                outputs = process_output[(scenario, module, year)]
                total = sum(outputs.values())
                series[year] = 100.0 * outputs.get(name, 0.0) / total
            changes.append({"branch": f"Transformation\\{module}\\Processes\\{name}",
                            "variable": "Process Share",
                            "expression": interp_expression(series)})

    # fugitive loadings
    for (source, gas), base in sorted(fugitive_base.items()):
        if source in COAL_LINKED:
            series = coal_fugitive[(scenario, source, gas)]
            if sorted(series) != list(YEARS):
                sys.exit(f"ERROR: no reference series for {scenario} / {source} / {gas}")
        else:
            series = {}
            for year in YEARS:
                index = value("fugitive_index", source, year, 1.0)
                abatement = value("fugitive_factor", f"{source}\\{gas}", year,
                                  value("fugitive_factor", source, year, 1.0))
                series[year] = base * index * abatement
        if all(almost_equal(v, base, rel=1e-9) for v in series.values()):
            continue
        changes.append({"branch": f"Non Energy\\Fugitive\\{source}\\{GAS_BRANCH[gas]}",
                        "variable": "Non Energy Effect Loading",
                        "expression": interp_expression(series)})

    return changes


# ---- the MCP bridge ------------------------------------------------------------
class Bridge:
    def __init__(self, exe=BRIDGE):
        self.process = subprocess.Popen([exe], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL,
                                        text=True, encoding="utf-8")
        self.lines = queue.Queue()
        threading.Thread(target=self._reader, daemon=True).start()
        self.counter = 0
        answer = self.request("initialize", {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "build_leap_energy_scenarios", "version": "1.0"}})
        if answer is None:
            sys.exit("ERROR: the LEAP MCP bridge did not answer; is LEAP running?")
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _reader(self):
        for line in self.process.stdout:
            self.lines.put(line)

    def _send(self, payload):
        self.process.stdin.write(json.dumps(payload) + "\n")
        self.process.stdin.flush()

    def request(self, method, params, timeout=1800):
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

    def call(self, tool, arguments, timeout=1800):
        answer = self.request("tools/call", {"name": tool, "arguments": arguments}, timeout)
        if answer is None:
            sys.exit(f"ERROR: {tool} timed out")
        if "error" in answer:
            sys.exit(f"ERROR: {tool}: {answer['error'].get('message')}")
        result = answer["result"]
        text = "".join(c.get("text", "") for c in result.get("content", []))
        if result.get("isError"):
            sys.exit(f"ERROR: {tool}: {text}")
        return text

    def close(self):
        self.process.terminate()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--scenario", action="append", default=[],
                        help="scenario name, exactly as in the parameter file; repeatable")
    parser.add_argument("--all", action="store_true", help="all 14 scenarios")
    parser.add_argument("--dry-run", action="store_true",
                        help="write the JSONL of changes and stop; LEAP is not touched")
    parser.add_argument("--batch-size", type=int, default=100,
                        help="changes per set_expressions call (default 100)")
    parser.add_argument("--bridge", default=BRIDGE,
                        help="path to LEAPMCPBridge.exe (default: under LOCALAPPDATA)")
    parser.add_argument("--output-dir", type=Path, default=OUT_DIR,
                        help="folder for the change log (default outputs/leap_energy)")
    options = parser.parse_args()

    wanted = SCENARIOS if options.all else options.scenario
    if not wanted:
        parser.error("name at least one --scenario or give --all")
    unknown = [name for name in wanted if name not in ABBREVIATIONS]
    if unknown:
        parser.error(f"unknown scenarios: {unknown}")

    print("Efficiencies that Current Accounts must hold, percent (not entered by this script):")
    for branch, percent in sorted(plant_efficiency.items()):
        print(f"  {branch}: {percent}")

    options.output_dir.mkdir(parents=True, exist_ok=True)
    log_path = options.output_dir / "build_leap_energy_scenarios_changes.jsonl"
    bridge = None if options.dry_run else Bridge(options.bridge)

    with log_path.open("w", encoding="utf-8") as log:
        for name in wanted:
            changes = scenario_changes(name)
            print(f"{name}: {len(changes)} expressions")
            log.write(json.dumps({"scenario": name, "changes": changes},
                                 ensure_ascii=False) + "\n")
            if options.dry_run:
                continue
            existing = json.loads(bridge.call("get_area", {}))
            present = {s["name"] for s in existing["scenarios"]}
            if leap_name(name) not in present:
                bridge.call("add_scenario", {
                    "name": leap_name(name), "abbreviation": ABBREVIATIONS[name],
                    "based_on": "Baseline", "reason": REASON, "model": MODEL_NAME})
            for start in range(0, len(changes), options.batch_size):
                chunk = changes[start:start + options.batch_size]
                bridge.call("set_expressions", {
                    "changes": json.dumps(chunk, ensure_ascii=False),
                    "scenario": leap_name(name), "reason": REASON, "model": MODEL_NAME})
                print(f"  entered {start + len(chunk)} / {len(changes)}")

    if bridge is not None:
        bridge.close()
    print(f"Change log: {log_path}")


if __name__ == "__main__":
    main()
