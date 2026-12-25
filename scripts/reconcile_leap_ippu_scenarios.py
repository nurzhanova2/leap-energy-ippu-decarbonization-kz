"""Compare the LEAP results of the three IPPU scenarios with the Python reference.

For the scenarios Baseline, Moderate mitigation and Ambitious mitigation and
the years 2024, 2030 and 2050 the script reads from LEAP (area
`Kazakhstan Energy`, through LEAPMCPBridge.exe) the calculated gas mass of each
of the 15 IPPU branches — the result variable Pollutant Loadings, not the
entered expressions and not the import workbook — and converts it to
CO2-equivalent with AR5 GWPs (CO2 = 1, CH4 = 28, N2O = 265; LEAP's own GWP
table uses 273 for N2O, so CO2-eq is never taken from LEAP).

The reference is data/processed/leap_ippu_scenario_results_2024_2050_crt2026.csv
(kt CO2-eq per process and gas). The tolerance is 0.1 percent. Writes
outputs/leap_energy/leap_ippu_scenario_reconciliation_2024_2050.csv with the
15 branch rows and a TOTAL row per scenario and year; exits with code 1 when
any row is out of tolerance.

The scenarios must be calculated in LEAP first (Results up to date).

Usage: python scripts/reconcile_leap_ippu_scenarios.py [--bridge PATH]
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

REFERENCE = Path("data/processed/leap_ippu_scenario_results_2024_2050_crt2026.csv")
OUT = Path("outputs/leap_energy/leap_ippu_scenario_reconciliation_2024_2050.csv")
BRIDGE = os.path.join(os.environ.get("LOCALAPPDATA", ""),
                      "Programs", "LEAP", "LEAPMCPBridge.exe")

YEARS = (2024, 2030, 2050)
SCENARIOS = ("Baseline", "Moderate mitigation", "Ambitious mitigation")
GWP = {"CO2": 1.0, "CH4": 28.0, "N2O": 265.0}
EFFECTS = {"CO2": "Carbon Dioxide",
           "CH4": "Methane (Combustion and Biogenic)",
           "N2O": "Nitrous Oxide"}
TOLERANCE = 0.1  # percent
IPPU = "Non Energy" + chr(92) + "IPPU"

# Python reference process -> (LEAP branch below Non Energy\IPPU, gas)
BRANCHES = {
    "Cement clinker": ("Mineral industry 2A", "IPPU", "Carbon Dioxide", "CO2"),
    "Lime": ("Mineral industry 2A", "Lime", "Carbon Dioxide", "CO2"),
    "Glass": ("Mineral industry 2A", "Glass", "Carbon Dioxide", "CO2"),
    "Other carbonate uses": ("Mineral industry 2A", "Other carbonate uses 2A.4",
                             "Carbon Dioxide", "CO2"),
    "Pig iron": ("Metal industry 2C", "Pig iron", "Carbon Dioxide", "CO2"),
    "Steel": ("Metal industry 2C", "Steel", "Carbon Dioxide", "CO2"),
    "Ferroalloys (CO2)": ("Metal industry 2C", "Ferroalloys",
                          "Carbon Dioxide", "CO2"),
    "Ferroalloys (CH4)": ("Metal industry 2C", "Ferroalloys",
                          "Methane {Combustion and Biogenic}", "CH4"),
    "Aluminium": ("Metal industry 2C", "Aluminium", "Carbon Dioxide", "CO2"),
    "Zinc": ("Metal industry 2C", "Zinc", "Carbon Dioxide", "CO2"),
    "Sinter": ("Metal industry 2C", "Sinter", "Carbon Dioxide", "CO2"),
    "Pellets": ("Metal industry 2C", "Pellets", "Carbon Dioxide", "CO2"),
    "Ammonia": ("Chemical industry 2B", "Ammonia", "Carbon Dioxide", "CO2"),
    "Nitric acid": ("Chemical industry 2B", "Nitric acid",
                    "Nitrous Oxide", "N2O"),
    "Calcium carbide": ("Chemical industry 2B", "Calcium carbide",
                        "Carbon Dioxide", "CO2"),
}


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
                "clientInfo": {"name": "reconcile_leap_ippu_scenarios",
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

    def masses_kt(self, branch, effect):
        """Pollutant Loadings of one branch, kt: {scenario: {year: value}}."""
        answer = self.call("get_values", {
            "branch": branch, "variable": "Pollutant Loadings",
            "scenarios": ",".join(SCENARIOS),
            "first_year": YEARS[0], "last_year": YEARS[-1],
            "unit": "Thousand Metric Tonnes", "filter": f"Effect={effect}"})
        years = answer["years"]
        return {series["scenario"]: dict(zip(years, series["values"]))
                for series in answer["series"]}

    def close(self):
        self.process.terminate()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--bridge", default=BRIDGE,
                        help="path to LEAPMCPBridge.exe (default: under LOCALAPPDATA)")
    options = parser.parse_args()

    reference = defaultdict(float)   # (scenario, year, process) -> kt CO2-eq
    for row in csv.DictReader(REFERENCE.open(encoding="utf-8")):
        if int(row["year"]) in YEARS and row["scenario"] in SCENARIOS:
            reference[(row["scenario"], int(row["year"]), row["process"])] = \
                float(row["emissions_kt_co2eq_ar5"])

    bridge = Bridge(options.bridge)
    sep = chr(92)
    rows = []
    totals = defaultdict(lambda: defaultdict(float))
    for process, (industry, product, gas_branch, gas) in BRANCHES.items():
        branch = sep.join([IPPU, industry, product, gas_branch])
        series = bridge.masses_kt(branch, EFFECTS[gas])
        for scenario in SCENARIOS:
            for year in YEARS:
                leap = series[scenario][year] * GWP[gas]
                python = reference[(scenario, year, process)]
                diff = (100.0 * (leap - python) / python) if python else 0.0
                totals[(scenario, year)]["python"] += python
                totals[(scenario, year)]["leap"] += leap
                rows.append({"scenario": scenario, "year": year,
                             "branch": process, "gas": gas,
                             "python": round(python, 4), "leap": round(leap, 4),
                             "diff_pct": round(diff, 4),
                             "ok": "yes" if abs(diff) <= TOLERANCE else "NO"})
    bridge.close()

    for (scenario, year), pair in sorted(totals.items()):
        diff = 100.0 * (pair["leap"] - pair["python"]) / pair["python"]
        rows.append({"scenario": scenario, "year": year,
                     "branch": "TOTAL", "gas": "co2eq",
                     "python": round(pair["python"], 4),
                     "leap": round(pair["leap"], 4),
                     "diff_pct": round(diff, 4),
                     "ok": "yes" if abs(diff) <= TOLERANCE else "NO"})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    for row in rows:
        if row["branch"] == "TOTAL":
            print(f"{row['scenario']:22s} {row['year']}  Python {row['python']:>10,.1f}"
                  f"  LEAP {row['leap']:>10,.1f}  {row['diff_pct']:+.4f}%")
    bad = [row for row in rows if row["ok"] == "NO"]
    print(f"\n{len(rows)} comparisons (incl. totals), {len(bad)} out of"
          f" tolerance ({TOLERANCE}%) -> {OUT}")
    if bad:
        for row in sorted(bad, key=lambda r: abs(r["diff_pct"]), reverse=True)[:10]:
            print(f"  FAIL {row['scenario']} {row['year']} {row['branch']}:"
                  f" Python {row['python']} LEAP {row['leap']} {row['diff_pct']:+.3f}%")
        sys.exit(1)


if __name__ == "__main__":
    main()
