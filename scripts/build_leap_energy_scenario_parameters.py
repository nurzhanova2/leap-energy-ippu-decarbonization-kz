"""Build the parameter file of the seven energy scenarios in two demand variants.

Writes data/metadata/leap_energy_scenario_parameters.csv, which
scripts/analyze_leap_energy_scenarios.py reads. Every row names its basis:
the lever rows it rests on (K... in energy_scenario_levers_kz.csv, N... in
energy_scenario_levers_international.csv, row numbers of
power_sector_kz_sourced_values.csv) or "author assumption".

This is a first pass. The scenarios are exploratory: they are not forecasts,
not cost-optimal pathways and not an assessment of NDC compliance.

Scenarios
1 Baseline           demand grows; technology and fuel mix as in 2024
2 Official plans     baseline demand; power mix from official documents
3 Coal to gas        gas replaces coal in power, heat and buildings
4 Low-carbon power   generation mix of the carbon-neutral scenario of
                     Zhakiyev et al. (2023); nuclear output starts in 2035,
                     as in scenario 2, and coal covers its share before that
5 Efficiency         building retrofits, efficiency, road electrification
6 Methane            abatement of fugitive methane
7 Combined           3 (buildings and heat), 4, 5 and 6 together

Demand growth. Every scenario is built twice, as "<name> (high demand)" and
"<name> (low demand)"; the two variants differ only in the growth of energy
use of the producing sectors.
- GDP (both variants): yearly indices of the MNE forecast for 2025-2029;
  2030-2035 at the rate that gives the official 4.5% average for 2026-2035;
  then an assumed rate.
- Residential fuels and heat (both variants): population (UN WPP 2024,
  medium variant).
- High demand. Electricity: index of the Ministry of Energy consumption
  forecast to 2032. Other energy use of producing sectors: GDP growth to the
  power of the elasticity that the same forecast implies between electricity
  demand and GDP, 2024-2032. After 2032 electricity follows the same rule.
- Low demand. Electricity: index of total generation in the reference
  scenario of Zhakiyev et al. (2023), Table 3; the 2024 value of that series
  is interpolated between its 2020 and 2025 columns. Other energy use of
  producing sectors: GDP growth to the power of the elasticity that this
  series implies for 2024-2050. In 2026-2032 this path lies below the
  Ministry forecast.
"""

import csv
from math import log
from pathlib import Path
import re


META = Path("data/metadata")
PROCESSED = Path("data/processed")
OUTPUT = META / "leap_energy_scenario_parameters.csv"
BASE_YEAR, LAST_YEAR = 2024, 2050
POINTS = [2025, 2026, 2027, 2028, 2029, 2030, 2032, 2035, 2040, 2045, 2050]
GDP_GROWTH_AFTER_2035 = 3.0      # % per year, author assumption
NUCLEAR_HOURS = 8760
NUCLEAR_FIRST_YEAR = 2035          # year of the 2.4 GW plan (K197); start in that year is an author assumption
EV_ENERGY_RATIO = 0.33           # electricity per unit of motor fuel replaced, author assumption
SCENARIOS = ["Baseline", "Official plans", "Coal to gas", "Low-carbon power", "Efficiency", "Methane", "Combined"]


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(text):
    """First number in a source value such as "105,6", "2,4 ГВт" or "119 995,5"."""
    match = re.search(r"-?\d[\d  ]*(?:[.,]\d+)?", text)
    return float(match.group(0).replace(" ", "").replace(" ", "").replace(",", "."))


kz = {row["lever_id"]: row for row in read(META / "energy_scenario_levers_kz.csv")}
intl = {row["lever_id"]: row for row in read(META / "energy_scenario_levers_international.csv")}
power = read(PROCESSED / "power_sector_kz_sourced_values.csv")
plan = read(PROCESSED / "leap_energy_branch_plan_2024_crt2026.csv")
drivers = read(PROCESSED / "energy_demand_drivers_kz.csv")
fugitive_ad = read(PROCESSED / "unfccc_energy_fugitive_1990_2024_crt2026.csv")


def K(lever_id):
    return number(kz[lever_id]["value"])


def N(lever_id):
    return number(intl[lever_id]["value"])


rows = []


def add(scenario, parameter, target, year, value, basis, note="", from_fuel="", to_fuel="", ratio=""):
    rows.append({
        "scenario": scenario, "parameter": parameter, "target": target, "from_fuel": from_fuel, "to_fuel": to_fuel,
        "substitution_ratio": ratio, "year": year, "value": round(value, 6), "basis": basis, "note": note,
    })


