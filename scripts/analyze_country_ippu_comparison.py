"""Industrial processes and product use (IPPU, IPCC sector 2): Kazakhstan and six countries.

Reads
  data/raw/unfccc_crt_2026/KAZ-CRT-2026-V1.0.zip (year 2024)            Kazakhstan, CRT 2026
  data/raw/comparison/russia/ippu_inventory/RUS-CRT-2026-V1.0-2024.xlsx  Russia, CRT 2026
  data/raw/comparison/azerbaijan/ippu_inventory/en003.xls, 010_8en.xls   Azerbaijan, State Statistical Committee
  data/raw/comparison/kyrgyzstan/ippu_inventory/kg_mnr_emissions.xlsx    Kyrgyzstan, 1990-2020 (check only)
  data/metadata/country_ippu_comparison.csv                              values copied by hand, with pages
  data/raw/comparison/owid_co2/owid-co2-data.csv                         population; cement CO2 (check only)
  data/processed/unfccc_ippu_emissions_1990_2024_crt2026.csv             check of Kazakhstan
and writes
  data/processed/country_ippu_comparison.csv          every value with year, GWP set and source
  data/processed/country_ippu_comparison_checks.csv   sums and cross-checks
  figures/figure_16_country_ippu_per_person_and_structure.png

Rules. Totals are in AR5 where the source allows it. Uzbekistan stays in AR4 and
Azerbaijan has no stated GWP set; both are marked. Values missing in the sources
stay missing. Poland's product-use gases are a residual: total minus the gases
published by category. No country is modelled here.

Needs openpyxl, python-calamine and matplotlib. Run from the repository root.
"""

import csv
import io
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from python_calamine import CalamineWorkbook

RAW = Path("data/raw")
PROCESSED = Path("data/processed")
REGISTRY = Path("data/metadata/country_ippu_comparison.csv")
OUT = PROCESSED / "country_ippu_comparison.csv"
CHECKS = PROCESSED / "country_ippu_comparison_checks.csv"
FIGURE = Path("figures/figure_16_country_ippu_per_person_and_structure.png")
CH4, N2O, N2O_AR4 = 28, 265, 298
SUBCATEGORIES = ("2.A", "2.B", "2.C", "2.D", "2.E", "2.F", "2.G", "2.H")
OTHER = ("2.D", "2.E", "2.G", "2.H")
COUNTRIES = ("Kazakhstan", "Poland", "South Africa", "Russia", "Azerbaijan", "Uzbekistan", "Kyrgyzstan")
LATEST = {"Kazakhstan": 2024, "Poland": 2022, "South Africa": 2024, "Russia": 2024,
          "Azerbaijan": 2024, "Uzbekistan": 2017, "Kyrgyzstan": 2023}
STRUCTURE_YEAR = {**LATEST, "Poland": 2020, "Azerbaijan": None}
GWP = {country: "AR5" for country in COUNTRIES} | {"Uzbekistan": "AR4", "Azerbaijan": "not stated"}

data = {}       # (country, category, year) -> kt CO2eq
origin = {}     # same key -> (source, place, status)
activity = {}   # (country, name) -> value
checks = []


def put(country, category, year, value, source, place, status="reported"):
    data[country, category, year] = value
    origin[country, category, year] = (source, place, status)


def number(value):
    return float(value) if isinstance(value, (int, float)) else 0.0


def check(name, country, value, reference, tolerance, note=""):
    difference = value - reference
    checks.append({"check": name, "country": country, "value": round(value, 4), "reference": round(reference, 4),
                   "difference": round(difference, 4), "tolerance": tolerance,
                   "result": "ok" if tolerance == "" or abs(difference) <= tolerance else "FAIL", "note": note})


