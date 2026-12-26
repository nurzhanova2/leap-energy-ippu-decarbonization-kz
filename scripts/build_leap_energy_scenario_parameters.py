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
2 Official plans     baseline demand; power mix from official documents:
                     nuclear 2.4 GW in 2035, 6.0 GW in 2040, 8.4 GW in 2050;
                     wind and solar take what nuclear and hydro leave of the
                     50% of alternative sources in 2050
3 Coal to gas        gas replaces coal in power, heat and buildings
4 Low-carbon power   generation mix of the carbon-neutral scenario of
                     Zhakiyev et al. (2023) within physical limits: nuclear
                     starts in 2035 and stays within the capacity of scenario
                     2, hydropower stays within the output projected in the
                     first biennial transparency report, hydrogen is used
                     after 2035 only; coal covers the missing output before
                     2035 and gas from 2035 on
5 Efficiency         building retrofits, efficiency, road electrification
6 Methane            abatement of fugitive methane
7 Combined           3 (buildings and heat), 4, 5 and 6 together

The limits are in GW and TWh, so the shares of generation depend on demand.
scripts/energy_power_mix.py finds them for every year; the parameter file holds
yearly shares and, for information, the limits themselves (nuclear_capacity_gw,
hydro_limit_twh, missing_output_twh; the scenario model does not read them).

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

import energy_power_mix as mix


META = Path("data/metadata")
PROCESSED = Path("data/processed")
OUTPUT = META / "leap_energy_scenario_parameters.csv"
BASE_YEAR, LAST_YEAR = 2024, 2050
POINTS = [2025, 2026, 2027, 2028, 2029, 2030, 2032, 2035, 2040, 2045, 2050]
GDP_GROWTH_AFTER_2035 = 3.0      # % per year, author assumption
HYDROGEN_FULL_YEAR = 2040         # hydrogen is back on the source path, author assumption
NUCLEAR_FIRST_YEAR = 2035          # year of the 2.4 GW plan (K197); no output before it is an author assumption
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


MIX_RULES = {
    "first_year": NUCLEAR_FIRST_YEAR,
    "nuclear_gw": {NUCLEAR_FIRST_YEAR: K("K197"), 2040: K("K363") / 1000, LAST_YEAR: K("K364") / 1000},
    "capacity_factor": N("N285"),
    "official_gas": K("K165"), "official_hydro": K("K297"),
    "official_res_2030": K("K368"), "official_alternative": K("K370"),
    # large and small hydropower, scenario with additional measures; held after 2040
    "hydro_twh": {BASE_YEAR: generation_twh * base_share["Hydro"] / 100, 2025: K("K399") + K("K403"),
                  2030: K("K400") + K("K404"), 2035: K("K401") + K("K405"), 2040: K("K402") + K("K406")},
    "hydrogen_full_from": HYDROGEN_FULL_YEAR,
    "gas_fill_before": 0.0, "gas_fill_after": 1.0,        # share of missing output that gas covers; coal covers the rest
}
LOSSES = next(float(row["value"]) for row in plan if row["variable"] == "Losses" and row["branch_path"].endswith("Electricity"))
NET_IMPORTS = next(float(row["value"]) for row in plan if row["variable"] == "Net imports")
BASE_DEMAND = {(row["branch_path"].rsplit("\\", 1)[0], row["fuel"]): float(row["value"]) for row in plan
               if row["branch_type"] == "technology"}
BASE_DEMAND.update({("Demand\\Energy industries own use\\Not allocated", row["fuel"]): float(row["value"])
                    for row in plan if row["branch_type"] == "note"})


def generation(scenario):
    """Electricity output by year, TWh, from the demand rows already written for the scenario."""
    given, ratios = {}, {}
    for row in rows:
        if row["scenario"] == scenario:
            key = (row["parameter"], row["target"], row["from_fuel"], row["to_fuel"])
            given.setdefault(key, {})[row["year"]] = row["value"]
            if row["substitution_ratio"] != "":
                ratios[key] = row["substitution_ratio"]
    return mix.generation_twh(given, ratios, BASE_DEMAND, LOSSES, NET_IMPORTS)


def add_limits(scenario, limits):
    for name, (unit, series, basis, note) in limits.items():
        for year, value in series.items():
            add(scenario, name, f"{E}\\{unit}", year, value, basis, f"for information, not read by the scenario model; {note}")


NUCLEAR_BASIS = "K197, K363, K364; N285"
NUCLEAR_NOTE = "2.4 GW in 2035, 6.0 GW in 2040, 8.4 GW in 2050, linear between; no output before 2035 (author assumption)"