# ---- drivers ------------------------------------------------------------------
gdp = {BASE_YEAR: 1.0}
for year, lever in zip(range(2025, 2030), ("K055", "K056", "K057", "K058", "K059")):
    gdp[year] = gdp[year - 1] * K(lever) / 100
ten_year = (1 + K("K085") / 100) ** 10                      # 2026-2035 official average
rate_2030_2035 = (ten_year / (gdp[2029] / gdp[2025])) ** (1 / 6) - 1
for year in range(2030, LAST_YEAR + 1):
    rate = rate_2030_2035 if year <= 2035 else GDP_GROWTH_AFTER_2035 / 100
    gdp[year] = gdp[year - 1] * (1 + rate)

consumption = {}
for index, row in enumerate(power, start=2):
    if row["topic"] == "forecast_demand" and row["item"] == "Electricity consumption | UPS Kazakhstan total" \
            and "2026_2032" in row["source_file"]:
        consumption[int(row["year"])] = (number(row["value"]), index)
base_consumption = next((number(row["value"]) / 1000, index) for index, row in enumerate(power, start=2)
                        if row["topic"] == "consumption" and row["item"] == "Total electricity consumption"
                        and row["year"] == "2024")
GDP_BASIS = "K055-K059; K085 (derived: 2030-2035 rate from the 2026-2035 average); after 2035 author assumption"

# high demand: Ministry of Energy forecast
high = {BASE_YEAR: 1.0}
for year, (value, _) in consumption.items():
    high[year] = value / base_consumption[0]
high_elasticity = log(high[2032]) / log(gdp[2032])
high[2025] = gdp[2025] ** high_elasticity                   # the forecast starts in 2026
for year in range(2033, LAST_YEAR + 1):
    high[year] = high[year - 1] * (gdp[year] / gdp[year - 1]) ** high_elasticity
HIGH_BASIS = (f"power_sector_kz_sourced_values.csv rows {min(i for _, i in consumption.values())}-"
              f"{max(i for _, i in consumption.values())} and {base_consumption[1]}")

# low demand: reference scenario of Zhakiyev et al. (2023), Table 3, total generation
reference = {2020: N("N269"), 2025: N("N270"), 2030: N("N271"), 2040: N("N272"), 2050: N("N273")}


def between(series, year):
    earlier = max(y for y in series if y <= year)
    later = min(y for y in series if y >= year)
    if earlier == later:
        return series[year]
    return series[earlier] + (year - earlier) / (later - earlier) * (series[later] - series[earlier])


low = {year: between(reference, year) / between(reference, BASE_YEAR) for year in range(BASE_YEAR, LAST_YEAR + 1)}
low_elasticity = log(low[LAST_YEAR]) / log(gdp[LAST_YEAR])
LOW_BASIS = "N269-N273 (Zhakiyev et al. 2023, Table 3, reference scenario, total generation)"

VARIANTS = {
    "high demand": (high, high_elasticity, HIGH_BASIS,
                    f"{HIGH_BASIS}; after 2032 the same elasticity rule",
                    "brings electricity use to the official consumption index"),
    "low demand": (low, low_elasticity, LOW_BASIS,
                   f"{LOW_BASIS}; 2024 interpolated between the 2020 and 2025 columns; linear between table years",
                   "brings electricity use to the generation index of the reference scenario"),
}
electricity, elasticity, DEMAND_BASIS, ELECTRICITY_BASIS, ELECTRICITY_NOTE = VARIANTS["high demand"]
producing = {year: gdp[year] ** elasticity for year in gdp}

wpp = {int(row["year"]): float(row["value"]) for row in drivers if row["indicator"] == "population_un_wpp_medium_1jul"}
population = {year: wpp[year] / wpp[BASE_YEAR] for year in range(BASE_YEAR, LAST_YEAR + 1)}

subsectors = sorted({row["branch_path"] for row in plan if row["branch_type"] == "category"})
has_electricity = {row["branch_path"].rsplit("\\", 1)[0] for row in plan
                   if row["branch_type"] == "technology" and row["fuel"] == "Electricity"}


def demand_growth(scenario):
    for path in subsectors:
        residential = path.endswith("Residential")
        index = population if residential else producing
        for year in POINTS:
            add(scenario, "activity_index", path, year, index[year],
                "UN WPP 2024 medium variant (energy_demand_drivers_kz.csv)" if residential
                else f"{GDP_BASIS}; elasticity derived from {DEMAND_BASIS}",
                "population index" if residential else f"GDP index ^ {elasticity:.3f}")
            if path in has_electricity:
                add(scenario, "intensity_factor", f"{path}\\Electricity", year, electricity[year] / index[year],
                    ELECTRICITY_BASIS, ELECTRICITY_NOTE)