# ---- Kazakhstan and Russia: CRT 2026 workbooks ------------------------------------------
def read_crt(country, stream, source):
    book = load_workbook(stream, read_only=True, data_only=True)
    header = None
    for line, row in enumerate(book["Table10s1"].iter_rows(values_only=True), 1):
        label = str(row[1] or "").strip()
        if label.startswith("GREENHOUSE GAS SOURCE"):
            header = {int(v): i for i, v in enumerate(row) if re.fullmatch(r"(19|20)\d\d", str(v or "").strip())}
        match = re.match(r"(2(?:\.[A-H])?)\.\s", label)
        category = match.group(1) if match else (
            "total_excl_lulucf" if label.startswith("Total CO2 equivalent emissions without LULUCF") else None)
        if header and category:
            for year, column in header.items():
                put(country, category, year, number(row[column]), source, f"Table10s1, row {line}")
    for line, row in enumerate(book["Table1.A(a)s2"].iter_rows(values_only=True), 1):
        match = re.match(r"(1\.A\.2(?:\.a)?)\.?\s", str(row[1] or ""))
        if match:
            value = number(row[7]) + CH4 * number(row[8]) + N2O * number(row[9])
            put(country, match.group(1), 2024, value, source, f"Table1.A(a)s2, row {line}", "calculated from gas masses")
    for line, row in enumerate(book["Table2(I)"].iter_rows(values_only=True), 1):
        if str(row[1] or "").startswith("2.C.1."):
            put(country, "2.C.1", 2024, number(row[2]) + CH4 * number(row[3]), source, f"Table2(I), row {line}",
                "calculated from gas masses")
    for line, row in enumerate(book["Table2(I).A-H"].iter_rows(values_only=True), 1):
        if str(row[1] or "").startswith("2.A.1."):
            activity[country, "clinker_kt"] = float(row[3])
            put(country, "2.A.1", 2024, float(row[7]), source, f"Table2(I).A-H, row {line}")
    fuel = next(row for row in book["Summary2"].iter_rows(values_only=True) if str(row[1] or "").startswith("1.A.2"))
    check("1.A.2 in 2024: gas masses against Summary2", country, data[country, "1.A.2", 2024], number(fuel[10]), 0.01)
    gases = next(row for row in book["Summary2"].iter_rows(values_only=True) if str(row[1] or "").startswith("2.  Ind"))
    check("IPPU 2024: sum of gases against total", country, sum(number(v) for v in gases[2:10]), number(gases[10]), 0.01)
    activity[country, "f_gases_all"] = sum(number(v) for v in gases[5:10])


archive = zipfile.ZipFile(RAW / "unfccc_crt_2026/KAZ-CRT-2026-V1.0.zip")
name = next(n for n in archive.namelist() if n.endswith("-2024.xlsx"))
read_crt("Kazakhstan", io.BytesIO(archive.read(name)), "CRT 2026, Kazakhstan")
read_crt("Russia", RAW / "comparison/russia/ippu_inventory/RUS-CRT-2026-V1.0-2024.xlsx", "CRT 2026, Russian Federation")

# ---- values copied by hand -----------------------------------------------------------------
with REGISTRY.open(encoding="utf-8") as handle:
    registry = list(csv.DictReader(handle))
groups = defaultdict(list)
mass = {}
for row in registry:
    if row["topic"] == "emissions":
        groups[row["country"], row["category"], int(row["year"])].append(row)
    elif row["topic"] == "gas_mass":
        mass[row["category"], row["unit"].split()[1]] = row
for (country, category, year), rows in groups.items():
    # the rounded and the exact Polish total never share a year; several rows = parts of one category
    value = sum(float(r["value"]) * (1000 if r["unit"].startswith("Mt") else 1) for r in rows)
    ids = rows[0]["row_id"] if len(rows) == 1 else f"{rows[0]['row_id']}-{rows[-1]['row_id']}"
    put(country, category, year, value, rows[0]["source"], f"{rows[0]['page_or_table']}; registry {ids}",
        "reported" if len(rows) == 1 else "calculated: sum of reported parts")

# South Africa: 1990 and 2000 from the printed changes
change = {r["year"]: float(r["value"]) for r in registry if r["country"] == "South Africa" and r["topic"] == "change"}
total = data["South Africa", "2", 2024]
source = origin["South Africa", "2", 2024][0]
put("South Africa", "2", 1990, total / (1 + change["1990-2024"] / 100), source, "PDF p.75", "calculated from the printed change")
put("South Africa", "2", 2000, total - change["2000-2024"], source, "PDF p.75", "calculated from the printed change")
check("Change since 2000, printed -7.4%", "South Africa", 100 * (total / data["South Africa", "2", 2000] - 1), -7.4, 0.05)

# Poland 2020: categories from gas masses, product-use gases as the residual
def polish(category):
    get = lambda gas: float(mass[category, gas]["value"]) if (category, gas) in mass else 0.0
    return get("CO2") + CH4 * get("CH4") + N2O * get("N2O")


source = mass["2", "CO2"]["source"]
for category in ("2.A", "2.B", "2.C", "2.D", "2.G", "1.A.2"):
    put("Poland", category, 2020, polish(category), source, "pp.15-17, Tables 1.9-1.11", "calculated from gas masses, without F-gases")
put("Poland", "2.F", 2020, data["Poland", "2", 2020] - polish("2"), source, "pp.13, 15-17",
    "calculated: residual, F-gases of all categories")
