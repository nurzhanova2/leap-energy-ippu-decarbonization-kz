"""Check the numbers and cross-references of the joint article (docs/article).

Checks:
1. Tables 1-8 and 10 of the main text and S14-S21, S23, S24, S27-S34, S36-S42 of the supplement:
   every number of a checked cell is compared with the value computed from the CSV
   files, at the precision printed, in both languages.
2. Key claims in the text of Sections 2-3 and in 08_discussion_conclusion: the value computed from the CSV files must
   be present in the text (outside tables) in both languages.
3. Other numbers in the text of Sections 2-3 and in 08_discussion_conclusion: a number
   with decimals, or above 999, must be a key claim, a number of a table in the same
   file, or a documented value from a source (EXTERNAL). For 08, numbers
   of the other sections are accepted too. Anything else is an error.
4. Supplement S1-S10: numbers with decimals must be present in the IPPU manuscript,
   which scripts/check_manuscript_numbers.py checks against the CSV files.
   Tables S22 and S25: numbers with decimals must be present in the CSV files on IPPU
   in seven countries or in SUPPLEMENT_EXTERNAL. Table S26: in the registry of official
   targets (energy_scenario_levers_kz.csv) or in TARGETS_EXTERNAL.
5. RU/EN parity: the same numbers, the same number of times, in both files of a pair.
6. References: Tables S1-S42 and Figures S1-S7 are in order, and references to
   tables, figures and sections point to something that exists.
7. The assembled files docs/article_full_*: equal to the current output of
   scripts/build_article_full.py; tables and figures numbered in the order of first
   mention, each mentioned in the text; figure files exist; every citation is in the
   reference list and every entry is cited; length and abstract limits; no working notes.
   Table S35 is covered by the parity check only.

Files that do not exist yet are skipped with a message. In 01_introduction, numbers
not found elsewhere in the article are only listed: they come from the literature.

Limitations: a wrong number equal to another accepted number of the same file passes
check 3; whole numbers up to 999 in the text are covered by the parity check only.

Run from the repository root:
    python scripts/check_article_numbers.py
    python scripts/check_article_numbers.py --articles DIR   # check a copy of docs/article
The exit code is 1 if any check fails.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data/processed"
METADATA = ROOT / "data/metadata"
RECONCILIATION = ROOT / "outputs/leap_energy"
CLINKER = "Cement clinker"
STEMS = ["00_front_matter", "01_introduction", "02_methods_common", "03_energy", "04_ippu", "05_strategy_countries",
         "06_gap", "07_sensitivity", "08_discussion_conclusion", "supplement"]
SCENARIOS = ["Baseline", "Official plans", "Coal to gas", "Low-carbon power", "Efficiency", "Methane", "Combined"]
GROUPS = ["Electricity generation", "Heat production", "Energy industries own use", "Industry", "Transport",
          "Buildings and other sectors", "Fugitive: coal", "Fugitive: oil and gas"]
COUNTRIES = ["Kazakhstan", "Poland", "South Africa", "Russia", "Azerbaijan", "Uzbekistan", "Kyrgyzstan", "World"]
DEMAND = ("low", "high")
CARBONATES = ("as in the scenario", "2.A.4 left out", "2.A.4 constant", "2.A.4 with the factors of the mineral group")
INTENSITY = ("primary, 2015 USD", "primary, PPP", "final, 2015 USD")
TEXT_ONLY = ("00_front_matter", "01_introduction", "08_discussion_conclusion")   # repeat numbers of other sections

# Strategy for carbon neutrality (President of the Republic of Kazakhstan, 2023), Table 2, p. 17
# of the English text: all sectors without LULUCF, and net of removals, Mt CO2eq.
STRATEGY = {2030: (344.7, 324.4), 2040: (238.3, 209.9), 2050: (135.8, 95.4)}

# Numbers of the text that do not come from the CSV files of the article, by file.
EXTERNAL = {
    "02_methods_common": {
        316.92: "Energy 1990 in the Strategy, Table 1",
        363.8: "pellets, kt CO2 (inventory branch)", 0.85: "example of a factor",
    },
    "03_energy": {
        4.5: "MNE (2025), average GDP growth 2026-2035", 3.90: "GDP growth to 2035, model input",
        163.6: "Ministry of Energy (2026a, p. 3)",
        120.0: "KEGOC (2025, p. 21)", 5.3: "new coal plants, GW, Government (2026a, p. 1)", 7.8: "national coal project, GW, Government (2026a, p. 1)",
        0.9: "capacity factor, Zhakiyev et al. (2023, p. 9)", 2.4: "nuclear capacity, Ministry of Energy (2026b)",
        3.0: "GDP growth after 2035, author assumption",
        27.4: "marketable gas 2025, Government meeting materials of 7 July 2026, p. 1",
    },
    "01_introduction": {
        389.0: "BTR1, p. 119", 320.0: "BTR1, p. 119", 262.9: "BTR1, p. 119",
        452.7: "BTR2, PDF p. 109", 350.7: "BTR2, PDF p. 109", 260.0: "BTR2, PDF p. 109",
        39.9: "BTR2, PDF p. 106", 36.2: "BTR2, PDF p. 106", 30.3: "BTR2, PDF p. 106",
    },
    "04_ippu": {
        224.6: "docs/energy_decline_2018_2024.md", 15.4: "docs/energy_decline_2018_2024.md",
        14.5: "docs/energy_decline_2018_2024.md", 279.0: "docs/energy_decline_2018_2024.md",
        287.2: "docs/energy_decline_2018_2024.md", 1.3: "sectoral and reference approach, CRT 2026",
        94.1: "sinter, IPPU manuscript", 85.2: "sinter, IPPU manuscript", 0.3: "CRF 2023 and CRT 2025, IPPU manuscript",
        2.7: "Table S13", 1.5: "growth rate of Table S13", 2.0: "growth rate of Table S13",
    },
    "05_strategy_countries": {
        163.6: "limit of the emissions trading system in 2026, BTR2, PDF p. 77", 1.2: "nuclear capacity in 2035, GW, BTR2, PDF p. 74",
        2.4: "nuclear capacity in 2035, GW, Ministry of Energy (2026b)",
        70.4: "Strategy, Table 1, p. 8", 6.0: "nuclear capacity in 2040, GW, Nuclear Industry Strategy",
        0.1: "rounding of the Azerbaijan source", 1.5: "Azerbaijan 1990", 0.5: "Azerbaijan 2000",
        5.3: "new coal plants, GW, Government (2026a, p. 1)", 0.6: "capacity factor, illustrative",
        7.48: "Poland, metals in IPPU 2020 (7.4841 in country_ippu_comparison.csv)",
    },
    "06_gap": {
        70.4: "Strategy, Table 1, p. 8", 0.33: "substitution ratio, assumption", 1.0: "substitution ratio, assumption",
    },
    "07_sensitivity": {
        0.14: "historical elasticity 2010-2024, claim of Section 2.4", 1.08: "historical elasticity 2015-2024, claim of Section 2.4",
        0.25: "IEA (2023, p. 117)", 0.33: "substitution ratio", 0.50: "IEA (2023, p. 117); Madeddu et al. (2020)",
        1.6: "IEA (2026, p. 276)", 3.5: "IEA (2026, p. 276)", 0.20: "IEA (2023, p. 117); Madeddu et al. (2020)",
        0.95: "Madeddu et al. (2020)", 0.99: "Madeddu et al. (2020)", 1.0: "substitution ratio, assumption",
        0.8: "100% - 20% (Madeddu et al., 2020, p. 10)",
    },
    "08_discussion_conclusion": {
        320.0: "BTR1, p. 119", 262.9: "BTR1, p. 119", 350.7: "BTR2, PDF p. 109", 260.0: "BTR2, PDF p. 109", 8.4: "Nuclear Industry Strategy",
        11.5: "Holtz et al. (2025, p. 36)", 16.4: "11.5 TWh / 70% electrolysis efficiency",
        4.1: "crude steel 2024, Mt", 2.4: "nuclear capacity, Ministry of Energy (2026b)",
        0.9: "capacity factor",
        5.3: "16.4 TWh / generation of Combined 2050, high demand", 7.0: "16.4 TWh / generation of Combined 2050, low demand",
    },
}


# Numbers of Table S26 that are not targets of the registry.
TARGETS_EXTERNAL = {
    64.2: "gasification on 1 January 2026, note to K050", 0.9: "capacity factor, model input",
    34.7: "gas-fired output of Official plans in 2029, low demand", 38.7: "the same, high demand",
}

# Numbers of Tables S22 and S25 taken from the documents and absent from the CSV files.
SUPPLEMENT_EXTERNAL = {
    73.4: "Azerbaijan, second total of the statistical committee",
    3.31: "Kyrgyzstan, NDC 3.0, pp. 42-43", 4.35: "Kyrgyzstan, NDC 3.0, pp. 42-43",
    3.09: "Kyrgyzstan, NDC 3.0, pp. 42-43", 3.93: "Kyrgyzstan, NDC 3.0, pp. 42-43",
}


# --------------------------------------------------------------------------
# Reading numbers from the text
# --------------------------------------------------------------------------

REFERENCE_WORDS = (r"(?:[Рр]аздел\w*|[Рр]азд\.|[Тт]абл\.|[Тт]аблиц\w*|[Рр]ис\.|[Рр]исун\w*|гл\.|"
                   r"[Ss]ections?|[Tt]ables?|[Ff]igures?|[Ff]ig\.|Ch\.)")
REFERENCE = re.compile(REFERENCE_WORDS + r"\s*\**S?\d+(?:\.\d+)*(?:(?:\s*[–,-]\s*|\s+(?:и|and)\s+)S?\d+(?:\.\d+)*(?![\d%]))*")
TOKEN = re.compile(r"(?<![\w.])([−+]?)(\d+(?:\.\d+)?)(?![\d])")


def clean(text, english):
    """Remove code spans, link targets and versions; join thousands."""
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"\b\d+\.\d+\.\d+(?:\.\d+)*\b", " ", text)
    text = re.sub(r"(?:NDC|ОНУВ) 3\.0", " ", text)
    if english:
        return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)
    return re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))", "", text)


def tokens(text):
    """List of (signed value, decimals, raw)."""
    found = []
    for sign, digits in TOKEN.findall(text):
        value = float(digits) * (-1 if sign == "−" else 1)
        found.append((value, len(digits.partition(".")[2]), sign + digits))
    return found


def same(printed, decimals, value):
    return abs(printed - value) <= 0.5 * 10 ** (-decimals) + 1e-6


def prose(text):
    return "\n".join(l for l in text.split("\n") if not l.lstrip().startswith(("|", "#", ">")))


def notable(text):
    """Numbers of the text with decimals or above 999, without years and references."""
    result = []
    for value, decimals, raw in tokens(REFERENCE.sub(" ", text)):
        if decimals or (abs(value) > 999 and not 1900 <= abs(value) <= 2100):
            result.append((abs(value), decimals, raw))
    return result


def table(text, name, english):
    """Body rows (lists of cells) of the table with the caption 'Table <name>'."""
    word = "Table" if english else "Таблица"
    match = re.search(rf"^\*\*{word} {re.escape(name)}[ .(]", text, re.M)
    if not match:
        return None
    rows = []
    for line in text[match.end():].split("\n")[1:]:
        if line.startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif rows:
            break
    return rows[2:]


# --------------------------------------------------------------------------
# Values from the CSV files
# --------------------------------------------------------------------------

def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class Data:
    def __init__(self):
        self.summary = {}
        for r in read(PROCESSED / "leap_energy_scenario_summary_2024_2050_crt2026.csv"):
            self.summary[r["demand_variant"].split()[0], r["scenario"], int(r["year"])] = r
        self.sector = {}
        for r in read(PROCESSED / "leap_energy_scenario_by_sector_2024_2050_crt2026.csv"):
            self.sector[r["demand_variant"].split()[0], r["scenario"], int(r["year"]), r["sector_group"]] = float(r["co2eq_kt_ar5"]) / 1000
        self.output = defaultdict(float)
        self.output_total = defaultdict(float)
        for r in read(PROCESSED / "leap_energy_scenario_energy_2024_2050_crt2026.csv"):
            if r["flow"] == "output":
                key = (r["scenario"], int(r["year"]), r["branch"])
                self.output[(*key, r["fuel_or_process"])] += float(r["value_tj"])
                self.output_total[key] += float(r["value_tj"])
        self.annual = defaultdict(float)
        for r in read(PROCESSED / "leap_energy_scenario_results_2024_2050_crt2026.csv"):
            self.annual[r["scenario"], int(r["year"])] += float(r["co2eq_kt_ar5"]) / 1000
        self.parameters = read(METADATA / "leap_energy_scenario_parameters.csv")
        self.gap = read(PROCESSED / "energy_gap_to_strategy_2040_2050_crt2026.csv")
        self.sensitivity = read(PROCESSED / "energy_scenario_sensitivity_2030_2050_crt2026.csv")
        self.checks = read(PROCESSED / "energy_supporting_checks_crt2026.csv")
        self.coverage = read(PROCESSED / "policy_target_coverage_crt2026.csv")
        self.compatibility = {(r["demand_variant"].split()[0], int(r["year"]), r["item"]): float(r["value"])
                              for r in read(PROCESSED / "policy_document_compatibility_crt2026.csv")}
        self.country = {(r["country"], r["indicator"], int(r["year"])): float(r["value"])
                        for r in read(PROCESSED / "country_comparison_summary.csv") if r["value"]}
        self.ippu_country = {(r["country"], r["indicator"], r["category"], int(r["year"])): float(r["value"])
                             for r in read(PROCESSED / "country_ippu_comparison.csv") if r["value"]}
        self.plans = {(r["series"], int(r["year"])): float(r["value"]) for r in read(PROCESSED / "country_coal_plans_index.csv")}
        self.common = {(r["demand_variant"].split()[0], r["scenario"].split()[0], int(r["year"])): r
                       for r in read(PROCESSED / "leap_ippu_common_growth_summary_2024_2050_crt2026.csv")}
        self.common_annual = defaultdict(float)
        for r in read(PROCESSED / "leap_ippu_common_growth_results_2024_2050_crt2026.csv"):
            self.common_annual[r["demand_variant"].split()[0], r["scenario"].split()[0], int(r["year"])] += float(r["emissions_kt_co2eq_ar5"])
        self.carbonates = {r["demand_variant"].split()[0]: float(r["emissions_kt_co2eq_ar5"])
                           for r in read(PROCESSED / "leap_ippu_common_growth_results_2024_2050_crt2026.csv")
                           if r["process"] == "Other carbonate uses" and r["scenario"].startswith("Ambitious") and r["year"] == "2050"}
        self.ippu = defaultdict(float)
        for r in read(PROCESSED / "leap_ippu_scenario_results_2024_2050_crt2026.csv"):
            self.ippu[r["scenario"].split()[0], int(r["year"]), r["group"]] += float(r["emissions_kt_co2eq_ar5"])
            self.ippu[r["scenario"].split()[0], int(r["year"]), "all"] += float(r["emissions_kt_co2eq_ar5"])
            self.ippu[r["scenario"].split()[0], int(r["year"]), r["process"]] += float(r["emissions_kt_co2eq_ar5"])
        self.energy_history = {(int(r["inventory_year"]), r["category_code"]): float(r["co2_ch4_n2o_kt_co2eq_ar5"] or 0)
                               for r in read(PROCESSED / "unfccc_energy_emissions_1990_2024_crt2026.csv")}
        self.ippu_history = {int(r["inventory_year"]): float(r["total_ippu_kt_co2eq_ar5"])
                             for r in read(PROCESSED / "ippu_historical_summary_1990_2024_crt2026.csv")}
        self.ippu_shares = {(int(r["inventory_year"]), r["category_code"]): r
                            for r in read(PROCESSED / "ippu_category_shares_1990_2024_crt2026.csv")}

    # Energy scenarios
    def total(self, demand, scenario, year):
        return float(self.summary[demand, scenario, year]["co2eq_kt_ar5"]) / 1000

    def difference(self, demand, scenario, year):
        return float(self.summary[demand, scenario, year]["difference_from_baseline_kt"]) / 1000

    def cumulative(self, demand, scenario):
        return float(self.summary[demand, scenario, 2050]["cumulative_difference_from_baseline_since_2025_kt"]) / 1000

    def share(self, demand, scenario, year, process, branch="Electricity generation"):
        key = (f"{scenario} ({demand} demand)", year, branch)
        return 100 * self.output[(*key, process)] / self.output_total[key]

    def twh(self, demand, scenario, year, process=None):
        key = (f"{scenario} ({demand} demand)", year, "Electricity generation")
        return (self.output[(*key, process)] if process else self.output_total[key]) / 3600

    def parameter(self, scenario, name, target, year, demand="high"):
        values = {float(r["value"]) for r in self.parameters
                  if r["scenario"] == f"{scenario} ({demand} demand)" and r["parameter"] == name
                  and r["target"].endswith(target) and r["year"] == str(year)}
        if len(values) != 1:
            raise ValueError(f"parameter not unique: {scenario}, {name}, {target}, {year}: {values}")
        return values.pop()

    # Gap to the Strategy level
    def gap_values(self, block, demand, item, other=0, year=2050):
        """Values over the methods (clean carrier, electrification), lowest first."""
        values = [float(r["value"]) for r in self.gap
                  if r["block"] == block and r["demand_variant"].startswith(demand) and r["item"] == item
                  and int(r["year"]) == year and (other is None or r["other_sectors_mt"] == str(other))
                  and re.match(r"^-?[\d.]+$", r["value"])]
        if not values:
            raise ValueError(f"no gap value: {block}, {demand}, {item}, {other}, {year}")
        return sorted(values)

    # Supporting checks
    def check(self, block, item, scenario="", demand="", year=2050):
        values = [float(r["value"]) for r in self.checks
                  if r["block"] == block and r["item"] == item and r["scenario"] == scenario
                  and (r["demand_variant"].startswith(demand) if demand else not r["demand_variant"]) and r["year"] == str(year)]
        if len(values) != 1:
            raise ValueError(f"check not unique: {block}, {item}, {scenario}, {demand}, {year}: {values}")
        return values[0]

    # Coverage of the official targets
    def cover(self, block, item, case="", demand="", year=2050):
        values = [float(r["value"]) for r in self.coverage
                  if r["block"] == block and r["item"] == item and r["case"] == case
                  and (r["demand_variant"].startswith(demand) if demand else not r["demand_variant"]) and r["year"] == str(year)]
        if len(values) != 1:
            raise ValueError(f"coverage value not unique: {block}, {item}, {case}, {demand}, {year}: {values}")
        return values[0]

    def by_source(self, case, demand, year, start, gas="all"):
        """Emissions of the sources whose branch starts with the text, Mt."""
        return sum(float(r["value"]) for r in self.coverage
                   if r["block"] == "coverage by source" and r["case"] == case and r["demand_variant"].startswith(demand)
                   and r["year"] == str(year) and r["item"].startswith(start) and f"({gas})" in r["item"])

    def limit(self, start, demand, side):
        """Value of an assumption at which a conclusion stops holding: (conclusion, assumption) start, side of the search."""
        values = [float(r["tested_value"]) for r in self.sensitivity
                  if r["block"] == "conclusion" and r["scenario"].startswith(start[0]) and r["assumption"].startswith(start[1])
                  and r["demand_variant"].startswith(demand) and r["side"] == f"search towards {side}" and r["result"] == "stops holding"]
        if len(values) != 1:
            raise ValueError(f"limit not unique: {start}, {demand}, {side}: {values}")
        return values[0]

    # Sensitivity
    def sens(self, block, start, scenario, demand, year="2050", field="result", **where):
        values = [float(r[field]) for r in self.sensitivity
                  if r["block"] == block and r["assumption"].startswith(start) and r["scenario"] == scenario
                  and r["demand_variant"].startswith(demand) and r["year"] == year
                  and all(r[k] == v for k, v in where.items())]
        if len(values) != 1:
            raise ValueError(f"sensitivity value not unique: {block}, {start}, {scenario}, {demand}: {values}")
        return values[0]


# --------------------------------------------------------------------------
# Expected tables: {column: [values]} for each row
# --------------------------------------------------------------------------

def per_year(first, last, years):
    return 100 * ((last / first) ** (1 / years) - 1)


def expected_tables(d):
    out = {}
    ba = "Baseline"
    base = d.annual["Baseline (high demand)", 2024]
    h = d.energy_history
    model = defaultdict(float)
    for r in read(PROCESSED / "leap_energy_scenario_results_2024_2050_crt2026.csv"):
        if r["scenario"] == "Baseline (high demand)" and r["year"] == "2024":
            code = r["crt_category"]
            model["1.A.1.a" if code.startswith("1.A.1.a") else code[:3]] += float(r["co2eq_kt_ar5"])
    s = lambda c: float(d.ippu_shares[2024, c]["emissions_kt_co2eq_ar5"])
    b = lambda g: d.ippu["Baseline", 2024, g]
    total_ippu = d.ippu_history[2024]
    out["02_methods_common", "1"] = [
        {}, {2: [h[2024, "1.A.1.a"]], 3: [model["1.A.1.a"]]},
        {2: [h[2024, "1.A"] - h[2024, "1.A.1.a"]], 3: [model["1.A"]]},
        {2: [h[2024, "1.B"]], 3: [model["1.B"]]}, {2: [h[2024, "1"]], 3: [1000 * base]},
        {}, {2: [s("2.A")], 3: [b("Mineral industry")]}, {2: [s("2.B")], 3: [b("Chemical industry")]},
        {2: [s("2.C")], 3: [b("Metal industry")]}, {2: [total_ippu - s("2.A") - s("2.B") - s("2.C")]},
        {2: [total_ippu], 3: [b("all")]}]

    index = lambda scenario, demand, year: float(d.common[demand, scenario, year]["activity_index_vs_2024"])
    growth = [index("Baseline", demand, year) for year in (2030, 2050) for demand in DEMAND]
    common = {i + 1: [v] for i, v in enumerate(growth)}
    out["03_energy", "3"] = [{}, {}, {}, common, {i: [1.0] for i in range(1, 5)}, {}]
    factor = lambda scenario, group: [d.ippu[scenario, y, group] / d.ippu["Baseline", 2024, group] for y in (2030, 2050)]
    row = lambda scenario: {1: [2030, 2050, *factor(scenario, CLINKER), *factor(scenario, "Metal industry"),
                                *factor(scenario, "Chemical industry")]}
    out["03_energy", "2"] = [{}] * 8 + [{}, {}, row("Moderate"), row("Ambitious")]

    years = [(y, demand) for y in (2030, 2040, 2050) for demand in DEMAND]
    rows = []
    for scenario in SCENARIOS:
        row = {i + 1: [d.total(demand, scenario, y)] for i, (y, demand) in enumerate(years)}
        if scenario != "Baseline":
            row.update({7: [d.difference("low", scenario, 2050)], 8: [d.difference("high", scenario, 2050)]})
        rows.append(row)
    every = lambda demand, year: d.cover("all targets met", "Energy", "Official plans and four further targets", demand, year)
    rows.append({**{i + 1: [every(demand, y)] for i, (y, demand) in enumerate(years)},     # a check, not a scenario
                 **{7 + i: [every(demand, 2050) - d.total(demand, "Baseline", 2050)] for i, demand in enumerate(DEMAND)}})
    out["03_energy", "4"] = rows

    rows = []
    for year in (2030, 2050):
        for scenario in ("Baseline", "Moderate", "Ambitious"):
            constant = d.ippu[scenario, year, "all"]
            start = d.ippu["Baseline", 2024, "all"]
            row = {2: [constant, 100 * (constant / start - 1)]}
            for column, demand in ((3, "low"), (4, "high")):
                r = d.common[demand, scenario, year]
                row[column] = [float(r["co2eq_kt_ar5"]), float(r["change_from_2024_percent"])]
            rows.append(row)
    out["04_ippu", "5"] = rows

    rows = []
    for year, (gross, net) in STRATEGY.items():
        row = {1: [gross], 2: [net]}
        for i, (scenario, demand) in enumerate((sc, dm) for sc in ("Official plans", "Combined") for dm in DEMAND):
            value = d.total(demand, scenario, year)
            row[3 + i] = [value, value - gross]
        rows.append(row)
    out["05_strategy_countries", "6"] = rows

    # Tables 7 and S36: coverage by type of target, and what is left if all numerical targets are met
    met = "Official plans and four further targets"
    cases = [(ba, dm, 2050) for dm in DEMAND] + [(met, dm, 2050) for dm in DEMAND]
    rows = []
    for name in ("class A", "class B", "class C", "class D", "class E", "total"):
        value = lambda case, dm, y: d.cover("coverage by class", f"Energy, {name}", case, dm, y)
        row = {2: [value(ba, "low", 2024)], **{4 + i: [value(*x)] for i, x in enumerate(cases)}}
        row[3] = [100.0] if name == "total" else [d.cover("coverage by class", f"Energy, {name}, share", ba, "low", 2024)]
        rows.append(row)
    process = lambda dm, y: d.cover("coverage by class", "IPPU (15 branches), class D", ba, dm, y)
    rows.append({2: [process("low", 2024)], **{4 + i: [process(dm, y)] for i, (_, dm, y) in enumerate(cases)}})
    rows.append({i: [rows[5][i][0] + rows[6][i][0]] for i in (2, 4, 5, 6, 7)})
    out["05_strategy_countries", "7"] = rows

    ways = [(("Transformation\\Electricity generation",), "all"), (("Demand\\Industry",), "all"),
            (("Demand\\Other sectors\\Residential", "Demand\\Other sectors\\Commercial"), "all"),
            (("Non Energy\\Fugitive",), "CH4"), (("Transformation\\Heat production",), "all"), (("Demand\\Transport",), "all"),
            (("Demand\\Energy industries own use",), "all"), (("Non Energy\\Fugitive",), "CO2"),
            (("Demand\\Other sectors\\Agriculture",), "all"), (("Demand\\Other sectors\\Not specified",), "all")]
    rows = [{3 + i: [sum(d.by_source(*x, start, gas) for start in starts)] for i, x in enumerate([(ba, "low", 2024)] + cases)}
            for starts, gas in ways]
    for i, x in enumerate([(ba, "low", 2024)] + cases):   # the groups cover the whole sector
        if abs(sum(r[3 + i][0] for r in rows) - d.cover("coverage by class", "Energy, total", *x)) > 0.001:
            raise ValueError(f"the groups of Table S36 do not add up to the sector: {x}")
    out["supplement", "S36"] = rows

    # S37: compatibility of the documents
    m = d.compatibility
    where = [(y, dm) for y in (2040, 2050) for dm in DEMAND]
    items = ("generation in Official plans", "alternative sources by the official share", "nuclear by the official capacity",
             "nuclear and hydro together", "wind and solar in Official plans", "gas by the official share", "coal left by the shares",
             "coal without CCS after the exit from coal", "coal project, 5.3 GW at 0.6: output",
             "coal project, 5.3 GW at 0.6: output that needs CCS or early closure",
             "capacity factor of 5.3 GW of new coal units at that output",
             "emissions of Official plans", "emissions if new nuclear output replaces coal and not wind and solar")
    out["supplement", "S37"] = [{1 + i: [m[dm, y, item]] for i, (y, dm) in enumerate(where)} for item in items]

    # S38: coal project in the scenarios, 2050
    c = d.check
    out["supplement", "S38"] = [
        {1: [capacity, factor], **{2 + 2 * j + i: [c("coal project limit", f"{capacity} GW at {factor}, {first} first: emissions", sc, dm)]
                                   for j, first in enumerate(("gas gives way", "wind and solar give way")) for i, dm in enumerate(DEMAND)}}
        for sc in ("Official plans", "Low-carbon power", "Combined") for capacity in (5.3, 7.8) for factor in (0.6, 0.7)]

    # S39: elasticity and nuclear output, 2050 (both demand variants use the same elasticity)
    capacities = (("0.0", "0.0"), ("2.4", "18.9"), ("4.8", "37.8"), ("6.0", "47.3"), ("8.4", "66.2"))
    out["supplement", "S39"] = [
        {1: [float(e)], **{2 + i: [c("elasticity and nuclear output", f"elasticity {e}, {gw} GW ({twh} TWh)", sc, "low")]
                           for i, (gw, twh) in enumerate(capacities)}}
        for sc in ("Official plans", "Combined") for e in ("0.200", "0.400", "0.533", "0.816", "1.000", "1.200")]

    # S41: targets of NDC 3.0 for 2035
    ndc = lambda case, item: {1 + i: [d.cover("NDC 3.0 targets met", item, case, dm, y)]
                              for i, (y, dm) in enumerate((y, dm) for y in (2030, 2035, 2040, 2050) for dm in DEMAND)}
    bare = "all targets without methane"
    held = "Energy, wind and solar share held after 2035"
    out["supplement", "S41"] = [ndc("Official plans", "Energy without them"), ndc("Official plans", "Energy"), ndc("Official plans", held),
                                ndc(met, "Energy"), ndc(bare, "Energy"), ndc(bare + " and without the exit from coal", "Energy"),
                                ndc(bare + " and without the exit from coal", held)] + [
        {1: [], 2: [], **{3 + i: [d.cover("nuclear capacity as in BTR2", f"Energy: BTR2: 1.2 GW in 2035, {gw} GW in 2040", case, dm, y)]
                          for i, (y, dm) in enumerate((y, dm) for y in (2035, 2040, 2050) for dm in DEMAND)}}
        for case in ("Official plans", met) for gw in ("2.4", "3.6")]

    # S42: all targets met, other assumptions
    def tested(start, item, demand, block="all targets, assumptions"):
        return [float(r["value"]) for r in d.coverage if r["block"] == block and r["case"].startswith(start)
                and r["item"].startswith(item) and r["demand_variant"].startswith(demand) and r["year"] == "2050"]
    out["supplement", "S42"] = [
        {**{2 + i: tested(x, "lowers", dm) + tested(x, "raises", dm) for i, dm in enumerate(DEMAND)},
         4: [v for dm in DEMAND for v in tested(x, "value at which emissions fall to the level of 2024", dm)]}
        for x in ("Energy demand growth", "GDP growth in 2025", "GDP growth after 2035", "Own use of refining", "Oil production", "Share of coal mining",
                  "Efficiency of thermal", "Efficiency given", "Heat network", "Electricity network")] + [
        {2 + i: [d.cover("all targets, assumptions", side, x, dm) for side in ("favourable", "unfavourable")] for i, dm in enumerate(DEMAND)}
        for x in ("all of them together", "all of them except demand growth")] + [
        {2 + i: tested("no nuclear", "Energy", dm) for i, dm in enumerate(DEMAND)}] + [
        {2 + i: tested(met, f"Energy: {part}, {loss}", dm, "CO2 capture") for i, dm in enumerate(DEMAND)}
        for part in ("electricity only", "electricity and heat of CHP plants") for loss in ("energy for capture", "efficiency lower by 10")] + [
        {2 + i: tested("all of them together and CO2", "favourable", dm) for i, dm in enumerate(DEMAND)}]

    # S40: the demand rule on past data
    past = lambda first, energy, item, dm="": c("demand rule on the past", f"{first}-2024: {energy}, {item}", "", dm, 2024)
    out["supplement", "S40"] = [
        {1: [first, 2024], 2: [past(first, energy, "actual index")],
         **{3 + i: [past(first, energy, "index by the rule", dm)] for i, dm in enumerate(DEMAND)},
         **{5 + i: [past(first, energy, "rule against actual", dm)] for i, dm in enumerate(DEMAND)}}
        for first in (2015, 2017) for energy in ("primary energy", "final energy")]

    # Tables 8 and S20
    others = (0, 20, 40, 60)
    gv = d.gap_values

    def ranges(block, demand, item):
        result = {}
        for i, other in enumerate(others):
            low, high = gv(block, demand, item, other)[::len(gv(block, demand, item, other)) - 1]
            result[2 + i] = [low] if low == high else [low, high]
        return result

    single = lambda block, demand, item: {2 + i: [gv(block, demand, item, o)[0]] for i, o in enumerate(others)}
    index_row = {}
    for i, other in enumerate(others):
        r = next(r for r in d.gap if r["block"] == "demand index" and r["item"].startswith("index at which")
                 and r["year"] == "2050" and r["other_sectors_mt"] == str(other))
        if not r["value"].startswith("none"):
            index_row[2 + i] = [float(r["value"])]
        else:
            index_row[2 + i] = [0.1]
    head = [single("gap", "low", "level left for Energy"),
            single("gap", "low", "gap of Combined"), single("gap", "high", "gap of Combined"),
            single("rate", "low", "average change per year from 2024 to the level"),
            ranges("uniform cut", "low", "all groups"), ranges("uniform cut", "high", "all groups")]
    limits = [ranges("limited groups", demand, f"industry and fugitive emissions cut by at most {p}%")
              for p in (50, 0) for demand in DEMAND]
    tail = [ranges("minimal sets", demand, "smallest number of groups") for demand in DEMAND] + [index_row]
    out["06_gap", "8"] = head + tail
    out["supplement", "S20"] = head + limits + tail

    # Table 10
    ic = d.ippu_country
    rows = []
    for country, year in (("Kazakhstan", 2024), ("Russia", 2024), ("South Africa", 2024), ("Poland", 2022),
                          ("Kyrgyzstan", 2023), ("Azerbaijan", 2024), ("Uzbekistan", 2017)):
        row = {1: [year], 3: [ic[country, "emissions", "2", year] / 1000], 4: [ic[country, "IPPU per person", "2", year]],
               5: [ic[country, "IPPU share of total emissions without LULUCF", "2", year]]}
        for column, start in ((6, 1990), (7, 2000)):
            value = ic.get((country, f"IPPU change since {start}", "2", year))
            row[column] = [value] if value is not None else []
        rows.append(row)
    out["05_strategy_countries", "10"] = rows

    # S14
    p = d.parameter
    el = "Electricity generation\\"
    ht = "Heat production\\"
    of = "Official plans"
    s24 = lambda process, branch="Electricity generation": d.share("high", of, 2024, process, branch)
    chain = lambda scenario, target, ys: [v for y in ys for v in (p(scenario, "process_share", target, y), y)]
    lc = "Low-carbon power"
    three = (2030, 2040, 2050)
    both = lambda process, ys: [v for y in ys for v in (*(p(lc, "process_share", el + process, y, dm) for dm in DEMAND), y)]
    road = "Transport\\Road"
    out["supplement", "S14"] = [
        {2: [s24("Natural gas"), 2024, p(of, "process_share", el + "Natural gas", 2029), 2029]},
        {2: [s24("Wind"), p(of, "process_share", el + "Wind", 2030), s24("Solar"), p(of, "process_share", el + "Solar", 2030),
             2024, 2030, 15]},
        {2: [0, 2034] + [v for y in (2035, 2040, 2050) for v in (*(p(of, "process_share", el + "Nuclear", y, dm) for dm in DEMAND), y)]},
        {2: [s24("Hydro"), 2024, p(of, "process_share", el + "Hydro", 2035), 2035]},
        {2: [50] + [p(of, "process_share", el + x, 2050, demand) for x in ("Wind", "Solar") for demand in DEMAND]},
        {2: [2024, s24("Coal"), 2024, d.share("low", of, 2050, "Coal"), 2050]},
        {2: [2024, s24("Coal", "Heat production"), s24("Natural gas", "Heat production")]},
        {2: chain("Coal to gas", el + "Natural gas", (2035, 2050))},
        {2: chain("Coal to gas", ht + "Natural gas", (2035, 2050))},
        {2: [2040]},
        {2: both("Coal", (2030, 2034)) + chain(lc, el + "Coal", (2035, 2040, 2050))},
        {2: chain(lc, el + "Natural gas", (2030,)) + both("Natural gas", (2035, 2040, 2050))},
        {2: [0, 2034] + both("Nuclear", (2035,)) + chain(lc, el + "Nuclear", (2040,)) + both("Nuclear", (2050,))},
        {2: chain(lc, el + "Wind", three)}, {2: chain(lc, el + "Solar", three)},
        {2: both("Hydro", three)}, {2: [0, 2035] + chain(lc, el + "Hydrogen", (2040, 2050))},
        {2: [v for y in three for v in (p("Efficiency", "intensity_factor", "Residential\\Natural gas", y), y)]},
        {2: [p("Efficiency", "intensity_factor", "Industry\\Chemicals", 2050), 2050]},
        {2: [v for y in (2040, 2045, 2050) for v in (100 * p("Efficiency", "fuel_shift", road, y), y)]},
        {2: [p("Methane", "fugitive_factor", "Oil\\ch4", 2035), 2035, 2050, p("Methane", "fugitive_factor", "Oil\\ch4", 2050),
             p("Methane", "fugitive_factor", "Coal mining surface\\ch4", 2050)]},
        {},
        {2: [p(of, "fugitive_index", "Oil", 2029), 2029]},
        {2: [p(of, "fugitive_coal_link", "Coal mining surface", 2024)]}]

    # S15, S16
    out["supplement", "S15"] = [
        {**{i + 1: [d.difference(demand, scenario, y)] for i, (y, demand) in enumerate(years)},
         7: [d.cumulative("low", scenario)], 8: [d.cumulative("high", scenario)]} for scenario in SCENARIOS[1:]]
    columns = [("low", "Baseline", 2024), ("low", "Baseline", 2050), ("low", "Combined", 2050),
               ("high", "Baseline", 2050), ("high", "Combined", 2050)]
    out["supplement", "S16"] = [{i + 1: [d.sector[(*c, g)]] for i, c in enumerate(columns)} for g in GROUPS] + [
        {i + 1: [d.total(*c)] for i, c in enumerate(columns)}]

    # S17, S18
    c = d.country
    coal, twh = "Coal share of electricity generation", "Electricity generation from coal"
    grid, ghg = "Emissions intensity of electricity generation", "GHG per capita excluding land use"
    out["supplement", "S17"] = [
        {1: [c[x, coal, 2025]], 2: [c[x, grid, 2025]], 3: [c[x, "Wind and solar share of electricity generation", 2025]],
         4: [c[x, ghg, 2024]], 5: [c[x, "Primary energy per unit of GDP", 2022]]} for x in COUNTRIES]
    out["supplement", "S18"] = [
        {**{i + 1: [c[x, name, y] for y in (2000, 2015, 2025)] for i, name in enumerate((coal, twh, grid))},
         4: [c[x, ghg, 2000], c[x, ghg, 2024]]} for x in COUNTRIES]

    # S19 (the two rows of Uzbekistan come from the document only)
    rows = []

    def plan_row(points):
        values = [v for y, v in points for v in (v, y)]
        return {2: values, 3: [100 * (points[-1][1] / points[0][1] - 1)]}

    for series in ("Poland, NECP 2026 with additional measures", "Poland, NECP 2026 with existing measures",
                   "South Africa, JET IP (capacity)", "Russia, General Scheme to 2042"):
        rows.append(plan_row(sorted((y, v) for (name, y), v in d.plans.items() if name == series)))
    rows += [plan_row([(2019, 4.0), (2030, 10.0)]), plan_row([(2019, 2.5), (2030, 1.7)])]
    for scenario in (of, lc):
        for demand in DEMAND:
            rows.append(plan_row([(y, d.twh(demand, scenario, y, "Coal")) for y in (2024, 2030, 2040, 2050)]))
    out["supplement", "S19"] = rows

    # S21
    one = [r for r in d.sensitivity if r["block"] == "one at a time"]
    order = list(dict.fromkeys(r["assumption"] for r in one))
    rows = []
    for assumption in order:
        part = [r for r in one if r["assumption"] == assumption]
        side = lambda name: next(float(r["tested_value"]) for r in part if r["side"] == name)
        row = {1: [side("lowers emissions"), float(part[0]["reference_value"]), side("raises emissions")]}
        if assumption.startswith("GDP growth in 2025-2029"):
            row = {}   # the cell names the variants of the forecast
        for i, (scenario, demand) in enumerate((sc, dm) for sc in (of, "Combined") for dm in DEMAND):
            values = [next((float(r["difference_from_reference"]) for r in part if r["side"] == name and r["scenario"] == scenario
                            and r["demand_variant"].startswith(demand) and r["year"] == "2050"), 0.0)
                      for name in ("lowers emissions", "raises emissions")]
            row[2 + i] = values if any(abs(v) >= 0.05 for v in values) else []
        rows.append(row)
    out["supplement", "S21"] = rows

    # S23, S24
    rows = []
    for country, year in (("Kazakhstan", 2024), ("Russia", 2024), ("South Africa", 2024), ("Poland", 2020),
                          ("Kyrgyzstan", 2023), ("Uzbekistan", 2017)):
        e = lambda code: ic.get((country, "emissions", code, year))
        other = [e(code) for code in ("2.D", "2.E", "2.G", "2.H") if e(code) is not None]
        cells = [e("2"), e("2.A"), e("2.B"), e("2.C"), e("2.F"), sum(other), e("total_excl_lulucf")]
        rows.append({i + 1: [v] if v is not None else [] for i, v in enumerate(cells)})
    out["supplement", "S23"] = rows
    where = [("Kazakhstan", 2024), ("Russia", 2024), ("Poland", 2020), ("Uzbekistan", 2017), ("Kyrgyzstan", 2023)]
    lines = [("emissions", "1.A.2"), ("IPPU plus fuel combustion in industry (2 + 1.A.2)", "2+1.A.2"),
             ("IPPU plus fuel combustion in industry per person", "2+1.A.2"), ("emissions", "1.A.2.a"),
             ("emissions", "2.C.1"), ("share of 2.C.1 in iron and steel", "2.C.1"), ("process CO2 per tonne of clinker", "2.A.1")]
    out["supplement", "S24"] = [
        {i + 1: [ic[country, name, code, year]] if (country, name, code, year) in ic else []
         for i, (country, year) in enumerate(where)} for name, code in lines]

    # Table 9: the extreme cases and the values at which the conclusions stop holding
    cases = [d.sens("extreme case", f"all assumptions {x}", "Combined", dm, side="favourable")
             for x in ("together", "except demand growth") for dm in DEMAND]
    def limits(conclusion, assumption, side, factor=100, demand=DEMAND):
        return [factor * d.limit((conclusion, assumption), dm, side) for dm in demand]
    elasticity, nuclear, side2024 = "Energy demand growth", "Nuclear output", "Combined in 2050 is on the same side"
    strongest, heat = "Low-carbon power is the lowest", "Heat is the largest"
    def all_targets(start, factor=1):
        return [factor * float(r["value"]) for dm in DEMAND for r in d.coverage if r["block"] == "all targets, assumptions" and r["case"].startswith(start)
                and r["item"] == "value at which emissions fall to the level of 2024" and r["demand_variant"].startswith(dm)]
    out["07_sensitivity", "9"] = [
        {2: cases},
        {2: [d.cover("all targets, assumptions", "favourable", "all of them together", dm) for dm in DEMAND]},
        {2: all_targets("Energy demand growth", 100) + [2035] + all_targets("GDP growth after 2035") + all_targets("Efficiency given")}, {}, {2: limits("Official plans in 2050 is above", elasticity, "0")},
        {2: limits(strongest, nuclear, "0") + limits(strongest, "Official plans: alternative sources", "73", 1)},
        {2: limits(heat, "Efficiency given", "90", 1) + limits(heat, nuclear, "0") + [limits(heat, elasticity, "2", demand=("high",))[0] - 100]},
        {2: limits("Full order", nuclear, "0")},
        {2: limits(side2024, "GDP growth after 2035", "0", 1, ("high",)) + [3.0, 2035] + [100 - limits(side2024, elasticity, "0", demand=("high",))[0]]}]

    # S27-S31
    k = d.check
    levers = {r["lever_id"]: float(r["value"].replace(",", ".")) for r in read(METADATA / "energy_scenario_levers_kz.csv")
              if re.fullmatch(r"\d+(?:[.,]\d+)?", r["value"])}
    out["supplement", "S27"] = [
        {2: [-levers[f"K{365 + (y - 2030) // 10}"]],
         **{3 + i: [k("target from 2021", x + ": change from 2021", sc, dm, y)]
            for i, (sc, dm) in enumerate((sc, dm) for sc in ("Baseline", of, "Combined") for dm in DEMAND)}}
        for x, y in ((INTENSITY[0], 2030), (INTENSITY[0], 2040), (INTENSITY[0], 2050), (INTENSITY[1], 2050), (INTENSITY[2], 2050))]
    pairs = [(sc, dm) for sc in ("Baseline", of) for dm in DEMAND]
    series = [("projection", x + ": change from 2008") for x in (INTENSITY[0], INTENSITY[2])]
    series += [("step end", f"{INTENSITY[0]}: change from 2008 without the change of 2013-{y}") for y in (2014, 2015, 2016, 2017)]
    series += [("projection", INTENSITY[2] + ": change from 2008 without the fall of 2013-2015")]
    out["supplement", "S32"] = [{1 + i: [k(*x, sc, dm)] for i, (sc, dm) in enumerate(pairs)} for x in series]
    years = [(y, dm) for y in (2040, 2050) for dm in DEMAND]
    out["supplement", "S33"] = [{1 + i: [d.total(dm, of, y)] for i, (y, dm) in enumerate(years)}] + [
        {1 + i: [k("targets outside the scenario", x, of, dm, y)] for i, (y, dm) in enumerate(years)}
        for x in ("methane", "buildings", "industry", "coal", "methane, buildings and industry", "all four")] + [
        {1 + i: [d.cover("all targets met", f"Energy: {x}", met, dm, y)] for i, (y, dm) in enumerate(years)}
        for x in ("methane target without coal mines", "buildings counted from 2024",
                  "buildings per floor area, constant area per person", "buildings per floor area, area per person on its trend",
                  "industry, output as in the IPPU model",
                  "both targets for buildings, constant area, and industry output as in the IPPU model",
                  "without the exit from coal (conditional target)")] + [
        {1 + i: [d.cover("NDC 3.0 targets met", "Energy", x, dm, y)] for i, (y, dm) in enumerate(years)}
        for x in ("all targets without methane", "all targets without methane and without the exit from coal")]
    out["supplement", "S34"] = [{2: [levers[f"K{a}"]], 3: [levers[f"K{a + 1}"]]} for a in (383, 385, 387, 409, 411, 413)] + [
        {2 + i: [d.total(dm, sc, y) for dm in DEMAND] for i, y in enumerate((2030, 2040))} for sc in ("Baseline", of, "Combined")] + [
        {2: [levers["K389"]], 3: [levers["K390"]]}, *({2: [levers[f"K{a}"]], 3: [levers[f"K{a + 1}"]]} for a in (415, 417, 419)),
        {2 + i: [float(d.common[dm, "Baseline", y]["co2eq_kt_ar5"]) / 1000 for dm in DEMAND] for i, y in enumerate((2030, 2040))}]
    rows = []
    for scenario in (of, lc, "Combined"):
        row = {1 + 2 * i + j: [k("nuclear", item, scenario, dm)] for i, dm in enumerate(DEMAND)
               for j, item in enumerate(("output", "capacity at a factor of 0.9"))}
        if scenario != of:
            row |= {5 + 2 * i + j: [k("nuclear", f"emissions with 2.4 GW, {fuel} for the rest", scenario, dm)]
                    for i, dm in enumerate(DEMAND) for j, fuel in enumerate(("coal", "gas"))}
        rows.append(row)
    out["supplement", "S30"] = [{1 + i: [k("natural gas", "use", sc, dm)] for i, dm in enumerate(DEMAND)} for sc in SCENARIOS]
    out["supplement", "S31"] = [
        {1 + i: [k("Moderate and 2.A.4", f"{x}: change from 2024", "Moderate", dm)] for i, dm in enumerate(DEMAND)} for x in CARBONATES]
    out["supplement", "S28"] = rows
    out["supplement", "S29"] = [
        {**{1 + i: [d.total(dm, sc, 2050)] for i, dm in enumerate(DEMAND)}, 3: [k("elasticity 0.14", "emissions", sc, "low")],
         4: [k("elasticity 1.08", "emissions", sc, "low")],
         **{5 + i: [k("fuel split: heat at 75%", "total", sc, dm)] for i, dm in enumerate(DEMAND)},
         **{7 + i: [k("fuel split: equal efficiency", "total", sc, dm)] for i, dm in enumerate(DEMAND)}} for sc in SCENARIOS]
    return out


def check_tables(texts, expected):
    problems, cells = [], 0
    for (stem, name), rows in expected.items():
        for language in ("ru", "en"):
            text = texts.get((stem, language))
            if text is None:
                continue
            label = f"{stem} ({language}), Table {name}"
            found = table(text, name, language == "en")
            if found is None:
                problems.append(f"{label}: caption not found")
                continue
            if len(found) != len(rows):
                problems.append(f"{label}: {len(found)} rows, {len(rows)} expected")
                continue
            for cells_text, row in zip(found, rows):
                for column, values in row.items():
                    cells += 1
                    printed = tokens(cells_text[column]) if column < len(cells_text) else []
                    ok = len(printed) == len(values) and all(same(v, dec, x) for (v, dec, _), x in zip(printed, values))
                    if not ok:
                        shown = ", ".join(f"{x:.4g}" if abs(x) < 1000 else f"{x:.1f}" for x in values) or "no value"
                        problems.append(f"{label}, row '{cells_text[0][:35]} / {cells_text[1][:25]}', column {column + 1}: "
                                        f"text '{cells_text[column][:60]}', CSV {shown}")
    return cells, problems


# --------------------------------------------------------------------------
# Key claims of the text: file -> [(name, value, decimals)]
# --------------------------------------------------------------------------

def key_claims(d):
    claims = defaultdict(list)
    of, co, lc, ba = "Official plans", "Combined", "Low-carbon power", "Baseline"
    h, base = d.energy_history, d.annual["Baseline (high demand)", 2024]
    total_ippu, model_ippu = d.ippu_history[2024], d.ippu[ba, 2024, "all"]

    def add(stem, name, *values, decimals=1):
        claims[stem].extend((name, abs(v), decimals) for v in values)

    def pair(stem, name, function, decimals=1):
        add(stem, name, *(function(demand) for demand in DEMAND), decimals=decimals)

    reconciliation = max(abs(float(r["diff_pct"])) for r in read(RECONCILIATION / "recalculated" / "leap_scenario_reconciliation_2024_2050.csv")
                         if r["group"] == "total")

    # 02 Methods
    m = "02_methods_common"
    add(m, "Energy model and inventory", 1000 * base, h[2024, "1"], total_ippu, model_ippu)
    add(m, "Energy coverage, %", 100000 * base / h[2024, "1"], decimals=2)
    add(m, "IPPU coverage, %", 100 * model_ippu / total_ippu)
    add(m, "2.C outside the model", float(d.ippu_shares[2024, "2.C"]["emissions_kt_co2eq_ar5"]) - d.ippu[ba, 2024, "Metal industry"])
    add(m, "pellets, % of the boundary", 100 * 363.8 / model_ippu)
    branch = {r["process"] for r in read(PROCESSED / "leap_ippu_scenario_results_2024_2050_crt2026.csv")}
    largest = sorted((100 * d.ippu[ba, 2024, x] / model_ippu for x in branch), reverse=True)[:4]
    add(m, "four largest IPPU branches, %", *largest)
    carbonates = {r["category_code"]: float(r["co2_kt"]) for r in read(PROCESSED / "crt_2a4_subcategories_1990_2024_crt2026.csv")
                  if r["inventory_year"] == "2024" and r["co2_kt"][:1].isdigit()}
    add(m, "limestone and dolomite, % of 2.A.4", 100 * carbonates["2.A.4.d"] / carbonates["2.A.4"])
    index = lambda demand: float(d.common[demand, ba, 2050]["activity_index_vs_2024"])
    pair(m, "common growth, % per year", lambda x: per_year(1, index(x), 26))
    growth = next(float(r["cagr_pct"]) for r in read(PROCESSED / "leap_ippu_historical_activity_growth_2012_2024_crt2026.csv")
                  if r["process"].startswith("Physical-output index 2012-2024"))
    add(m, "physical output 2012-2024, % per year", growth)
    add(m, "Strategy levels", *(v for level in STRATEGY.values() for v in level))
    add(m, "Energy 1990", h[1990, "1"] / 1000)
    add(m, "largest LEAP/Python difference, Energy totals, %", reconciliation, decimals=3)
    process = max(abs(float(r["diff_pct"])) for r in read(RECONCILIATION / "recalculated" / "leap_scenario_reconciliation_2024_2050.csv"))
    add(m, "largest LEAP/Python difference, process rows, %", process, decimals=3)
    ippu_difference = max(abs(float(r["diff_pct"])) for r in read(RECONCILIATION / "leap_ippu_scenario_reconciliation_2024_2050.csv"))
    if ippu_difference <= 0.001:   # the text says "not more than 0.001%"
        add(m, "bound of the LEAP/Python difference, IPPU, %", 0.001, decimals=3)

    # 03 Energy
    e = "03_energy"
    parameters = [r for r in d.parameters]
    add(e, "Energy 2024", base)
    add(e, "generation in 2024, TWh", d.twh("low", ba, 2024))
    add(e, "shares in 2024, %", d.share("low", ba, 2024, "Coal"), d.share("low", ba, 2024, "Natural gas"),
        d.share("low", ba, 2024, "Coal", "Heat production"))
    add(e, "coal link, %", 100 * d.parameter(of, "fugitive_coal_link", "Coal mining surface", 2024), decimals=2)
    add(e, "efficiency of heat and electricity, %", *(d.check("plant types", x, year=2024) for x in (
        "efficiency of heat production", "efficiency of electricity generation from fuel")), decimals=2)
    for start in ("Electricity network losses", "Heat network losses"):
        value = {float(r["reference_value"]) for r in d.sensitivity if r["block"] == "one at a time" and r["assumption"].startswith(start)}
        add(e, start, *value, decimals=2)
    for process in ("Natural gas", "Nuclear", "Coal"):   # the other shares are in Table S14
        pair(e, f"Low-carbon power 2050, {process}", lambda x: d.parameter(lc, "process_share", "Electricity generation\\" + process, 2050, x))
    add(e, "motor fuel replaced 2050, %", 100 * d.parameter("Efficiency", "fuel_shift", "Transport\\Road", 2050))
    pair(e, "Baseline 2030", lambda x: d.total(x, ba, 2030))
    pair(e, "Baseline 2050", lambda x: d.total(x, ba, 2050))
    pair(e, "Baseline 2050, change %", lambda x: 100 * (d.total(x, ba, 2050) / base - 1))
    pair(e, "Baseline growth", lambda x: d.total(x, ba, 2050) - base)
    sec = lambda x, sc, g, y=2050: d.sector[x, sc, y, g]
    power = lambda x, sc, y=2050: sec(x, sc, GROUPS[0], y) + sec(x, sc, GROUPS[1], y)
    pair(e, "Baseline growth of power and heat", lambda x: power(x, ba) - power(x, ba, 2024))
    pair(e, "Baseline growth of transport", lambda x: sec(x, ba, "Transport") - sec(x, ba, "Transport", 2024))
    pair(e, "Official plans 2030", lambda x: d.total(x, of, 2030))
    pair(e, "Official plans 2050", lambda x: d.total(x, of, 2050))
    pair(e, "Official plans 2050, change %", lambda x: 100 * (d.total(x, of, 2050) / base - 1))
    add(e, "Baseline 2050, high minus low", d.total("high", ba, 2050) - d.total("low", ba, 2050))
    add(e, "Official plans, coal share 2050", d.share("low", of, 2050, "Coal"))
    pair(e, "Official plans, generation 2050", lambda x: d.twh(x, of, 2050))
    add(e, "power emissions 2024", sec("low", ba, GROUPS[0], 2024))
    pair(e, "Official plans, power emissions 2050", lambda x: sec(x, of, GROUPS[0]))
    rest = lambda x: d.total(x, of, 2050) - sec(x, of, GROUPS[0])
    pair(e, "Official plans, other emissions 2050", rest)
    for scenario in SCENARIOS[1:]:
        pair(e, f"{scenario}, difference 2050", lambda x: d.difference(x, scenario, 2050))
    pair(e, "power emissions, Baseline 2050", lambda x: sec(x, ba, GROUPS[0]))
    pair(e, "power emissions, Low-carbon power 2050", lambda x: sec(x, lc, GROUPS[0]))
    pair(e, "Low-carbon power 2050, change %", lambda x: 100 * (d.total(x, lc, 2050) / base - 1))
    pair(e, "Low-carbon power, difference 2030", lambda x: d.difference(x, lc, 2030))
    pair(e, "Low-carbon power, coal 2030, %", lambda x: d.share(x, lc, 2030, "Coal"))
    transport = lambda x, sc: sec(x, ba, "Transport") - sec(x, sc, "Transport")
    pair(e, "Efficiency, transport", lambda x: transport(x, "Efficiency"))
    pair(e, "Efficiency, added power emissions", lambda x: sec(x, "Efficiency", GROUPS[0]) - sec(x, ba, GROUPS[0]))
    pair(e, "Combined 2050", lambda x: d.total(x, co, 2050))
    pair(e, "Combined 2050, change %", lambda x: 100 * (d.total(x, co, 2050) / base - 1))
    add(e, "Combined, maximum at high demand", max(v for (name, _), v in d.annual.items() if name == "Combined (high demand)"))
    for group in GROUPS[:2]:
        pair(e, f"Combined minus Baseline, {group}", lambda x: sec(x, ba, group) - sec(x, co, group))
    for group in GROUPS[:2]:
        pair(e, f"Combined 2050, {group}", lambda x: sec(x, co, group))
    k = d.check
    pair(e, "Combined, heat and electricity 2050", lambda x: power(x, co))
    pair(e, "Combined, heat and electricity, % (about 44)", lambda x: 100 * power(x, co) / d.total(x, co, 2050), decimals=0)
    pair(e, "Official plans, nuclear output 2050, TWh", lambda x: d.twh(x, of, 2050, "Nuclear"))
    pair(e, "Official plans, nuclear capacity 2050, GW", lambda x: k("nuclear", "capacity at a factor of 0.9", of, x))
    add(e, "historical elasticity 2010-2024", k("historical elasticity", "2010-2024", year=2024), decimals=2)
    add(e, "historical elasticity 2015-2024", k("historical elasticity", "2015-2024", year=2024), decimals=2)
    add(e, "heat emissions 2024", sec("low", ba, GROUPS[1], 2024))
    add("supplement", "boiler houses, heat and fuel, PJ", *(k("boiler houses", x, year=2024) for x in ("heat output", "fuel input")))
    add("supplement", "boiler houses, efficiency and share of heat, %", *(k("boiler houses", x, year=2024) for x in ("efficiency", "share of heat output")), decimals=0)
    add(e, "primary energy in 2025, %", k("growth in 2025", "primary energy", "official", year=2025),
        *(k("growth in 2025", "primary energy", ba, x, 2025) for x in DEMAND))
    pair(e, "Coal to gas, natural gas 2050", lambda x: k("natural gas", "use", "Coal to gas", x))
    add(e, "natural gas 2024", k("natural gas", "use", year=2024))
    pair(e, "Combined, natural gas 2050", lambda x: k("natural gas", "use", co, x))
    for first in (2016, 2017, 2018):
        add("supplement", f"historical elasticity {first}-2024", k("historical elasticity", f"{first}-2024", year=2024), decimals=2)
    pair(e, "Official plans, primary energy intensity from 2021", lambda x: k("target from 2021", INTENSITY[0] + ": change from 2021", of, x))
    if not (k("target from 2021", INTENSITY[0] + ": change from 2021", of, "low") < -35 < k("target from 2021", INTENSITY[0] + ": change from 2021", of, "high")):
        raise ValueError("the text says that Official plans meets the target of 35% only under low demand")
    pair(e, "Official plans, emissions at the energy intensity target", lambda x: k("target from 2021", "emissions at that elasticity", of, x), decimals=0)
    effect = lambda block, sc, x: k(block, "total", ba, x) - k(block, "total", sc, x)
    pair(e, "Low-carbon power, effect with a heat efficiency of 75%", lambda x: effect("fuel split: heat at 75%", lc, x))
    for block in ("fuel split: heat at 75%", "fuel split: equal efficiency", "fuel split: plant types"):
        for x in DEMAND:
            order = [effect(block, sc, x) for sc in (lc, of, "Coal to gas", "Efficiency", "Methane")]
            if order != sorted(order, reverse=True) or order != sorted(set(order), reverse=True):
                raise ValueError(f"the text says that the order of the groups is the same in all splits: {block}, {x}: {order}")
    cases = [(sc, x) for sc in (lc, co) for x in DEMAND]
    ends = lambda values: (min(values), max(values))
    hydro = lambda item, year: ends([k("hydro and hydrogen", item, sc, x, year) for sc, x in cases])
    rise = lambda year: ends([k("hydro and hydrogen", f"emissions with the hydro output of 2024 and no hydrogen, {fuel} instead", sc, x, year)
                              - k("hydro and hydrogen", "emissions in the scenario", sc, x, year) for sc, x in cases for fuel in ("coal", "natural gas")])
    add(e, "hydro output 2030, TWh", *hydro("Hydro output", 2030), k("hydro and hydrogen", "hydro output", year=2024))
    if hydro("Hydrogen output", 2030) != (0.0, 0.0):
        raise ValueError("the text says that there is no hydrogen output in 2030")
    for x in DEMAND:
        single = {sc: d.total(x, sc, 2030) for sc in SCENARIOS[1:-1]}
        if max(single, key=single.get) != lc:
            raise ValueError("the text says that Low-carbon power gives the smallest effect of the single scenarios in 2030")
    compat = d.compatibility
    pair(e, "Official plans, wind and solar 2050, TWh", lambda x: compat[x, 2050, "wind and solar in Official plans"])
    pair(e, "Official plans if nuclear output replaces coal, 2050", lambda x: compat[x, 2050, "emissions if new nuclear output replaces coal and not wind and solar"])
    add(e, "official nuclear output, TWh", *(k("official nuclear", "output at a capacity factor of 0.9", year=y) for y in (2040, 2050)),
        k("nuclear", "output of 2.4 GW at a capacity factor of 0.9", year=2035))
    for energy in ("primary", "final"):
        pair(e if energy == "primary" else "supplement", f"demand rule on 2015-2024, {energy} energy, %", lambda x: k("demand rule on the past", f"2015-2024: {energy} energy, rule against actual", "", x, 2024))
    add(e, "official nuclear capacity, GW", *(k("official nuclear", "official capacity", year=y) for y in (2040, 2050)))
    for year in (2040, 2050):
        for x in DEMAND:
            if k("official nuclear", "hydro and official nuclear output", of, x, year) >= k("official nuclear", "alternative sources in the scenario, output", of, x, year):
                raise ValueError("official nuclear capacity would change the emissions of Official plans")
    t = "supplement"
    for y in (2040, 2050):
        add(t, f"official nuclear output {y}, TWh", k("official nuclear", "output at a capacity factor of 0.9", year=y))
        for item in ("hydro and official nuclear output", "alternative sources in the scenario, output"):
            pair(t, f"{item} {y}", lambda x: k("official nuclear", item, of, x, y))
    pair(t, "alternative sources in Official plans 2040, %", lambda x: k("official nuclear", "alternative sources in the scenario", of, x, 2040), decimals=0)
    pair(t, "nuclear capacity in Combined 2040", lambda x: k("official nuclear", "nuclear capacity in the scenario", co, x, 2040))
    official = lambda sc, x, y, fuel: k("official nuclear", f"emissions with official capacity, {fuel} for a shortfall", sc, x, y)
    pair(t, "Combined 2040 with official nuclear capacity", lambda x: official(co, x, 2040, "gas"))
    for sc in (co, lc):
        add(t, f"{sc} 2050 with official nuclear capacity", official(sc, "low", 2050, "coal"), official(sc, "high", 2050, "gas"), official(sc, "high", 2050, "coal"))
    add(t, "hydrogen output 2040, TWh", *hydro("Hydrogen output", 2040))
    add(t, "hydro output 2030 and 2040, TWh", hydro("Hydro output", 2030)[1], hydro("Hydro output", 2040)[1])
    for y in (2030, 2040, 2050):
        add(t, f"without new hydro and hydrogen, {y}", *rise(y))
    for block in ("fuel split: heat at 75%", "fuel split: equal efficiency"):
        for sc in (lc, of, "Coal to gas", "Efficiency", "Methane"):
            pair(t, f"{block}, effect of {sc}", lambda x: effect(block, sc, x))
    for group in GROUPS[:2]:
        pair(t, f"equal efficiency, {group} in Combined", lambda x: k("fuel split: equal efficiency", group, co, x))
    for first, energy in ((2015, "primary"), (2017, "primary"), (2015, "final"), (2017, "final")):
        pair(t, f"demand rule on {first}-2024, {energy} energy, %", lambda x: k("demand rule on the past", f"{first}-2024: {energy} energy, rule against actual", "", x, 2024))
    cover = lambda text, sc, x, y: k("limits and cover", f"emissions: {text}", sc, x, y)
    pair(t, "Combined 2030, gas for the missing output before 2035", lambda x: cover("gas instead of coal before 2035", co, x, 2030))
    pair(t, "Combined 2050, coal for the missing output from 2035", lambda x: cover("coal instead of gas from 2035", co, x, 2050))
    met = "Official plans and four further targets"
    add(t, "plant types, efficiency, %", *(k("plant types", x, year=2024) for x in (
        "efficiency of CHP plants, electricity and heat together", "efficiency of heat production", "efficiency of electricity generation from fuel")))
    add(t, "historical elasticity by first year", *(k("historical elasticity", f"{y}-2024", year=2024) for y in (2014, 2016, 2017, 2018, 2020)), decimals=2)
    add(t, "energy intensity 2024 from 2021", *(k("target from 2021", x + ": change from 2021", year=2024) for x in INTENSITY))
    pair(t, "largest elasticity within the target from 2021", lambda x: k("target from 2021", "largest elasticity that meets the target", of, x), decimals=2)
    pair(t, "emissions at that elasticity", lambda x: k("target from 2021", "emissions at that elasticity", of, x))
    pair(t, "coal output of Official plans 2040, TWh", lambda x: k("Official plans, coal output", "coal", of, x, 2040))
    lever = {r["lever_id"]: r["value"] for r in read(METADATA / "energy_scenario_levers_kz.csv")}
    add(t, "coal output in the transparency report 2040, TWh", float(lever["K394"]))
    pair(e, "Combined, nuclear capacity 2050", lambda x: k("nuclear", "capacity at a factor of 0.9", co, x))
    add("supplement", "coal and gas per unit of output, %", *(k("coal and gas", f"emissions avoided per unit of output, {x}", year=2024)
                                                   for x in ("equal efficiency", "coal 40%, gas 55% (illustrative)")))
    add(e, "Combined, fuel of heat 2050, %", d.share("low", co, 2050, "Coal", "Heat production"))
    add(e, "power and heat 2024", power("low", ba, 2024))
    add(e, "wind and solar in Low-carbon power 2050, %",
        sum(d.parameter(lc, "process_share", "Electricity generation\\" + x, 2050) for x in ("Wind", "Solar")))
    add("supplement", "parameter rows", len(parameters), decimals=0)
    add("supplement", "parameter rows with an author assumption", sum("author assumption" in r["basis"] for r in parameters), decimals=0)

    # 04 IPPU
    i = "04_ippu"
    years = {y: v / 1000 for (y, code), v in h.items() if code == "1"}
    add(i, "Energy 1990, lowest, highest, 2024", years[1990], min(years.values()), max(years.values()), years[2024])
    add(i, "Energy, change since 1990, %", 100 * (years[2024] / years[1990] - 1))
    add(i, "1.A.1.a 2024", h[2024, "1.A.1.a"] / 1000, 100 * h[2024, "1.A.1.a"] / h[2024, "1"])
    add(i, "Energy, fall since 2018", years[2018] - years[2024])
    add(i, "1.A.5 in 2018 and 2024", h[2018, "1.A.5"] / 1000, h[2024, "1.A.5"] / 1000)
    add(i, "1.A.5 share 2024, %", 100 * h[2024, "1.A.5"] / h[2024, "1"])
    ih = d.ippu_history
    add(i, "IPPU 1990, 1996, 2024", ih[1990], ih[1996], ih[2024])
    add(i, "IPPU lowest and highest, Mt", min(ih.values()) / 1000, max(ih.values()) / 1000)
    add(i, "IPPU change since 1990 and 2023, %", 100 * (ih[2024] / ih[1990] - 1), 100 * (ih[2024] / ih[2023] - 1))
    share = lambda y, code: float(d.ippu_shares[y, code]["share_of_total_ippu_percent"])
    add(i, "IPPU category shares, %", share(1990, "2.C"), share(2024, "2.C"), share(1990, "2.A"), share(2024, "2.A"), share(2024, "2.F"))
    old = {int(r["inventory_year"]): r for r in read(PROCESSED / "crt_2025_vs_crt_2026_total_ippu_comparison_1990_2023_crt2026.csv")
           if r["category_code"] == "2"}
    add(i, "recalculation 1990 and 2023, %", *(float(old[y]["total_difference_percent_of_crt2025"]) for y in (1990, 2023)))
    bases = [abs(float(r["difference_percent"])) for r in read(PROCESSED / "leap_ippu_scenarios_two_bases_2030_2050_crt2026.csv")
             if r["scenario"] != ba]
    add(i, "two bases, %", min(bases), max(bases))
    for scenario in ("Moderate", "Ambitious"):
        value = d.ippu[scenario, 2050, "all"]
        add(i, f"{scenario} 2050", value, decimals=0)
        add(i, f"{scenario} 2050, change %", 100 * (value / model_ippu - 1))
        add(i, f"{scenario} 2050, avoided", d.ippu[ba, 2050, "Metal industry"] - d.ippu[scenario, 2050, "Metal industry"], model_ippu - value)
        pair(i, f"{scenario}, common growth, change %", lambda x: float(d.common[x, scenario, 2050]["change_from_2024_percent"]))
        add(i, f"{scenario}, growth that keeps 2024, % per year", per_year(value, model_ippu, 26))
    add(i, "IPPU 2024", model_ippu, decimals=0)
    pair(i, "2.A.4 in Ambitious 2050, %", lambda x: 100 * d.carbonates[x] / float(d.common[x, "Ambitious", 2050]["co2eq_kt_ar5"]))
    pair(i, "Baseline 2050, common growth", lambda x: float(d.common[x, ba, 2050]["co2eq_kt_ar5"]), decimals=0)
    add(i, "Ambitious, high demand, maximum", max(v for k, v in d.common_annual.items() if k[:2] == ("high", "Ambitious")), decimals=0)
    pair(i, "common growth, % per year", lambda x: per_year(1, index(x), 26))
    for dm in DEMAND:
        values = [d.check("Moderate and 2.A.4", f"{x}: change from 2024", "Moderate", dm) for x in CARBONATES[1:]]
        add(i, "Moderate under other assumptions about 2.A.4, lowest and highest, %", min(values), max(values))

    # 05 Strategy and countries
    c = "05_strategy_countries"
    for year in (2040, 2050):
        pair(c, f"Combined above the Strategy, {year}", lambda x: d.total(x, co, year) - STRATEGY[year][0])
    for scenario in (of, co):
        pair(c, f"{scenario} 2030 with the other sectors of 2020", lambda x: d.total(x, scenario, 2030) + 70.4)
    add("supplement", "direct emissions of electricity, g/kWh", *(d.check(f"fuel split: {x}", "emissions of electricity per kWh", year=2024)
                                                       for x in ("equal efficiency", "heat at 75%", "plant types")), decimals=0)
    ember = d.country["Poland", "Electricity generation from coal", 2025]
    for name, last in (("existing", 2030), ("additional", 2030)):
        plan = {y: d.plans[f"Poland, NECP 2026 with {name} measures", y] for y in (2025, last)}
        add(c, f"Poland, {name} measures", *plan.values())
        add(c, f"Poland, {name} measures, change to 2030, %", 100 * (plan[2030] / plan[2025] - 1), 100 * (plan[2030] / ember - 1), decimals=0)
    add(c, "Poland, coal generation in Ember", ember)
    add(c, "Strategy, change 2030-2050", STRATEGY[2030][0] - STRATEGY[2050][0])
    pair(c, "Official plans, change 2030-2050", lambda x: d.total(x, of, 2050) - d.total(x, of, 2030))
    pair(c, "Official plans against the Strategy, times", lambda x: d.total(x, of, 2050) / STRATEGY[2050][0])
    pair(c, "Combined against the Strategy, times", lambda x: d.total(x, co, 2050) / STRATEGY[2050][0])
    coal = "Coal share of electricity generation"
    add(c, "coal shares 2025, %", *(d.country[x, coal, 2025] for x in COUNTRIES[:4]))
    ghg = "GHG per capita excluding land use"
    add(c, "GHG per person", *(d.country[x, ghg, 2024] for x in ("Kazakhstan", "World", "Russia")))
    add("supplement", "Uzbekistan, coal share", d.country["Uzbekistan", coal, 2025])
    add(c, "Kazakhstan, coal share since 2000", d.country["Kazakhstan", coal, 2000] - d.country["Kazakhstan", coal, 2025])
    add(c, "Kazakhstan, coal generation", *(d.country["Kazakhstan", "Electricity generation from coal", y] for y in (2000, 2025)))
    add(c, "Poland 2040", d.plans["Poland, NECP 2026 with existing measures", 2040])
    pair(c, "Low-carbon power, coal output 2030, %", lambda x: 100 * (d.twh(x, lc, 2030, "Coal") / d.twh(x, lc, 2024, "Coal") - 1))
    ic = d.ippu_country
    add(c, "IPPU per person", ic["Kazakhstan", "IPPU per person", "2", 2024], ic["Russia", "IPPU per person", "2", 2024], decimals=2)
    add(c, "IPPU share of emissions, %", *(ic[x, "IPPU share of total emissions without LULUCF", "2", 2024]
                                          for x in ("Kazakhstan", "Azerbaijan", "Russia")))
    add(c, "metals in IPPU, %", *(ic[x, "category share of IPPU", "2.C", y]
                                 for x, y in (("Kazakhstan", 2024), ("South Africa", 2024), ("Russia", 2024), ("Poland", 2020))))

    # 3.7 Coverage, sufficiency and compatibility of the targets
    for name in "ABCDE":
        add(c, f"class {name} in 2024, %", d.cover("coverage by class", f"Energy, class {name}, share", ba, "low", 2024))
    heat = ("heat counted as covered", "heat covered in the part used by buildings and industry")
    add(c, "sources with a target, other readings of heat, %",
        *(d.cover("readings of heat", x + ": sources with a target to 2050", ba, "low", 2024) for x in heat))
    energy_met = lambda x, y=2050: d.cover("all targets met", "Energy", met, x, y)
    pair(c, "all targets, Energy 2050", energy_met)
    pair(c, "all targets, Energy above the Strategy", lambda x: energy_met(x) - STRATEGY[2050][0])
    for year in (2030, 2040, 2050):
        pair(c, f"all targets, Energy and IPPU {year}", lambda x: d.cover("all targets met", "Energy and IPPU without new measures", met, x, year))
    pair(c, "all targets, Energy and IPPU in Ambitious 2050", lambda x: d.cover("all targets met", "Energy and IPPU in Ambitious", met, x))
    pair(c, "without a target of their own, Baseline 2050", lambda x: d.cover("remainder without targets", "Energy, classes C, D and E", ba, x))
    pair(c, "without a target, heat and methane covered, 2050", lambda x: d.cover("remainder without targets", "Energy, classes D and E (heat and methane counted as covered)", ba, x))
    capture = lambda x, part, loss: d.cover("CO2 capture", f"Energy: {part}, {loss}", met, x)
    without, ten = "energy for capture not counted", "efficiency lower by 10 points"
    power, plants = "electricity only", "electricity and heat of CHP plants"
    pair(c, "all targets and capture at power plants", lambda x: capture(x, power, without))
    pair(c, "all targets and capture at power and CHP plants", lambda x: capture(x, plants, without))
    pair(c, "the same with energy for capture", lambda x: capture(x, plants, ten))
    case = lambda x, item, start: d.cover("all targets, assumptions", item, start, x)
    best = "all of them together and CO2 capture at power and CHP plants"
    pair(c, "all favourable assumptions and capture", lambda x: case(x, "favourable", best))
    reading = lambda x, name: d.cover("all targets met", f"Energy: {name}", met, x)
    dry = "buildings per floor area, constant area per person"
    ippu_index = "industry, output as in the IPPU model"
    low = [r for r in d.coverage if r["block"] == "all targets, assumptions" and r["demand_variant"].startswith("low") and r["year"] == "2050"]
    single = lambda start: next(float(r["value"]) for r in low if r["case"].startswith(start) and r["item"].startswith("lowers"))
    add(c, "all targets, low demand, single assumptions", reading("low", dry), reading("low", ippu_index), single("GDP growth after 2035"), single("Efficiency given"))
    if max(reading("low", dry), reading("low", ippu_index), single("GDP growth after 2035"), single("Efficiency given")) >= base:
        raise ValueError("the text says that under low demand these cases are below the level of 2024")
    high = [float(r["value"]) for r in d.coverage if r["block"] == "all targets, assumptions" and r["demand_variant"].startswith("high")
            and r["year"] == "2050" and r["item"].startswith(("lowers", "raises"))] + [reading("high", dry), reading("high", ippu_index)]
    if min(high) <= base:
        raise ValueError("the text says that under high demand single assumptions keep Energy above the level of 2024")
    every_value = [float(r["value"]) for r in d.coverage if r["year"] == "2050" and r["unit"].startswith("Mt") and (
        r["block"] == "robustness" and r["item"] == "all targets met in 2050, Energy" or r["block"] == "all targets met" and r["item"].startswith("Energy: ")
        or r["block"] == "CO2 capture" and r["item"].startswith("Energy") or r["block"] == "all targets, assumptions" and not r["item"].startswith("value"))]
    if min(every_value) <= STRATEGY[2050][0]:
        raise ValueError("the text says that the level of 135.8 Mt is exceeded in every tested case")
    quota = lambda item, dm="low", y=2024: d.cover("emissions trading, upper bound", item, ba, dm, y)
    add(c, "class D without the sources under the trading limit, %", quota("class D, share"), quota("class D without them, share"))
    add("supplement", "sources under the trading limit, Mt", quota("own use of energy industries"), quota("CO2 of fugitive emissions and flares"))
    pair("supplement", "class D without them in 2050, %", lambda x: quota("class D without them, share", x, 2050))
    btr = lambda x, y, item="Energy", gw="2.4": d.cover("nuclear capacity as in BTR2", f"{item}: BTR2: 1.2 GW in 2035, {gw} GW in 2040", of, x, y)
    pair(c, "nuclear as in BTR2, low-carbon share 2035, %", lambda x: btr(x, 2035, "low-carbon share"))
    pair("supplement", "nuclear as in BTR2, low-carbon share 2040, %", lambda x: btr(x, 2040, "low-carbon share"))
    pair(c, "nuclear as in BTR2, more emissions in 2035", lambda x: btr(x, 2035) - d.total(x, of, 2035))
    rule = lambda x, y, measure: (d.cover("mix and demand", "Energy: mix found again", measure, x, y)
                                  - d.cover("mix and demand", "Energy: wind and solar shares of the scenario", measure, x, y))
    pair("supplement", "rule of the mix, industry 2040", lambda x: rule(x, 2040, "industry"))
    for y in (2040, 2045):
        pair("supplement", f"rule of the mix, buildings and industry {y}", lambda x: rule(x, y, "buildings and industry"))
    tested = [float(r["value"]) for r in d.coverage if r["block"] == "robustness" and r["item"] == "all targets met in 2050, Energy"]
    ndc = lambda x, item, year=2035, case=of: d.cover("NDC 3.0 targets met", item, case, x, year)
    share = lambda x, item, case=of: d.cover("NDC 3.0 shares in 2035", item, case, x, 2035)
    pair(c, "Official plans, wind and solar 2035, %", lambda x: share(x, "wind and solar"))
    pair(c, "Official plans, low-carbon sources 2035, %", lambda x: share(x, "wind, solar, hydro and nuclear"))
    pair(c, "Official plans with the 2035 shares, change in 2035", lambda x: -ndc(x, "Energy: change"))
    firm = lambda x: ndc(x, "Energy", 2050, "all targets without methane and without the exit from coal")
    pair(c, "all targets without the conditional ones 2050", firm)
    pair("08_discussion_conclusion", "all targets without the conditional ones 2050", firm)
    pair("00_front_matter", "all targets without the conditional ones 2050", firm, decimals=0)
    for place in ("00_front_matter", "08_discussion_conclusion"):
        add(place, "all targets and capture, range", capture("low", plants, without), capture("high", plants, ten), decimals=0)
    pair("supplement", "Official plans, wind, solar and hydro 2035, %", lambda x: share(x, "wind, solar and hydro"))
    pair("supplement", "missing to 20% in 2035, TWh", lambda x: share(x, "wind and solar missing to the renewable target"))
    pair("supplement", "all targets, wind and solar 2035, %", lambda x: share(x, "wind and solar", met))
    add("supplement", "wind and solar output after 2035, low demand, TWh", *(ndc("low", "Energy: wind and solar", y) for y in (2035, 2050)))
    for x in DEMAND:
        if share(x, "wind and solar") >= 20 or share(x, "wind, solar, hydro and nuclear") >= 35 or share(x, "wind and solar", met) < 20:
            raise ValueError("the text says that Official plans miss the 2035 shares and that all targets together reach them")
        if abs(ndc(x, "Energy: change", 2050)) > 1e-6 or abs(ndc(x, "Energy: change", 2035, met)) > 1e-6:
            raise ValueError("the text says that the 2035 shares change neither 2050 nor the sum of all targets")
    for text in ("alternative sources by the official share", "nuclear and hydro together"):
        pair(c, f"{text}, 2040, TWh", lambda x: d.compatibility[x, 2040, text])
    pair(c, "coal without CCS 2050, TWh", lambda x: d.compatibility[x, 2050, "coal without CCS after the exit from coal"])
    add(c, "coal project, output, TWh", d.compatibility["low", 2050, "coal project, 5.3 GW at 0.6: output"])
    pair(c, "coal project, capacity factor left in 2050, %", lambda x: d.compatibility[x, 2050, "capacity factor of 5.3 GW of new coal units at that output"], decimals=0)
    pair(c, "coal left by the shares 2050, TWh", lambda x: d.compatibility[x, 2050, "coal left by the shares"])

    # 06 Gap
    g = "06_gap"
    gv = d.gap_values
    x12 = "supplement"   # details of the method are in Section S12
    add(x12, "Strategy 2040", STRATEGY[2040][0])
    for g, year in ((g, 2050), (x12, 2040)):
        pair(g, f"gap {year}", lambda x: gv("gap", x, "gap of Combined", 0, year)[0])
        pair(x12, f"Combined, % per year, {year}", lambda x: gv("rate", x, "average change per year from 2024 in Combined", None, year)[0])
        add(x12, f"needed, % per year, {year}", gv("rate", "low", "average change per year from 2024 to the level", 0, year)[0])
    g = "06_gap"
    pair(g, "extra cut, %", lambda x: gv("gap", x, "extra cut needed relative to Combined")[0])
    for group in ("Heat production", "Industry"):
        for position in (0, 1):
            pair(g, f"removal of {group}", lambda x: d.total(x, co, 2050) - gv("full removal", x, group, None)[position])
    pair(g, "without power and heat", lambda x: gv("full removal", x, "Electricity generation + Heat production", None)[0])
    if min(gv("minimal sets", x, "smallest number of groups")[0] for x in DEMAND) != 3:
        raise ValueError("the text says that at least three groups have to be removed fully under both demand variants")
    three = [r for r in d.gap if r["block"] == "minimal sets" and r["year"] == "2050" and r["other_sectors_mt"] == "0"
             and r["demand_variant"].startswith("high") and r["item"].count(" + ") == 2]
    if not three or not all("Electricity generation + Heat production" in r["item"] for r in three):
        raise ValueError("the text says that under high demand every set of three groups contains electricity and heat")
    pair(g, "generation of Combined", lambda x: d.twh(x, co, 2050))
    for demand in DEMAND:
        values = [float(r["value"]) for r in d.gap if r["block"] == "electricity output" and r["year"] == "2050"
                  and r["demand_variant"].startswith(demand) and all(w in r["item"] for w in ("Heat", "Transport", "Buildings"))
                  and r["method"] == "electrification"]
        add(g, f"generation with heat, transport and buildings electrified, {demand}", *values[:1])
    add(g, "Combined at the demand of 2024", gv("demand index", "", "emissions of Combined at index 1.0", None)[0])
    add(g, "demand cut from 2024, %", 100 - 100 * gv("demand index", "", "index at which Combined equals the level (2024 = 1)")[0], decimals=0)
    add(x12, "equal cut at constant demand, %", *gv("demand index", "", "uniform cut at constant demand (index 1)"))
    pair(x12, "equal cut, lowest, %", lambda x: gv("uniform cut", x, "all groups")[0])
    pair(x12, "equal cut, highest, %", lambda x: gv("uniform cut", x, "all groups")[-1])

    # 07 Sensitivity
    v = "07_sensitivity"
    add(v, "Strategy 2050", STRATEGY[2050][0])
    side = lambda name: {"side": name, "field": "difference_from_reference"}
    for name, start, year in (("elasticity 2050", "Energy demand growth", "2050"), ("elasticity 2030", "Energy demand growth", "2030"),
                              ("GDP after 2035", "GDP growth after 2035", "2050"),
                              ("electricity per unit of motor fuel", "Electricity per unit of motor fuel", "2050")):
        if name.startswith("electricity"):   # Table S21
            continue
        for s in ("lowers emissions", "raises emissions"):
            pair(v if year == "2050" else x12, name, lambda x: d.sens("one at a time", start, co, x, year, **side(s)))
    for fuel in ("coal", "gas"):
        pair(v, f"no nuclear, {fuel}", lambda x: d.sens("no nuclear output", f"no nuclear output, {fuel}", co, x, field="difference_from_reference"))
    for item in ("heat", "electricity", "heat and electricity together"):
        pair(v, f"fuel split 75%, {item}", lambda x: d.sens("fuel split", "Efficiency given", f"{co}, {item}", x, tested_value="75.0"))
    pair(v, "fuel split, reference", lambda x: d.sens("fuel split", "Efficiency given", f"{co}, heat and electricity together", x, tested_value=f"{d.check('plant types', 'efficiency of heat production', year=2024):.4f}"))
    for start in ("2040", "2045"):
        pair(x12, f"nuclear start {start}", lambda x: d.sens("nuclear start", "first year", co, x, "2025-2050", tested_value=start))
    pair(v, "Combined, unfavourable", lambda x: d.sens("extreme case", "all assumptions together", co, x, side="unfavourable"))
    add(v, "elasticity 0.14", *(d.check("elasticity 0.14", "emissions", sc, "low") for sc in (co, lc)),
        d.check("elasticity 0.14", "distance to the Strategy level of 2050", co, "low"))
    add(v, "elasticity 1.08", *(d.check("elasticity 1.08", "emissions", sc, "low") for sc in (co,)))
    if min(d.check("elasticity 1.08", "emissions", sc, "low") for sc in SCENARIOS) <= base:
        raise ValueError("with an elasticity of 1.08 not all scenarios are above the 2024 level")
    one = [r for r in d.sensitivity if r["block"] == "one at a time"]
    add(v, "tested assumptions", len({r["assumption"] for r in one}), decimals=0)
    add(v, "assumptions that affect Combined in 2050", number_affecting(d), decimals=0)
    cut = f"{co}, equal extra cut of all groups to 135.8 Mt"
    for start in ("ratios of Section 3.8", "lower ratios", "upper ratios", "resistance heating"):
        pair(x12, f"equal cut, {start}", lambda x: d.sens("substitution ratio", start, cut, x))

    # 08 Discussion and conclusion
    k = "08_discussion_conclusion"
    pair(k, "Official plans 2050", lambda x: d.total(x, of, 2050))
    pair(k, "Combined 2050", lambda x: d.total(x, co, 2050))
    pair(k, "Combined 2050 against 1990, %", lambda x: 100 * (d.total(x, co, 2050) * 1000 / h[1990, "1"] - 1))
    add(k, "Energy 2024 and the Strategy level 2050", base, STRATEGY[2050][0])
    add(k, "Energy and IPPU, change since 1990, %", 100 * (years[2024] / years[1990] - 1), 100 * (ih[2024] / ih[1990] - 1))
    n = d.check
    pair(k, "Combined, nuclear output 2050, TWh", lambda x: d.twh(x, co, 2050, "Nuclear"))
    pair(k, "Combined, nuclear capacity 2050, GW", lambda x: n("nuclear", "capacity at a factor of 0.9", co, x))
    pair(k, "Combined with 2.4 GW, gas for the rest", lambda x: n("nuclear", "emissions with 2.4 GW, gas for the rest", co, x))
    x15 = "supplement"
    pair(k, "Official plans with the four other targets", lambda x: n("targets outside the scenario", "all four", of, x))
    pair("00_front_matter", "Official plans with the four other targets", lambda x: n("targets outside the scenario", "all four", of, x), decimals=0)
    add("00_front_matter", "sources with a target of their own in 2024, lowest and highest reading, %", min(float(r["value"]) for r in d.coverage if r["item"] == "class A in 2024, share"),
        d.cover("readings of heat", "heat counted as covered: sources with a target to 2050", ba, "low", 2024), decimals=0)
    pair(k, "Official plans 2040", lambda x: d.total(x, of, 2040))
    add(k, "Combined, 8.4 GW, gas for the rest, high demand", n("official nuclear", "emissions with official capacity, gas for a shortfall", co, "high"))
    pair(k, "Combined, natural gas", lambda x: n("natural gas", "use", co, x))
    pair(k, "Combined, natural gas with 2.4 GW", lambda x: n("natural gas", "use with 2.4 GW, gas for the rest", co, x))
    pair(k, "Official plans, fall of coal output, %", lambda x: 100 * (d.twh(x, of, 2050, "Coal") / d.twh(x, of, 2024, "Coal") - 1), decimals=0)
    add(k, "Official plans, coal share", d.share("low", of, 2024, "Coal"), d.share("low", of, 2050, "Coal"))
    add(k, "Combined at the extreme elasticities", *(n(f"elasticity {x}", "emissions", co, "low") for x in ("0.14", "1.08")), decimals=0)
    pair(k, "class A sources if all targets are met, 2050", lambda x: d.cover("coverage by class", "Energy, class A", "Official plans and four further targets", x))
    add(k, "nuclear output replaces coal and not wind and solar, Mt", *sorted(
        d.compatibility[x, 2050, "emissions of Official plans"] - d.compatibility[x, 2050, "emissions if new nuclear output replaces coal and not wind and solar"]
        for x in DEMAND), decimals=0)
    add(k, "1.A.1.a and 1.A.2 in 2022 and 2024", *(h[y, x] / 1000 for x in ("1.A.1.a", "1.A.2") for y in (2022, 2024)))
    pair(x15, "hydrogen, output of plants, TWh", lambda x: n("hydrogen", "output of power plants on hydrogen", co, x))
    pair(x15, "hydrogen, electricity needed, TWh", lambda x: n("hydrogen", "electricity to produce the hydrogen", co, x), decimals=0)
    pair(k, "hydrogen, % of generation", lambda x: n("hydrogen", "relative to generation", co, x), decimals=0)
    pair(x15, "hydrogen replaced by gas", lambda x: d.sens("one at a time", "Combined and Low-carbon power: share of the hydrogen output that is realised", co, x, side="raises emissions",
                                                         field="difference_from_reference"))
    add(x15, "coverage of the official energy, %", *(n("model coverage", f"{a} energy of the model relative to the official series", year=2024)
                                                     for a in ("primary", "final")))
    fall = lambda x: n("fall of 2013-2015", x, year=2015)
    add(x15, "fall of 2013-2015, %", *(fall(x) for x in ("primary energy: change", "final energy: change", "GDP: change",
                                                         INTENSITY[0] + ": change of the indicator", INTENSITY[2] + ": change of the indicator")))
    add(x15, "energy 2013 and 2015, Mtoe", *(n("fall of 2013-2015", x, year=y) / 1000 for x in ("primary energy", "final energy") for y in (2013, 2015)))
    add(x15, "growth in 2025, %", *(n("growth in 2025", x, "official", year=2025) for x in ("primary energy", "final energy", "GDP")),
        n("growth in 2025", "GDP", "model", year=2025), *(n("growth in 2025", x, ba, dm, 2025) for x in ("primary energy", "final energy") for dm in DEMAND))
    add(x15, "natural gas 2024", n("natural gas", "use", year=2024))
    add(x15, "Energy 2013 and 2014", years[2013], years[2014])
    for code in ("1.A.1.a", "1.A.2", "1.A.4.b"):
        add(x15, f"{code} 2021-2024", *(h[y, code] / 1000 for y in range(2021, 2025)))
    add(x15, "output of 2.4 GW, TWh", n("nuclear", "output of 2.4 GW at a capacity factor of 0.9", year=2035))
    # Abstract
    for text, start in ((c, "heat efficiency 75%"), (c, "one efficiency for heat")):
        add(text, f"class A in 2024 with another fuel split, {start}, %", next(float(r["value"]) for r in d.coverage
            if r["block"] == "robustness" and r["case"].startswith(start) and r["item"] == "class A in 2024, share"))
    f = "00_front_matter"
    add(f, "Energy 2024 and the Strategy level 2050", base, STRATEGY[2050][0], decimals=0)
    for scenario in (ba, co):
        pair(f, f"{scenario} 2050", lambda x: d.total(x, scenario, 2050), decimals=0)
    rise = [float(d.common[x, "Moderate", 2050]["change_from_2024_percent"]) for x in DEMAND]
    if not (15 <= rise[0] < 16 and 50 <= rise[1] < 51):
        raise ValueError(f"the abstract says about 15-50%, the CSV gives {rise}")
    return claims


def number_affecting(d):
    """Tested assumptions that change Combined in 2050 in at least one demand variant."""
    return len({r["assumption"] for r in d.sensitivity if r["block"] == "one at a time" and r["scenario"] == "Combined"
                and r["year"] == "2050" and abs(float(r["difference_from_reference"])) >= 0.05})


def check_claims(texts, claims):
    problems, count = [], 0
    for stem, items in claims.items():
        for language in ("ru", "en"):
            text = texts.get((stem, language))
            if text is None:
                continue
            numbers = [(abs(x), dec, raw) for x, dec, raw in tokens(REFERENCE.sub(" ", prose(text)))]
            for name, value, decimals in items:
                count += 1
                if not any(dec == decimals and same(x, dec, value) for x, dec, _ in numbers):
                    problems.append(f"{stem} ({language}): '{name}' = {value:.{decimals}f} is not in the text")
    return count, problems


def check_other_numbers(texts, claims):
    """Numbers of the text that nothing accounts for: (errors, notices)."""
    problems, notices, count = [], [], 0
    article = {}
    for language in ("ru", "en"):
        article[language] = {(round(x, dec), dec) for (stem, lang), text in texts.items() if lang == language
                             and stem not in TEXT_ONLY for x, dec, _ in notable(text)}
    for (stem, language), text in texts.items():
        if stem == "supplement":
            continue
        rows = "\n".join(l for l in text.split("\n") if l.startswith("|"))
        in_tables = {(x, dec) for x, dec, _ in notable(rows)}
        external = EXTERNAL.get(stem, {})
        for x, dec, raw in notable(prose(text)):
            count += 1
            known = (any(dec == n and same(x, dec, value) for _, value, n in claims.get(stem, ()))
                     or (x, dec) in in_tables or any(abs(x - value) < 1e-9 for value in external))
            if not known and stem in TEXT_ONLY:
                known = (x, dec) in article[language]
            if not known:
                (notices if stem == "01_introduction" else problems).append(f"{stem} ({language}): {raw} has no known origin")
    return count, problems, notices


# --------------------------------------------------------------------------
# Supplement: carried-over sections and tables of text
# --------------------------------------------------------------------------

def check_supplement(texts):
    problems, count = [], 0
    pool = set()
    for row in read(PROCESSED / "country_ippu_comparison.csv"):   # kt; the text of the tables is in Mt
        if row["value"]:
            pool.add(round(float(row["value"]) / 1000, 4))
    for row in read(METADATA / "country_ippu_comparison.csv"):
        for field in row.values():
            for english in (True, False):
                pool |= {float(x) for x in re.findall(r"\d+(?:\.\d+)?", clean(field or "", english).replace(",", "."))}
    targets = {float(x.replace(",", ".")) for r in read(METADATA / "energy_scenario_levers_kz.csv")
               for x in re.findall(r"\d+(?:[.,]\d+)?", r["value"])}
    for language in ("ru", "en"):
        text = texts.get(("supplement", language))
        if text is None:
            continue
        english = language == "en"
        manuscript = clean((ROOT / f"docs/manuscript_full_{language}.md").read_text(encoding="utf-8"), english)
        known = {(x, dec) for x, dec, _ in notable(manuscript)}
        start, end = text.find("\n## S1."), text.find("\n## S11.")
        for x, dec, raw in notable(text[start:end]):
            count += 1
            if (x, dec) not in known and x != 3.0:   # 3.0% a year: common growth, a claim of Section 2.6
                problems.append(f"supplement ({language}), S1-S10: {raw} is not in the IPPU manuscript")
        for row in table(text, "S26", english) or [["S26 not found"]]:
            if len(row) == 1:
                problems.append(f"supplement ({language}): {row[0]}")
            for x, dec, raw in notable(" | ".join(row)):
                count += 1
                if x not in targets and x not in TARGETS_EXTERNAL:
                    problems.append(f"supplement ({language}), Table S26: {raw} is not in the registry of targets")
        for name in ("S22", "S25"):
            for row in table(text, name, english) or [[f"{name} not found"]]:
                if len(row) == 1:
                    problems.append(f"supplement ({language}): {row[0]}")
                for x, dec, raw in notable(" | ".join(row)):
                    count += 1
                    if x not in pool and x not in SUPPLEMENT_EXTERNAL:
                        problems.append(f"supplement ({language}), Table {name}: {raw} has no known origin")
    return count, problems


# --------------------------------------------------------------------------
# Parity and references
# --------------------------------------------------------------------------

def check_parity(texts):
    problems = []
    for stem in STEMS:
        if (stem, "ru") not in texts or (stem, "en") not in texts:
            continue
        ru, en = (Counter(re.findall(r"\d+(?:\.\d+)?", texts[stem, x])) for x in ("ru", "en"))
        for label, extra in (("RU", ru - en), ("EN", en - ru)):
            if extra:
                shown = ", ".join(f"{k} (x{n})" if n > 1 else k for k, n in list(extra.items())[:15])
                problems.append(f"{stem}: only in {label}: {shown}")
    return problems


def referenced(text, words):
    """Labels after the words, with ranges such as S17–S19 filled in."""
    found = set()
    pattern = rf"(?:{words})\s*\**(S?\d+(?:\.\d+)?)(?!\.\d)((?:(?:\s*[–,]\s*|\s+(?:и|and)\s+)S?\d+(?:\.\d+)?(?![\d%.]))*)"
    for first, others in re.findall(pattern, text):
        found.add(first)
        last = first
        for joint, label in re.findall(r"(\s*[–,]\s*|\s+(?:и|and)\s+)(S?\d+(?:\.\d+)?)", others):
            if label.startswith("S") != first.startswith("S"):
                break
            if "–" in joint and first.startswith("S"):
                found |= {f"S{n}" for n in range(int(last[1:]), int(label[1:]) + 1)}
            found.add(label)
            last = label
    return found


def check_references(texts):
    problems, notices = [], []
    for language in ("ru", "en"):
        files = {stem: text for (stem, lang), text in texts.items() if lang == language}
        if "supplement" not in files:
            continue
        english = language == "en"
        word = {"table": "Table" if english else "Таблица", "figure": "Figure" if english else "Рисунок"}
        words = {"table": r"[Tt]ables?" if english else r"[Тт]абл\.|[Тт]аблиц\w*",
                 "figure": r"[Ff]igures?|[Ff]ig\." if english else r"[Рр]ис\.|[Рр]исун\w*",
                 "section": r"[Ss]ections?" if english else r"[Рр]аздел\w*"}
        captions = {kind: [n for text in files.values() for n in re.findall(rf"^\*+{word[kind]} (S?\d+)[ .(]", text, re.M)]
                    for kind in word}
        sections = set(re.findall(r"^#{2,3} (S?\d+(?:\.\d+)?)\.", "\n".join(files.values()), re.M))
        sections |= {s.split(".")[0] for s in sections if not s.startswith("S")}
        for kind, last in (("table", 42), ("figure", 7)):
            found = [int(n[1:]) for n in captions[kind] if n.startswith("S")]
            if found != list(range(1, last + 1)):
                problems.append(f"supplement ({language}): {kind} captions S1-S{last} expected in order, found {found}")
        main_ready = all(stem in files for stem in STEMS)
        used = set()
        for stem, text in files.items():
            body = "\n".join(l for l in text.split("\n") if not re.match(rf"^\*+(?:{word['table']}|{word['figure']}) S?\d+", l))
            # Tables and sections of the sources, such as "(Zhakiyev et al., 2023, Table 3)", are not references.
            body = re.sub(r"\(?\b\d{4}[a-z]?(?:\)|,)[^()\n|;]*", " ", body)
            for kind in ("table", "figure"):
                for label in referenced(body, words[kind]):
                    used.add((kind, label))
                    if label.startswith("S") and label not in captions[kind]:
                        problems.append(f"{stem} ({language}): reference to {kind} {label}, which does not exist")
            used |= {("table", label) for label in re.findall(r"\bS\d+\b", body)}
            for label in referenced(body, words["section"]):
                own = label.startswith("S") or re.match(r"^[2345]\.\d+$", label)
                if own and label not in sections and (label.startswith("S") or main_ready or label[0] in "23"):
                    problems.append(f"{stem} ({language}): reference to Section {label}, which does not exist")
        unused = [n for n in captions["table"] + captions["figure"] if n.startswith("S")
                  and ("table", n) not in used and ("figure", n) not in used]
        if unused:
            notices.append(f"({language}) not referred to anywhere in the text: {', '.join(unused)}")
    return problems, notices


# --------------------------------------------------------------------------
# Assembled files
# --------------------------------------------------------------------------

MAX_WORDS = 10000
FORBIDDEN = [r"\.ai\b", r"\.md\b", r"\bbranch [A-Z]\b", r"ветк[аи] [A-Z]\b", r"\*\*Статус", r"\*\*Status", r"[Чч]ерновик", r"BNS trend",
             r"[Жж]урнальн\w+ верси", r"[Кк]онференционн", r"journal version", r"conference version", r"Заготовк",
             r"[Rr]un in LEAP", r"[Ee]xported from LEAP", r"manuscript_full", r"TODO", r"docs/"]


def words(text):
    """Words of the running text: no tables, captions, images, formulas."""
    kept = [l for l in text.split("\n") if not l.startswith(("|", "![", ">", "$$", "#"))
            and not re.match(r"\*+(?:Табл|Table|Рис|Fig)", l)]
    return len(re.findall(r"\S*\w\S*", "\n".join(kept)))


def check_assembled():
    sys.path.insert(0, str(Path(__file__).parent))
    import build_article_full as build

    problems, notes, texts = [], [], {}
    bib = build.read_bib()
    for path, expected in build.targets().items():
        name = path.name
        if not path.exists():
            problems.append(f"{name}: no file, run scripts/build_article_full.py")
            continue
        text = path.read_text(encoding="utf-8")
        texts[name] = text
        if text != expected:
            problems.append(f"{name}: differs from the section files, run scripts/build_article_full.py")
        language = "en" if name.endswith("_en.md") else "ru"
        supplement = "supplement" in name
        body, _, listed = text.partition("\n## " + ("References" if language == "en" else "Список литературы"))
        prefix = "S" if supplement else ""

        for kind, caption, mention in (("table", "Table|Таблица", r"[Tt]ables?|[Тт]абл\.|[Тт]аблиц\w*"),
                                       ("figure", "Figure|Рисунок", r"[Ff]igures?|[Рр]ис\.|[Рр]исун\w*")):
            labels = re.findall(rf"^\*+(?:{caption}) (S?\d+)[ .(]", body, re.M)
            if labels != [f"{prefix}{n}" for n in range(1, len(labels) + 1)]:
                problems.append(f"{name}: {kind} captions are not in order: {labels}")
            plain = "\n".join(l for l in body.split("\n") if not re.match(rf"!\[|\*+(?:{caption}) S?\d+", l))
            plain = re.sub(r"\(?\b\d{4}[a-z]?(?:\)|,)[^()\n|;]*", " ", plain)   # tables of the sources
            order = {}
            for m in re.finditer(rf"(?:{mention})\s*S?\d[^A-Za-zА-Яа-я(;]*(?:(?:и|and)\s+S?\d+)?(?:[^A-RT-Za-zА-Яа-я(;.]*S\d+)*", plain):
                for label in sorted(referenced(m[0], mention), key=lambda x: int(re.sub(r"\D", "", x.split(".")[0]))):
                    order.setdefault(label, m.start())
            if supplement:   # "S" labels cannot be mistaken for tables of the sources
                order = dict.fromkeys(referenced("\n".join(l for l in body.split("\n")
                                                           if not re.match(rf"!\[|\*+(?:{caption}) S?\d+", l)), mention))
            missing = [x for x in labels if x not in order]
            if missing:
                problems.append(f"{name}: {kind} not mentioned in the text: {', '.join(missing)}")
            if not supplement:
                first = [x for x in sorted(order, key=order.get) if x in labels]
                if first != [x for x in labels if x in first]:
                    problems.append(f"{name}: {kind}s are not numbered in the order of first mention: {first}")

        images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", body)
        problems += [f"{name}: no file {x}" for x in images if not (path.parent / x).exists()]
        cited, unknown = build.citations(body)
        problems += [f"{name}: citation without an entry: {x}" for x in sorted(set(unknown))]
        problems += [f"{name}: {k} is cited but not in the list" for k in cited if build.reference(k, bib[k]) not in listed]
        entries = [l for l in listed.split("\n") if re.search(r"\((?:19|20)\d\d", l)]
        if len(entries) != len(cited):
            problems.append(f"{name}: {len(entries)} entries in the list, {len(cited)} works cited")
        for pattern in FORBIDDEN:
            for m in re.finditer(pattern, body):
                problems.append(f"{name}: working note left: '{body[max(0, m.start() - 30):m.end() + 20]}'".replace("\n", " "))
        if not supplement:
            start = re.search(r"^## 1\. ", body, re.M).start()
            end = re.search(r"^## (?:Заявления|Declarations)", body, re.M).start()
            abstract = re.search(r"^## (?:Аннотация|Abstract)\n+(.*?)\n\n\*\*", body, re.M | re.S)[1]
            count, short = words(body[start:end]), words(abstract)
            notes.append(f"{name}: {count} words of text, abstract {short}, {len(entries)} references")
            if count > MAX_WORDS:
                problems.append(f"{name}: {count} words, more than {MAX_WORDS}")
            if not 200 <= short <= 250:
                problems.append(f"{name}: the abstract has {short} words, 200-250 expected")
    for part in ("", "supplement_"):
        pair = [texts.get(f"article_full_{part}{x}.md") for x in ("ru", "en")]
        if all(pair):
            ru, en = (Counter(re.findall(r"\d+(?:\.\d+)?", clean(x, i == 1))) for i, x in enumerate(pair))
            if ru != en:
                problems.append(f"article_full_{part}*: RU {dict(ru - en)}, EN {dict(en - ru)}")
            images = [re.findall(r"!\[[^\]]*\]\(([^)]+)\)", x) for x in pair]
            if images[0] != images[1]:
                problems.append(f"article_full_{part}*: different figures")
    return problems, notes


# --------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Check the numbers of the joint article against the CSV files.")
    parser.add_argument("--articles", type=Path, default=ROOT / "docs/article", help="directory with the article files")
    arguments = parser.parse_args()

    texts = {}
    for stem in STEMS:
        for language, suffix in (("ru", ""), ("en", "_en")):
            path = arguments.articles / f"{stem}{suffix}.md"
            if path.exists():
                texts[stem, language] = clean(path.read_text(encoding="utf-8"), language == "en")
            else:
                print(f"skipped, no file yet: {path.name}")
    if not texts:
        sys.exit(f"no article files in {arguments.articles}")

    data = Data()
    claims = key_claims(data)
    cells, table_problems = check_tables(texts, expected_tables(data))
    n_claims, claim_problems = check_claims(texts, claims)
    n_other, other_problems, notices = check_other_numbers(texts, claims)
    n_supplement, supplement_problems = check_supplement(texts)
    reference_problems, reference_notices = check_references(texts)
    results = [(f"tables against CSV ({cells} cells)", table_problems),
               (f"key claims of the text against CSV ({n_claims})", claim_problems),
               (f"origin of the numbers of the text ({n_other})", other_problems),
               (f"supplement S1-S10, S22, S25 ({n_supplement} numbers)", supplement_problems),
               ("RU/EN parity", check_parity(texts)),
               ("references to tables, figures and sections", reference_problems)]
    if arguments.articles.resolve() == (ROOT / "docs/article").resolve():
        assembled_problems, assembled_notes = check_assembled()
        results.append(("assembled files docs/article_full_*", assembled_problems))
        notices += assembled_notes
    for name, problems in results:
        print(f"{'OK    ' if not problems else 'FAILED'} {name}")
        for problem in problems:
            print(f"   - {problem}")
    for notice in notices + reference_notices:
        print(f"note: {notice}")
    sys.exit(1 if any(problems for _, problems in results) else 0)


if __name__ == "__main__":
    main()