# fugitive production indices
oil_2024 = next(float(row["activity_value"]) for row in fugitive_ad
                if row["inventory_year"] == "2024" and row["category_code"] == "1.B.2.a.i") / 1000
oil = {2025: K("K082") / oil_2024, 2029: K("K083") / oil_2024}
coal = {2025: K("K180") / K("K184")}
COAL_PRODUCTS = ("Coal concentrate", "Energy hard coal", "Lignite (brown coal)")


def coal_flow(label):
    return sum(abs(float(row["value"])) for row in read(PROCESSED / "bns_energy_balance_2021_2025.csv")
               if row["balance_year"] == "2024" and row["unit_basis"] == "TJ" and row["product"] in COAL_PRODUCTS
               and row["flow_label"].startswith(label))


coal_domestic_share = 1 - coal_flow("Exports") / coal_flow("Production (extraction)")


def production(scenario):
    for source in ("Oil", "Venting", "Flaring"):
        for year, value in oil.items():
            add(scenario, "fugitive_index", source, year, value, "K082, K083; CRT 2026 Table1.B.2 (2024 production)",
                "oil production index; held after 2029 (no official outlook)")
    for source in ("Coal mining underground", "Coal mining surface"):
        add(scenario, "fugitive_coal_link", source, BASE_YEAR, round(coal_domestic_share, 4),
            "bns_energy_balance_2021_2025.csv, 2024, TJ: 1 - exports / production of coal",
            "share of coal production that follows coal use in the model; exports held at the 2024 level (author assumption)")
    add(scenario, "fugitive_index", "Solid fuel transformation and other", 2025, coal[2025], "K180, K184",
        "coal production index; held after 2025 (no official outlook)")


# ---- power mix ------------------------------------------------------------------
generation_twh = sum(float(row["value"]) for row in plan
                     if row["variable"] == "Historical Production" and "Electricity generation" in row["branch_path"]) / 3600
base_share = {row["branch_path"].split("\\")[-1]: float(row["value"]) for row in plan
              if row["variable"] == "Process Share" and "Electricity generation" in row["branch_path"]}
heat_share = {row["branch_path"].split("\\")[-1]: float(row["value"]) for row in plan
              if row["variable"] == "Process Share" and "Heat production" in row["branch_path"]}
E, H = "Electricity generation", "Heat production"


def official_plans(scenario):
    gas = K("K165")
    for year in (2029, LAST_YEAR):
        add(scenario, "process_share", f"{E}\\Natural gas", year, gas, "K165, K166",
            "gas plan 2025-2029; held after 2029 (no later official target)")
    res_2030 = K("K047")
    variable = base_share["Wind"] + base_share["Solar"]
    nuclear = K("K197") * NUCLEAR_HOURS * N("N285") / 1000 / (generation_twh * electricity[2035]) * 100
    hydro = K("K297")
    alternative_2050 = K("K048")
    for name in ("Wind", "Solar"):
        part = base_share[name] / variable
        add(scenario, "process_share", f"{E}\\{name}", 2030, res_2030 * part, "K047",
            "15% RES target for 2030, split between wind and solar in 2024 proportions; small hydro and bio not separated. "
            "The RES line of the Ministry balance (K205) is not used: it is unclear whether it covers new plants only")
        add(scenario, "process_share", f"{E}\\{name}", LAST_YEAR, (alternative_2050 - hydro - nuclear) * part, "K048",
            "50% alternative sources by 2050 read as wind + solar + hydro + nuclear (author reading)")
    for year in (NUCLEAR_FIRST_YEAR, LAST_YEAR):
        add(scenario, "process_share", f"{E}\\Nuclear", year, nuclear, "K197; N285",
            "2.4 GW at capacity factor 0.9 over the generation of 2035 (derived); first year 2035 is an author assumption")
        add(scenario, "process_share", f"{E}\\Hydro", year, hydro, "K297", "Energy Balance to 2035 as cited by IEA (2022)")
    add(scenario, "process_share", f"{E}\\Nuclear", NUCLEAR_FIRST_YEAR - 1, 0.0, "author assumption", "no nuclear output before 2035")