def official_plans(scenario):
    output = generation(scenario)
    shares = mix.official_mix(output, base_share, MIX_RULES)
    text = {
        "Natural gas": ("K165, K166", "gas plan 2025-2029; held after 2029 (no later official target)"),
        "Hydro": ("K297", "Energy Balance to 2035 as cited by IEA (2022); held after 2035"),
        "Nuclear": (NUCLEAR_BASIS, f"{NUCLEAR_NOTE}; capacity factor 0.9; share of the generation of this scenario (derived)"),
        "Wind": ("K368, K370; author assumption", "wind and solar: 15% in 2030, then linear to what nuclear and hydro leave of the "
                 "50% of alternative sources in 2050 (author reading); split in 2024 proportions"),
    }
    text["Solar"] = text["Wind"]
    for name, series in shares.items():
        for year in range(BASE_YEAR + 1, LAST_YEAR + 1):
            add(scenario, "process_share", f"{E}\\{name}", year, series[year], *text[name])
    add_limits(scenario, {"nuclear_capacity_gw": ("Nuclear", {NUCLEAR_FIRST_YEAR - 1: 0.0, **MIX_RULES["nuclear_gw"]}, NUCLEAR_BASIS, NUCLEAR_NOTE)})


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


def source_mix():
    """Zhakiyev et al. (2023), Table 3, carbon-neutral scenario: share of generation, %, and the rows used."""
    table = {"Coal": ((168,), (169,), (170,)), "Natural gas": ((180,), (181,), (182,)), "Nuclear": ((216,), (217,), (218,)),
             "Solar": ((228,), (229,), (230,)), "Wind": ((240,), (241,), (242,)), "Hydrogen": ((264,), (265,), (266,)),
             "Hydro": ((192, 204), (193, 205), (194, 206))}
    share = {name: {year: 100 * sum(N(f"N{i}") for i in ids[position]) / N(f"N{276 + position}")
                    for position, year in enumerate((2030, 2040, 2050))} for name, ids in table.items()}
    basis = {name: ", ".join(f"N{i}" for group in ids for i in group) + ", N276-N278" for name, ids in table.items()}
    return share, basis


SOURCE_SHARE, SOURCE_BASIS = source_mix()


def low_carbon_power(scenario):
    """Call last: the shares depend on the demand of the scenario."""
    shares, missing = mix.low_carbon_mix(generation(scenario), base_share, SOURCE_SHARE, MIX_RULES)
    path = "Zhakiyev et al. (2023), Table 3, carbon-neutral scenario: share of generation, linear between table years"
    extra = {
        "Nuclear": (f"; {NUCLEAR_BASIS}; author assumption", "; not above the capacity of Official plans and zero before 2035"),
        "Hydro": ("; K399-K406; author assumption", "; large and small together; not above the BTR1 projection with additional "
                  "measures, held after 2040"),
        "Hydrogen": ("; author assumption", "; zero through 2035, then linear to the source share of 2040"),
        "Coal": ("; author assumption", "; before 2035 plus the output that nuclear, hydro and hydrogen do not give"),
        "Natural gas": ("; author assumption", "; from 2035 plus the output that nuclear, hydro and hydrogen do not give"),
    }
    for name, series in shares.items():
        more_basis, more_note = extra.get(name, ("", ""))
        for year in range(BASE_YEAR + 1, LAST_YEAR + 1):
            add(scenario, "process_share", f"{E}\\{name}", year, series[year], SOURCE_BASIS[name] + more_basis, path + more_note)
    add_limits(scenario, {
        "nuclear_capacity_gw": ("Nuclear", {NUCLEAR_FIRST_YEAR - 1: 0.0, **MIX_RULES["nuclear_gw"]}, NUCLEAR_BASIS, "upper limit; " + NUCLEAR_NOTE),
        "hydro_limit_twh": ("Hydro", {y: v for y, v in MIX_RULES["hydro_twh"].items() if y > BASE_YEAR}, "K399-K406",
                            "upper limit; large and small hydropower; held after 2040 (author assumption)"),
    })
    for name, series in missing.items():
        for year in (2030, 2035, 2040, 2045, 2050):
            add(scenario, "missing_output_twh", f"{E}\\{name}", year, series[year], "derived",
                "for information, not read by the scenario model; output of the source path above the limit")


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
    coal_to_gas_buildings(label("Combined"))
    efficiency(label("Combined"))
    low_carbon_power(label("Combined"))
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
