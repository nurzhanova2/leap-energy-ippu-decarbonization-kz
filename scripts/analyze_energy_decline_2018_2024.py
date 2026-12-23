"""What lies behind the fall of Energy emissions from 2018 to 2024.

Blocks written to data/processed/energy_decline_2018_2024.csv (long format):

  raw_check       largest difference between the processed CRT 2026 CSV files and
                  the submitted workbooks (Table1, Table1.A(a)s4), 2010-2024
  emissions       emissions by category in three submissions, Mt CO2eq (AR5)
  liquid_1A5      CO2 of liquid fuel in 1.A.5 above the CRT 2025 emission factor
  residential     liquid fuel added to 1.A.4.b in CRT 2026, set against petrol and
                  diesel supplied to the population in the BNS balance
  gas_1A5         gas in 1.A.5 set against the BNS row "Other consumption"
  gas_balance     gas in the sectoral approach, the reference approach and BNS
  approaches      CO2 in the sectoral and reference approaches (Table1.A(c))
  primary         fossil primary supply in the IEA-format balance of BNS, PJ
  start_year      change to 2024 from different start years, reported and adjusted
  decomposition   the 2018-2024 change split into additive parts, and 1.A.5 by fuel
  comparability   items that limit comparison of categories: gas for power, output of
                  steel and pig iron, coal of non-ferrous metals and refineries

Nothing in the inventory is corrected: "adjusted" series are author calculations
that show how much the trend depends on the items examined.

The BNS balances for 2015-2020 are .xls files inside .rar archives. They are
unpacked to a temporary folder with bsdtar and read with python-calamine;
data/raw/ is not changed.

Run from the repository root:
    python scripts/analyze_energy_decline_2018_2024.py
"""

from concurrent.futures import ProcessPoolExecutor
import csv
import io
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

from openpyxl import load_workbook
from python_calamine import CalamineWorkbook

from inventory_versions import VERSIONS


PROCESSED = Path("data/processed")
RAW_BALANCE = Path("data/raw/bns/energy_balance")
CRF_2023 = Path("data/raw/unfccc_crf_2023/extracted")
OUTPUT = PROCESSED / "energy_decline_2018_2024.csv"
YEARS = range(2010, 2025)
ARCHIVE_YEARS = range(2015, 2021)
GWP = {"ch4": 28, "n2o": 265}  # AR5, as in the CRT
FUELS = ("Liquid fuels", "Solid fuels", "Gaseous fuels")
CATEGORIES = ["1", "1.A.1", "1.A.1.a", "1.A.1.b", "1.A.1.c", "1.A.2", "1.A.2.a", "1.A.2.b", "1.A.3",
              "1.A.4", "1.A.4.a", "1.A.4.b", "1.A.4.c", "1.A.5", "1.B"]
GAS_TJ_PER_MCM = 34.78   # CRT Table1.A(b), 2010-2024
GAS_T_CO2_PER_TJ = 56.1  # IPCC 2006 default
PETROL_TJ_PER_KT, DIESEL_TJ_PER_KT = 44.3, 43.0  # IPCC 2006, vol. 2, Table 1.2
KTOE_TO_PJ = 41.868 / 1000


def num(value):
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).replace(" ", "").replace(",", "."))
    except ValueError:
        return 0.0