def coal_to_gas_power(scenario):
    step = (K("K295") - base_share["Natural gas"]) / (2035 - BASE_YEAR)   # percentage points per year
    for module, shares in ((E, base_share), (H, heat_share)):
        for year in (2035, LAST_YEAR):
            add(scenario, "process_share", f"{module}\\Natural gas", year, shares["Natural gas"] + step * (year - BASE_YEAR),
                "K295" if year == 2035 and module == E else "K295; author assumption",
                "gas share of generation in the Energy Balance to 2035" if year == 2035 and module == E
                else "same pace in percentage points continued to 2050 and applied to heat production")
        for name, share in shares.items():
            if name not in ("Natural gas", "Coal"):
                add(scenario, "process_share", f"{module}\\{name}", LAST_YEAR, share, "branch plan 2024",
                    "held at the base-year share so that gas replaces coal only")


def coal_to_gas_buildings(scenario):
    for path in subsectors:
        if path.endswith(("Residential", "Commercial and public services")):
            add(scenario, "fuel_shift", path, 2040, 1.0, "K314 (draft Doctrine, as reported by IEA 2022)",
                "decentralised coal heating replaced by 2040; replaced by gas at equal energy (author assumption)",
                from_fuel="Coal", to_fuel="Natural gas", ratio=1.0)


def low_carbon_power(scenario):
    table = {"Coal": (168, 169, 170), "Natural gas": (180, 181, 182), "Nuclear": (216, 217, 218),
             "Solar": (228, 229, 230), "Wind": (240, 241, 242), "Hydrogen": (264, 265, 266)}
    hydro = ((192, 204), (193, 205), (194, 206))
    share = {(name, year): 100 * N(f"N{ids[position]}") / N(f"N{276 + position}")
             for name, ids in table.items() for position, year in enumerate((2030, 2040, 2050))}

    def on_source_path(name, year):              # linear between the 2030 and 2040 columns
        return share[(name, 2030)] + (year - 2030) / 10 * (share[(name, 2040)] - share[(name, 2030)])

    # The source has nuclear output in 2030; no plant can run by then, so it starts in the year of the
    # official plan and coal covers the missing share until then (author assumption).
    first = NUCLEAR_FIRST_YEAR
    delay = "nuclear output starts in 2035 as in Official plans, coal covers its share before that (author assumption)"
    add(scenario, "process_share", f"{E}\\Nuclear", first - 1, 0.0, "author assumption", delay)
    add(scenario, "process_share", f"{E}\\Nuclear", first, on_source_path("Nuclear", first),
        "N216, N217, N276, N277; author assumption", f"interpolated between 2030 and 2040 of the source; {delay}")
    for year in (2030, first - 1):
        add(scenario, "process_share", f"{E}\\Coal", year, on_source_path("Coal", year) + on_source_path("Nuclear", year),
            "N168, N169, N216, N217, N276, N277; author assumption", f"coal and nuclear shares of the source together; {delay}")
    add(scenario, "process_share", f"{E}\\Coal", first, on_source_path("Coal", first),
        "N168, N169, N276, N277", "interpolated between 2030 and 2040 of the source")
    for position, year in enumerate((2030, 2040, 2050)):
        total = N(f"N{276 + position}")
        for name, ids in table.items():
            if year < first and name in ("Nuclear", "Coal"):
                continue                         # set above
            add(scenario, "process_share", f"{E}\\{name}", year, 100 * N(f"N{ids[position]}") / total,
                f"N{ids[position]}, N{276 + position}", "Zhakiyev et al. (2023), Table 3, carbon-neutral scenario: share of generation")
        large, small = hydro[position]
        add(scenario, "process_share", f"{E}\\Hydro", year, 100 * (N(f"N{large}") + N(f"N{small}")) / total,
            f"N{large}, N{small}, N{276 + position}", "large and small hydropower together")