check("CO2 by category against the CO2 total, 2020", "Poland",
      sum(float(mass[c, "CO2"]["value"]) for c in ("2.A", "2.B", "2.C", "2.D")), float(mass["2", "CO2"]["value"]), 0.02)

# ---- Azerbaijan: two tables of the State Statistical Committee --------------------------------
def azerbaijan(path):
    book = CalamineWorkbook.from_path(path)
    rows = book.get_sheet_by_name(book.sheet_names[0]).to_python()
    years = next(r for r in rows if sum(isinstance(v, float) and 1990 <= v <= 2030 for v in r) > 5)
    columns = {int(v): i for i, v in enumerate(years) if isinstance(v, float)}
    result = {}
    for row in rows:
        label = " ".join(str(v) for v in row if isinstance(v, str)).replace("\n", " ").lower()
        key = "2" if "industrial" in label else "total_excl_lulucf" if "total" in label and "excluding" in label else None
        if key:
            result.update({(key, year): float(row[i]) for year, i in columns.items() if row[i] != ""})
    return result


FOLDER = RAW / "comparison/azerbaijan/ippu_inventory"
first, second = azerbaijan(FOLDER / "en003.xls"), azerbaijan(FOLDER / "010_8en.xls")
for (category, year), value in first.items():
    put("Azerbaijan", category, year, 1000 * value, "State Statistical Committee of the Republic of Azerbaijan (2026)",
        "en003.xls, 'Greenhouse gas emissions by sectors'")
check("IPPU 2024 in two tables, Mt", "Azerbaijan", second["2", 2024], first["2", 2024], 0.05, "010_8en.xls against en003.xls")
check("Total 2024 in two tables, Mt", "Azerbaijan", second["total_excl_lulucf", 2024], first["total_excl_lulucf", 2024], "",
      "The tables of the same office differ; en003.xls (updated 10 August 2026) is used")