def read(name):
    with (PROCESSED / name).open(encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def raw_crt_year(year):
    """Totals and 1.A.5 fuels of one CRT 2026 workbook, read cell by cell."""
    with zipfile.ZipFile(VERSIONS["crt2026"]["path"]) as archive:
        name = next(n for n in archive.namelist() if n.endswith(f"-{year}.xlsx"))
        book = load_workbook(io.BytesIO(archive.read(name)), read_only=True, data_only=True)
    emissions, fuels, approaches, inside = {}, {}, {}, False
    for row in book["Table1"].iter_rows(values_only=True):
        cells = [c for c in row if c is not None]
        match = re.match(r"(Total Energy|1\.[AB](?:\.\d)?(?:\.[a-z])?)\.? ?", str(cells[0])) if len(cells) > 3 else None
        if match:
            code = "1" if match.group(1) == "Total Energy" else match.group(1)
            emissions.setdefault(code, (num(cells[1]) + 28 * num(cells[2]) + 265 * num(cells[3])) / 1000)
    for row in book["Table1.A(a)s4"].iter_rows(values_only=True):
        cells = [c for c in row if c is not None]
        if not cells:
            continue
        label = str(cells[0]).strip()
        if label.startswith("1.A.5"):
            inside = True
        elif label.startswith("1.A.5.a") or label.startswith("a."):
            inside = False if fuels else inside
        if inside:
            fuel = next((f for f in FUELS if label.startswith(f)), None)
            if fuel and fuel not in fuels:
                numbers = [c for c in cells[1:] if isinstance(c, (int, float))]
                fuels[fuel] = (numbers[0], numbers[1]) if len(numbers) > 1 else (0.0, 0.0)
    for row in book["Table1.A(c)"].iter_rows(values_only=True):
        cells = [c for c in row if c is not None]
        if len(cells) > 5:
            for key in ("Liquid", "Solid", "Gaseous", "Total"):
                if str(cells[0]).startswith(key):
                    approaches[key] = [num(c) for c in cells[1:6]]
    return year, emissions, fuels, approaches


def crf_2023_year(year):
    """Emissions of CRF 2023 (Table1s1, Table1s2) in AR5 terms, Mt CO2eq."""
    path = next(CRF_2023.glob(f"KAZ_2023_{year}_*.xlsx"))
    book = load_workbook(path, read_only=True, data_only=True)
    out, top = {}, ""
    for sheet in ("Table1s1", "Table1s2"):
        for row in book[sheet].iter_rows(values_only=True):
            cells = [c for c in row if c is not None]
            if len(cells) < 4:
                continue
            label = str(cells[0]).strip()
            value = (num(cells[1]) + GWP["ch4"] * num(cells[2]) + GWP["n2o"] * num(cells[3])) / 1000
            if label.startswith("Total Energy"):
                out["1"] = value
            elif re.match(r"[AB]\. ", label):
                top = label[0]
                if top == "B":
                    out["1.B"] = value
            elif top == "A" and re.match(r"[1-5]\. ", label):
                out[f"1.A.{label[0]}"] = value
    return year, out


def balance_archives():
    """Rows of the physical-unit balance: {year: {fuel: {flow: value}}}, thousand t or mln m3."""
    flows = {"own": "собственные нужды", "other": "Прочее потребление", "population": "населению",
             "power": "электрической и теп", "processing": "переработку в другие", "output": r"Производство \(",
             "feedstock": "нетопливной продукции", "material": "нетопливные нужды"}
    fuels = {"petrol": "Бензин моторный", "diesel": "Газойли", "associated_gas": "Газ нефтяной попутный",
             "stripped_gas": "Газ отбензиненный", "natural_gas": "Газ природный"}
    result = {}
    with tempfile.TemporaryDirectory() as folder:
        for year in ARCHIVE_YEARS:
            target = Path(folder) / str(year)
            target.mkdir()
            subprocess.run(["bsdtar", "-xf", str(RAW_BALANCE / f"bns_energy_balance_{year}_ru.rar"), "-C", str(target)],
                           check=True)
            table = result.setdefault(year, {})
            for path in sorted(target.rglob("*.xls")):
                book = CalamineWorkbook.from_path(str(path))
                for sheet in book.sheet_names:
                    if not re.fullmatch(r"(tab2|2)(_\d)?", sheet):
                        continue
                    rows = book.get_sheet_by_name(sheet).to_python()
                    for column in range(max(map(len, rows), default=0)):
                        head = " ".join(str(r[column]) for r in rows[:4] if column < len(r) and isinstance(r[column], str))
                        fuel = next((k for k, text in fuels.items() if text in head), None)
                        if not fuel:
                            continue
                        entry = table.setdefault(fuel, {"commercial_output_header": float("товарный выпуск" in head)})
                        for row in rows:
                            text = " ".join(str(c) for c in row if isinstance(c, str))
                            for flow, pattern in flows.items():
                                if re.search(pattern, text) and column < len(row):
                                    entry[flow] = num(row[column]) / 1000
    return result


def iea_primary():
    """Fossil total primary supply by year from the IEA-format workbook, PJ."""
    book = load_workbook(RAW_BALANCE / "bns_energy_balance_iea_format_timeseries_ru.xlsx", read_only=True, data_only=True)
    out = {}
    for year in range(2014, 2024):
        rows = list(book[str(year)].iter_rows(values_only=True))
        head = next(r for r in rows if str(r[0]).startswith("Статьи"))
        line = next(r for r in rows if str(r[0]).startswith("Общее первичное"))
        names = {"coal": "Уголь", "crude oil": "Нефть", "oil products": "Нефтепродукты", "gas": "Газ природный"}
        out[year] = {k: num(line[list(head).index(v)]) * KTOE_TO_PJ for k, v in names.items()}
    return out


def main():
    rows = []

    def add(block, source, year, item, value, unit):
        rows.append({"block": block, "source": source, "year": year, "item": item, "value": round(value, 4), "unit": unit})

    emissions, fuels = {}, {}
    for version, suffix in (("CRT 2026", "2024_crt2026"), ("CRT 2025", "2023")):
        for r in read(f"unfccc_energy_emissions_1990_{suffix}.csv"):
            if r["category_code"] in CATEGORIES:
                emissions[version, int(r["inventory_year"]), r["category_code"]] = num(r["co2_ch4_n2o_kt_co2eq_ar5"]) / 1000
        for r in read(f"unfccc_energy_fuel_combustion_1990_{suffix}.csv"):
            fuels[version, int(r["inventory_year"]), r["category_code"], r["fuel"]] = (num(r["consumption_tj"]), num(r["co2_kt"]))

    with ProcessPoolExecutor(max_workers=4) as pool:
        raw = {year: rest for year, *rest in pool.map(raw_crt_year, YEARS)}
        for year, values in pool.map(crf_2023_year, range(2010, 2022)):
            for code, value in values.items():
                emissions["CRF 2023", year, code] = value

    def fuel(version, year, code, name, index=0):
        return fuels.get((version, year, code, name), (0.0, 0.0))[index]

    # 1. Processed files against the submitted workbooks
    for year in YEARS:
        table, raw_fuels, _ = raw[year]
        checked = [c for c in CATEGORIES if c in table]
        if len(checked) != len(CATEGORIES) or len(raw_fuels) != 3:
            raise SystemExit(f"{year}: incomplete raw reading {sorted(table)} {raw_fuels}")
        add("raw_check", "CRT 2026", year, "largest category difference",
            max(abs(table[c] - emissions["CRT 2026", year, c]) for c in checked), "Mt CO2eq")
        add("raw_check", "CRT 2026", year, "largest 1.A.5 fuel difference",
            max(abs(raw_fuels[f][0] - fuel("CRT 2026", year, "1.A.5", f)) for f in FUELS), "TJ")

    # 2. Emissions by category and submission
    for (version, year, code), value in sorted(emissions.items(), key=lambda x: (x[0][0], x[0][1], CATEGORIES.index(x[0][2]))):
        if year in YEARS:
            add("emissions", version, year, code, value, "Mt CO2eq")

    # 3. Liquid fuel in 1.A.5
    excess = {}
    for year in YEARS:
        tj, co2 = (fuel("CRT 2026", year, "1.A.5", "Liquid fuels", i) for i in (0, 1))
        add("liquid_1A5", "CRT 2026", year, "consumption", tj / 1000, "PJ")
        add("liquid_1A5", "CRT 2026", year, "implied emission factor", co2 / tj * 1000, "t CO2/TJ")
        excess[year] = 0.0
        if year < 2024:
            tj_old, co2_old = (fuel("CRT 2025", year, "1.A.5", "Liquid fuels", i) for i in (0, 1))
            add("liquid_1A5", "CRT 2025", year, "consumption", tj_old / 1000, "PJ")
            add("liquid_1A5", "CRT 2025", year, "implied emission factor", co2_old / tj_old * 1000, "t CO2/TJ")
            value = (co2 - tj * co2_old / tj_old) / 1000
            add("liquid_1A5", "author calculation", year, "CO2 above the CRT 2025 factor", value, "Mt CO2")
            excess[year] = value if year <= 2018 else 0.0

    # 4. Liquid fuel added to the residential sector
    balance = balance_archives()
    added = {}
    for year in YEARS:
        added[year] = 0.0
        if year < 2024:
            tj, co2 = (fuel("CRT 2026", year, "1.A.4.b", "Liquid fuels", i)
                       - fuel("CRT 2025", year, "1.A.4.b", "Liquid fuels", i) for i in (0, 1))
            add("residential", "CRT 2026 minus CRT 2025", year, "liquid fuel added to 1.A.4.b", tj / 1000, "PJ")
            add("residential", "CRT 2026 minus CRT 2025", year, "CO2 added to 1.A.4.b", co2 / 1000, "Mt CO2")
            added[year] = co2 / 1000
    road = {}
    for r in read("unfccc_energy_fuel_combustion_1990_2024_crt2026.csv"):
        if r["category_code"] == "1.A.3.b" and r["fuel"] == "Gasoline":
            road[int(r["inventory_year"])] = num(r["consumption_tj"]) / 1000
    for year in ARCHIVE_YEARS:
        petrol, diesel = balance[year]["petrol"], balance[year]["diesel"]
        supplied = petrol["population"] * PETROL_TJ_PER_KT / 1000, diesel["population"] * DIESEL_TJ_PER_KT / 1000
        add("residential", "BNS balance", year, "petrol supplied to population", supplied[0], "PJ")
        add("residential", "BNS balance", year, "diesel supplied to population", supplied[1], "PJ")
        add("residential", "BNS balance", year, "petrol and diesel supplied to population", sum(supplied), "PJ")
        domestic = sum(petrol.get(k, 0) for k in ("own", "other", "population", "power", "processing", "feedstock", "material"))
        add("residential", "BNS balance", year, "petrol, all domestic uses", domestic * PETROL_TJ_PER_KT / 1000, "PJ")
        if year in road:
            add("residential", "CRT 2026", year, "petrol in road transport", road[year], "PJ")
            add("residential", "author calculation", year, "petrol counted twice, at least",
                road[year] + supplied[0] - domestic * PETROL_TJ_PER_KT / 1000, "PJ")

    # 5. Gas in 1.A.5
    for year in YEARS:
        tj, co2 = (fuel("CRT 2026", year, "1.A.5", "Gaseous fuels", i) for i in (0, 1))
        add("gas_1A5", "CRT 2026", year, "gas in 1.A.5", tj / 1000, "PJ")
        add("gas_1A5", "CRT 2026", year, "CO2 from gas in 1.A.5", co2 / 1000, "Mt CO2")
        if year in ARCHIVE_YEARS:
            total = 0.0
            for name in ("associated_gas", "stripped_gas"):
                entry = balance[year].get(name, {})
                total += entry.get("other", 0.0)
                for flow in ("output", "processing", "other"):
                    add("gas_1A5", "BNS balance", year, f"{name}: {flow}", entry.get(flow, 0.0), "mln m3")
                add("gas_1A5", "BNS balance", year, f"{name}: header says commercial output",
                    entry.get("commercial_output_header", 0.0), "0/1")
            add("gas_1A5", "author calculation", year, "both rows at 34.78 TJ/mln m3", total * GAS_TJ_PER_MCM / 1000, "PJ")

    # 6. Gas in three accounts
    sectors = ("1.A.1", "1.A.2", "1.A.3", "1.A.4", "1.A.5")
    for year in YEARS:
        for code in sectors:
            add("gas_balance", "CRT 2026", year, code, fuel("CRT 2026", year, code, "Gaseous fuels") / 1000, "PJ")
        data = raw[year][2]["Gaseous"]
        add("gas_balance", "CRT 2026", year, "sectoral approach", data[3], "PJ")
        add("gas_balance", "CRT 2026", year, "reference approach", data[0], "PJ")
    use = {"input": ("Transformation Sector",), "own": ("Consumption in Energy Sector", "Consumption in the energy sector"),
           "final": ("Final energy consumption",)}
    for year in (2021, 2022, 2023, 2024):
        total = 0.0
        for key, starts in use.items():
            for r in read("bns_energy_balance_2021_2025.csv"):
                if (r["balance_year"] == str(year) and r["unit_basis"] == "physical units"
                        and r["product_group"] in ("Gas", "Natural gas") and r["flow_label"].startswith(starts)
                        and r["row_level"] == "section_total" and num(r["value"]) > 0):
                    add("gas_balance", "BNS balance", year, f"{key}: {r['flow_label']}",
                        num(r["value"]) * GAS_TJ_PER_MCM / 1000, "PJ")
                    total += num(r["value"]) * GAS_TJ_PER_MCM / 1000
        add("gas_balance", "BNS balance", year, "input, own use and final energy use", total, "PJ")

    # 7. Sectoral and reference approaches
    for year in YEARS:
        for key, data in raw[year][2].items():
            add("approaches", "CRT 2026", year, f"{key}: reference approach", data[2] / 1000, "Mt CO2")
            add("approaches", "CRT 2026", year, f"{key}: sectoral approach", data[4] / 1000, "Mt CO2")
            add("approaches", "CRT 2026", year, f"{key}: sectoral minus reference", (data[4] - data[2]) / 1000, "Mt CO2")

    # 8. Primary supply in the national balance (IEA format)
    primary = iea_primary()
    for year, data in primary.items():
        for name, value in data.items():
            add("primary", "BNS balance, IEA format", year, name, value, "PJ")
        add("primary", "BNS balance, IEA format", year, "fossil fuels", sum(data.values()), "PJ")

    # 9. Change to 2024 from different start years
    series = {
        "reported": lambda y: emissions["CRT 2026", y, "1"],
        "without 1.A.5": lambda y: emissions["CRT 2026", y, "1"] - emissions["CRT 2026", y, "1.A.5"],
        "less excess CO2 of liquid 1.A.5 and residential motor fuel":
            lambda y: emissions["CRT 2026", y, "1"] - excess[y] - added[y],
        "without 1.A.5 and residential motor fuel":
            lambda y: emissions["CRT 2026", y, "1"] - emissions["CRT 2026", y, "1.A.5"] - added[y],
        "reference approach, CO2": lambda y: raw[y][2]["Total"][2] / 1000,
    }
    for name, function in series.items():
        for year in YEARS:
            add("start_year", "author calculation", year, f"{name}: level", function(year), "Mt")
            add("start_year", "author calculation", year, f"{name}: change to 2024", function(2024) - function(year), "Mt")
            add("start_year", "author calculation", year, f"{name}: change to 2024, %",
                (function(2024) / function(year) - 1) * 100, "%")

    # 10. Additive split of the 2018-2024 change
    def change(code):
        return emissions["CRT 2026", 2024, code] - emissions["CRT 2026", 2018, code]

    other = series["without 1.A.5 and residential motor fuel"]
    split = {
        "excess CO2 of liquid fuel in 1.A.5": -excess[2018],
        "motor fuel added to 1.A.4.b": -added[2018],
        "remaining change of 1.A.5": change("1.A.5") + excess[2018],
        "all other categories": other(2024) - other(2018),
        "total": change("1"),
    }
    for name, value in split.items():
        add("decomposition", "author calculation", 2024, f"2018-2024: {name}", value, "Mt CO2eq")
    for code in CATEGORIES:
        add("decomposition", "CRT 2026", 2024, f"2018-2024: {code}", change(code), "Mt CO2eq")
    for name in FUELS:
        add("decomposition", "CRT 2026", 2024, f"2018-2024: 1.A.5, CO2 of {name.lower()}",
            (fuel("CRT 2026", 2024, "1.A.5", name, 1) - fuel("CRT 2026", 2018, "1.A.5", name, 1)) / 1000, "Mt CO2")

    # 11. Comparability of categories between years
    for year in YEARS:
        add("comparability", "CRT 2026", year, "gas in 1.A.1.a", fuel("CRT 2026", year, "1.A.1.a", "Gaseous fuels") / 1000, "PJ")
        for code in ("1.A.1.a", "1.A.1.b", "1.A.2.a", "1.A.2.b"):
            add("comparability", "CRT 2026", year, f"solid fuel in {code}", fuel("CRT 2026", year, code, "Solid fuels") / 1000, "PJ")
            if code == "1.A.1.b":
                add("comparability", "CRT 2026", year, "CO2 of solid fuel in 1.A.1.b",
                    fuel("CRT 2026", year, code, "Solid fuels", 1) / 1000, "Mt CO2")
    for year in ARCHIVE_YEARS:
        for name in ("natural_gas", "associated_gas", "stripped_gas"):
            add("comparability", "BNS balance", year, f"{name} for power and heat",
                balance[year].get(name, {}).get("power", 0.0) * GAS_TJ_PER_MCM / 1000, "PJ")
    for r in read("unfccc_ippu_activity_data_1990_2024_crt2026.csv"):
        values = list(r.values())
        if values[3] in ("2.C.1.a", "2.C.1.b") and values[5] in ("Steel production", "Pig iron production") and int(values[2]) in YEARS:
            add("comparability", "CRT 2026", int(values[2]), values[5], num(values[6]), "kt")

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{OUTPUT}: {len(rows)} rows")


if __name__ == "__main__":
    main()