def efficiency(scenario):
    retrofit, saving = N("N305") / 100, 0.5
    for path in subsectors:
        if path.endswith(("Residential", "Commercial and public services")):
            for fuel in ("Heat", "Coal", "Natural gas", "Oil products", "Biomass"):
                for year in (2030, 2040, 2050):
                    add(scenario, "intensity_factor", f"{path}\\{fuel}", year, 1 - retrofit * (year - 2023) * saving,
                        "N305; K352",
                        "2% of the building stock retrofitted each year from 2023, each saving 50% (derived; "
                        "the source says savings potential is above 50% on average)")
        if "\\Industry\\" in path or path.endswith(("Petroleum refining", "Solid fuels and other energy industries")):
            cut, span = N("N300") / 100, 2060 - 2022
            add(scenario, "intensity_factor", path, LAST_YEAR, (1 - cut) ** ((LAST_YEAR - BASE_YEAR) / span), "N300",
                "World Bank (2022): efficiency cuts energy use by 22% over 2022-2060; same yearly rate applied to 2050 "
                "(derived). Replaced for electricity by the electricity rule of the demand growth")
    road = "Demand\\Transport\\Road"
    for year, lever in ((2040, "N084"), (2045, "N085")):
        share = N(lever) / 100
        fraction = share / (EV_ENERGY_RATIO + share * (1 - EV_ENERGY_RATIO))
        for fuel in ("Gasoline", "Diesel", "LPG"):
            add(scenario, "fuel_shift", road, year, fraction, f"{lever}; author assumption",
                "IEA NZE share of electricity in road energy use, taken ten years later than in the global pathway; "
                f"an electric vehicle uses {EV_ENERGY_RATIO} of the fuel energy it replaces (author assumption)",
                from_fuel=fuel, to_fuel="Electricity", ratio=EV_ENERGY_RATIO)
    share_2050 = (N("N085") + (N("N086") - N("N085")) * 5 / 15) / 100      # between 2045 and 2060 on the shifted path
    fraction = share_2050 / (EV_ENERGY_RATIO + share_2050 * (1 - EV_ENERGY_RATIO))
    for fuel in ("Gasoline", "Diesel", "LPG"):
        add(scenario, "fuel_shift", road, LAST_YEAR, fraction, "N085, N086; author assumption",
            "interpolated on the shifted IEA NZE path (22% in 2045, 74% in 2060)",
            from_fuel=fuel, to_fuel="Electricity", ratio=EV_ENERGY_RATIO)


def methane(scenario):
    first = 1 - N("N117") / 100
    for source, lever, remaining in (("Oil", "N104", 0.25), ("Natural gas", "N104", 0.25), ("Venting", "N104", 0.25),
                                     ("Flaring", "N104", 0.25), ("Coal mining underground", "N105", 0.5),
                                     ("Coal mining surface", "N105", 0.5)):
        add(scenario, "fugitive_factor", f"{source}\\ch4", 2035, first, "N117",
            "NDC target for fugitive methane as reported by the IEA Global Methane Tracker 2026; to be checked against the NDC")
        add(scenario, "fugitive_factor", f"{source}\\ch4", LAST_YEAR, remaining, lever,
            "share abatable with existing technology (three-quarters for oil and gas, about half for coal, global); "
            "reached by 2050 (author assumption)")


for variant, settings in VARIANTS.items():
    electricity, elasticity, DEMAND_BASIS, ELECTRICITY_BASIS, ELECTRICITY_NOTE = settings
    producing = {year: gdp[year] ** elasticity for year in gdp}
    print(f"{variant}: electricity index 2032 {electricity[2032]:.3f}, 2050 {electricity[2050]:.3f}; "
          f"elasticity {elasticity:.3f}; producing-sector index 2050 {producing[2050]:.3f}")

    def label(name):
        return f"{name} ({variant})"

    for name in SCENARIOS:
        demand_growth(label(name))
        production(label(name))
    official_plans(label("Official plans"))
    coal_to_gas_power(label("Coal to gas"))
    coal_to_gas_buildings(label("Coal to gas"))
    low_carbon_power(label("Low-carbon power"))
    efficiency(label("Efficiency"))
    methane(label("Methane"))
    low_carbon_power(label("Combined"))
    coal_to_gas_buildings(label("Combined"))
    efficiency(label("Combined"))
    methane(label("Combined"))
    step = (K("K295") - base_share["Natural gas"]) / (2035 - BASE_YEAR)
    for year in (2035, LAST_YEAR):
        add(label("Combined"), "process_share", f"{H}\\Natural gas", year, heat_share["Natural gas"] + step * (year - BASE_YEAR),
            "K295; author assumption", "coal-to-gas in heat production as in the scenario Coal to gas")
    for name, share in heat_share.items():
        if name not in ("Natural gas", "Coal"):
            add(label("Combined"), "process_share", f"{H}\\{name}", LAST_YEAR, share, "branch plan 2024", "held at the base-year share")

# a later rule for the same key replaces an earlier one (electricity intensity under efficiency)
unique = {}
for row in rows:
    unique[(row["scenario"], row["parameter"], row["target"], row["from_fuel"], row["to_fuel"], row["year"])] = row
with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(unique.values())

print(f"Wrote {len(unique)} records to {OUTPUT}")
print(f"GDP index 2030 {gdp[2030]:.3f}, 2035 {gdp[2035]:.3f}, 2050 {gdp[2050]:.3f}; 2030-2035 rate {100 * rate_2030_2035:.2f}%")
print(f"Population index 2050 {population[2050]:.3f}")