# ---- population -------------------------------------------------------------------------------
population, cement = {}, {}
with (RAW / "comparison/owid_co2/owid-co2-data.csv").open(encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        if row["country"] in COUNTRIES and row["population"]:
            population[row["country"], int(row["year"])] = float(row["population"])
            if row["cement_co2"]:
                cement[row["country"], int(row["year"])] = 1000 * float(row["cement_co2"])

# ---- indicators -------------------------------------------------------------------------------
output = []


def emit(country, indicator, category, year, value, unit, source, place, status, gwp=None):
    output.append({"country": country, "indicator": indicator, "category": category, "year": year,
                   "value": round(value, 4), "unit": unit, "gwp_set": gwp if gwp is not None else GWP[country],
                   "status": status, "source": source, "page_or_table": place})


for country, category, year in sorted(data, key=lambda k: (COUNTRIES.index(k[0]), k[1], k[2])):
    if data[country, category, year] or category in ("2", "total_excl_lulucf"):
        emit(country, "emissions", category, year, data[country, category, year], "kt CO2eq", *origin[country, category, year])


def derived(country, indicator, category, year, value, unit, place="", extra=""):
    emit(country, indicator, category, year, value, unit, origin[country, "2", LATEST[country]][0] + extra, place, "calculated")


POP = "; population: Our World in Data (2026)"
structure = {}
for country in COUNTRIES:
    year = LATEST[country]
    ippu = data[country, "2", year]
    derived(country, "IPPU per person", "2", year, 1000 * ippu / population[country, year], "t CO2eq per person", "", POP)
    derived(country, "IPPU share of total emissions without LULUCF", "2", year,
            100 * ippu / data[country, "total_excl_lulucf", year], "%")
    for base in (1990, 2000):
        printed = next((float(r["value"]) for r in registry if r["country"] == country and r["topic"] == "change"
                        and r["unit"] == "%" and r["year"] == f"{base}-{year}"), None)
        if printed is not None:
            emit(country, f"IPPU change since {base}", "2", year, printed, "%", origin[country, "2", year][0],
                 next(r["page_or_table"] for r in registry if r["country"] == country and r["topic"] == "change"), "reported")
        elif country == "Azerbaijan":
            continue        # printed to 0.1 Mt (0.5 Mt in 2000): a percentage would be false precision
        elif (country, "2", base) in data:
            derived(country, f"IPPU change since {base}", "2", year, 100 * (ippu / data[country, "2", base] - 1), "%")
    year = STRUCTURE_YEAR[country]
    if year:
        ippu = data[country, "2", year]
        parts = {c: data.get((country, c, year), 0.0) for c in SUBCATEGORIES}
        check(f"Sum of categories against total IPPU, {year}", country, sum(parts.values()), ippu,
              10 if country == "Kyrgyzstan" else 0.5, "values rounded in the source" if country == "Kyrgyzstan" else "")
        structure[country] = {"2.A": parts["2.A"], "2.B": parts["2.B"], "2.C": parts["2.C"], "2.F": parts["2.F"],
                              "other": sum(parts[c] for c in OTHER)}
        structure[country] = {k: 100 * v / sum(parts.values()) for k, v in structure[country].items()}
        for key, share in structure[country].items():
            derived(country, "category share of IPPU", key, year, share, "%")
        if (country, "1.A.2", year) in data:
            both = ippu + data[country, "1.A.2", year]
            derived(country, "IPPU plus fuel combustion in industry (2 + 1.A.2)", "2+1.A.2", year, both, "kt CO2eq")
            derived(country, "IPPU plus fuel combustion in industry per person", "2+1.A.2", year,
                    1000 * both / population[country, year], "t CO2eq per person", "", POP)

for country in ("Kazakhstan", "Russia"):
    both = data[country, "2.C.1", 2024] + data[country, "1.A.2.a", 2024]
    derived(country, "iron and steel: 1.A.2.a + 2.C.1", "1.A.2.a+2.C.1", 2024, both, "kt CO2eq")
    derived(country, "share of 2.C.1 in iron and steel", "2.C.1", 2024, 100 * data[country, "2.C.1", 2024] / both, "%")
    derived(country, "F-gases in all IPPU categories", "HFC+PFC+SF6+NF3", 2024, activity[country, "f_gases_all"], "kt CO2eq")
    derived(country, "process CO2 per tonne of clinker", "2.A.1", 2024,
            data[country, "2.A.1", 2024] / activity[country, "clinker_kt"], "t CO2 per t", "Table2(I).A-H")

# common year 2020 where a total exists; Kyrgyzstan is from an older inventory with AR2
book = load_workbook(RAW / "comparison/kyrgyzstan/ippu_inventory/kg_mnr_emissions.xlsx", read_only=True, data_only=True)
row = next(r for r in book["2020"].iter_rows(values_only=True) if str(r[0] or "").startswith("2 - Industrial"))
kyrgyz_2020 = number(row[1]) + 21 * number(row[2]) + 310 * number(row[3]) + number(row[4])
KG_SOURCE = "Ministry of Natural Resources, Ecology and Technical Supervision of the Kyrgyz Republic, inventory 1990-2020"
for country in ("Kazakhstan", "Poland", "Russia", "Azerbaijan"):
    derived(country, "IPPU per person, common year", "2", 2020,
            1000 * data[country, "2", 2020] / population[country, 2020], "t CO2eq per person", "", POP)
emit("Kyrgyzstan", "emissions, older inventory", "2", 2020, kyrgyz_2020, "kt CO2eq", KG_SOURCE, "kg_mnr_emissions.xlsx, sheet 2020",
     "calculated", "AR2")
emit("Kyrgyzstan", "IPPU per person, common year", "2", 2020, 1000 * kyrgyz_2020 / population["Kyrgyzstan", 2020],
     "t CO2eq per person", KG_SOURCE + POP, "kg_mnr_emissions.xlsx, sheet 2020", "calculated", "AR2")

# Uzbekistan: effect of the GWP set, for the one pure N2O source
nitric = next(float(r["value"]) for r in registry if r["note"].startswith("Nitric acid") and r["year"] == "2017")
emit("Uzbekistan", "IPPU with nitric-acid N2O converted to AR5", "2", 2017,
     data["Uzbekistan", "2", 2017] - nitric * (1 - N2O / N2O_AR4), "kt CO2eq", origin["Uzbekistan", "2", 2017][0],
     "p.22, Table 2.2.1", "calculated: other gases unchanged", "AR4, N2O of 2.B in AR5")

# ---- checks -------------------------------------------------------------------------------------
with (PROCESSED / "unfccc_ippu_emissions_1990_2024_crt2026.csv").open(encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        if row["category_code"] == "2" and row["inventory_year"] in ("1990", "2000", "2020", "2024"):
            check(f"IPPU {row['inventory_year']} against the processed CRT 2026 series", "Kazakhstan",
                  data["Kazakhstan", "2", int(row["inventory_year"])], float(row["total_ghg_kt_co2eq"]), 0.01)
check("IPPU 2024, value given in the article", "Kazakhstan", data["Kazakhstan", "2", 2024], 25789.9, 0.05)
for year in (2010, 2017):
    check(f"Sum of categories against total IPPU, {year} (AR4)", "Uzbekistan",
          sum(data.get(("Uzbekistan", c, year), 0) for c in SUBCATEGORIES), data["Uzbekistan", "2", year], 0.1)
CEMENT = {"Kazakhstan": ("2.A.1", 2024), "Russia": ("2.A.1", 2024), "Poland": ("2.A", 2020), "South Africa": ("2.A", 2024),
          "Uzbekistan": (None, 2017), "Kyrgyzstan": (None, 2023)}
for country, (category, year) in CEMENT.items():
    reference = data[country, category, year] if category else next(
        float(r["value"]) * (1000 if r["unit"].startswith("Mt") else 1) for r in registry
        if r["country"] == country and r["note"].startswith("Cement") and r["year"] == str(year))
    check(f"Cement CO2, OWID against the national source ({category or 'cement'}, {year}), kt", country,
          cement[country, year], reference, "", "information only; 2.A is wider than cement" if category == "2.A" else "information only")

for path, rows in ((OUT, output), (CHECKS, checks)):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} records to {path}")

# ---- figure 16 --------------------------------------------------------------------------------------
SURFACE, INK, INK2, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#898781"
PARTS = (("2.C", "Metals", BLUE, "white"), ("2.A", "Minerals", GREY, "white"), ("2.B", "Chemicals", "#a9cbf4", INK),
         ("2.F", "Refrigerants and other\nODS substitutes", ORANGE, INK), ("other", "Other", "#dcdad1", INK))
per_person = {r["country"]: r["value"] for r in output if r["indicator"] == "IPPU per person"}
order = sorted(COUNTRIES, key=lambda c: -per_person[c])
MARK = {"Uzbekistan": "*", "Azerbaijan": "**"}
fig, (left, right) = plt.subplots(1, 2, figsize=(7.2, 4.1), gridspec_kw={"width_ratios": (1, 1.75)})
fig.patch.set_facecolor(SURFACE)
for ax in (left, right):
    ax.set_facecolor(SURFACE)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK2, labelsize=8, length=0)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(AXIS)
    ax.set_xticks([])
for position, country in enumerate(order):
    value = per_person[country]
    left.barh(position, value, height=0.62, color=BLUE if country == "Kazakhstan" else GREY)
    left.text(value + 0.03, position, f"{value:.2f}", va="center", fontsize=8, color=INK)
    if country not in structure:
        right.text(1, position, "no breakdown published in the source used", va="center", fontsize=7.5, color=INK2)
        continue
    start = 0
    for key, label, color, ink in PARTS:
        share = structure[country][key]
        right.barh(position, share, left=start, height=0.62, color=color, edgecolor=SURFACE, linewidth=0.8)
        if share >= 5:
            right.text(start + share / 2, position, f"{share:.0f}", ha="center", va="center", fontsize=8, color=ink)
        start += share
left.set_yticks(range(len(order)), [f"{c}{MARK.get(c, '')}, {LATEST[c]}" for c in order], fontsize=8.5, color=INK)
right.set_yticks(range(len(order)), [str(STRUCTURE_YEAR[c] or "") for c in order], fontsize=8, color=INK2)
left.get_yticklabels()[order.index("Kazakhstan")].set_fontweight("bold")
left.set_xlim(0, 2.0)
right.set_xlim(0, 100)
for ax in (left, right):
    ax.set_ylim(len(order) - 0.5, -0.5)
left.set_title("t CO$_2$eq per person", loc="left", fontsize=9, color=INK)
right.set_title("Share of IPPU emissions, %", loc="left", fontsize=9, color=INK)
handles = [plt.Rectangle((0, 0), 1, 1, color=color) for _, _, color, _ in PARTS]
fig.legend(handles, [label for _, label, _, _ in PARTS], ncol=5, frameon=False, fontsize=7.5, labelcolor=INK2,
           loc="lower right", bbox_to_anchor=(0.995, 0.075), columnspacing=1.0, handlelength=1.0, handletextpad=0.5)
fig.text(0.01, 0.012, "GWP100 from AR5, except * AR4 and ** not stated in the source. Years differ. Poland: refrigerants are the "
                      "residual and include all F-gases.", fontsize=6.6, color=INK2)
fig.tight_layout(rect=(0, 0.15, 1, 1))
fig.savefig(FIGURE, dpi=300, facecolor=SURFACE)
plt.close(fig)
print(f"Wrote {FIGURE}")

failed = [c for c in checks if c["result"] == "FAIL"]
for c in checks:
    print(f"{c['result']:4} {c['country']}: {c['check']}: {c['value']} / {c['reference']}")
sys.exit(1 if failed else 0)
