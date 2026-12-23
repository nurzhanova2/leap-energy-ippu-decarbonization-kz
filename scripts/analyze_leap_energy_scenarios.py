"""Calculate energy-sector scenarios for 2024-2050 from the LEAP branch plan.

The script reproduces in Python the calculation that the LEAP model performs,
so that scenario results can be checked independently of the program:

    demand(subsector, fuel, t) = base use x activity index x intensity factor,
        then fuel shifts move part of one fuel's use to another fuel;
    supply(t) = (electricity or heat demand) / (1 - network losses);
    generation(t) = supply - net imports, split between processes by share;
    plant fuel(t) = thermal output / efficiency;
    emissions(t) = fuel use x emission factor of the branch;
    fugitive(t) = base emissions x production index x abatement factor;
    for coal mining the production index can be tied to coal use in the model:
    index = link x (coal use(t) / coal use(base)) + (1 - link) x fugitive_index.

Base-year values and emission factors come from the branch plan
(data/processed/leap_energy_branch_plan_2024_crt2026.csv). Scenario
assumptions come from data/metadata/leap_energy_scenario_parameters.csv,
one row per scenario, parameter, target and year; values between the given
years are interpolated linearly, as LEAP's Interp() does, and held constant
after the last given year. A parameter that is not given keeps its
base-year value.

Parameters (column "parameter"):
  activity_index     target = Demand subsector path, or "Demand" for all
  intensity_factor   target = subsector path, optionally with "\\<fuel>"
  fuel_shift         target = subsector path; from_fuel -> to_fuel; value is
                     the fraction of from_fuel use that is replaced;
                     substitution_ratio = units of to_fuel per unit replaced
  process_share      target = "<module>\\<process>", percent of module output;
                     processes without a row share the remainder in their
                     base-year proportions
  efficiency         target = module name, percent (thermal processes)
  losses             target = Electricity or Heat, percent of supply
  net_imports        target = Electricity, TJ
  fugitive_index     target = fugitive source, production index (base = 1)
  fugitive_factor    target = fugitive source, optionally with "\\<gas>"
  fugitive_coal_link target = fugitive source; share of base-year production
                     that follows domestic coal use (demand plus plants); the
                     rest (exports) follows fugitive_index

With no parameters at all the script returns the base year in every year;
this is the check scenario "Frozen 2024".
"""

import csv
from collections import defaultdict
from pathlib import Path


PLAN = Path("data/processed/leap_energy_branch_plan_2024_crt2026.csv")
PARAMETERS = Path("data/metadata/leap_energy_scenario_parameters.csv")
RESULTS = Path("data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv")
ENERGY = Path("data/processed/leap_energy_scenario_energy_2024_2050_crt2026.csv")
BASE_YEAR, LAST_YEAR = 2024, 2050
YEARS = range(BASE_YEAR, LAST_YEAR + 1)
GWP = {"co2": 1.0, "ch4": 28.0, "n2o": 265.0}
MODULES = {"Electricity generation": "Electricity", "Heat production": "Heat"}
GASES = {"Carbon Dioxide": "co2", "Methane": "ch4", "Nitrous Oxide": "n2o"}
CHECK_SCENARIO = "Frozen 2024"


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def factor(text):
    """Emission factor from the plan; biogenic CO2 and empty cells count as zero."""
    try:
        return float(text)
    except ValueError:
        return 0.0


# ---- base year from the branch plan -----------------------------------------
demand = {}            # (subsector path, fuel) -> TJ
demand_factors = {}    # (subsector path, fuel) -> (co2 t/TJ, ch4 kg/TJ, n2o kg/TJ)
category = {}          # subsector path -> CRT category
process_output = defaultdict(dict)   # module -> process -> TJ
process_factors = {}   # (module, process) -> factors
base_efficiency = {}   # (module, process) -> percent
base_losses, base_imports = {}, 0.0
fugitive = {}          # (source, gas) -> kt
fugitive_category = {}

for row in read(PLAN):
    parts = row["branch_path"].split("\\")
    if row["branch_type"] == "technology":
        path, fuel = "\\".join(parts[:-1]), parts[-1]
        demand[(path, fuel)] = float(row["value"])
        demand_factors[(path, fuel)] = tuple(factor(row[name]) for name in ("co2_t_per_tj", "ch4_kg_per_tj", "n2o_kg_per_tj"))
        category[path] = row["crt_category"]
    elif row["branch_type"] == "note":
        # own use that the balance does not assign to an inventory category
        path = "Demand\\Energy industries own use\\Not allocated"
        demand[(path, row["fuel"])] = float(row["value"])
        demand_factors[(path, row["fuel"])] = (0.0, 0.0, 0.0)
        category[path] = "not allocated"
    elif row["branch_type"] == "process" and parts[1] in MODULES:
        module, process = parts[1], parts[-1]
        if row["variable"] == "Historical Production":
            process_output[module][process] = float(row["value"])
            process_factors[(module, process)] = tuple(factor(row[name]) for name in ("co2_t_per_tj", "ch4_kg_per_tj", "n2o_kg_per_tj"))
        elif row["variable"] == "Efficiency":
            base_efficiency[(module, process)] = float(row["value"])
    elif row["variable"] == "Losses":
        base_losses[parts[-1]] = float(row["value"])
    elif row["variable"] == "Net imports":
        base_imports = float(row["value"])
    elif row["branch_type"] == "effect":
        source, gas = parts[2], GASES[parts[3]]
        scale = 1000.0 if gas == "co2" else 1_000_000.0
        fugitive[(source, gas)] = float(row["value"]) / scale
        fugitive_category[source] = row["crt_category"]

THERMAL = {key for key, value in base_efficiency.items() if value < 100}

# ---- scenario parameters ------------------------------------------------------
points = defaultdict(lambda: defaultdict(dict))   # scenario -> (parameter, target, from, to) -> year -> value
ratios = {}
scenarios = [CHECK_SCENARIO]
if PARAMETERS.exists():
    for row in read(PARAMETERS):
        if row["scenario"] not in scenarios:
            scenarios.append(row["scenario"])
        key = (row["parameter"], row["target"], row.get("from_fuel", ""), row.get("to_fuel", ""))
        points[row["scenario"]][key][int(row["year"])] = float(row["value"])
        if row.get("substitution_ratio"):
            ratios[(row["scenario"], key)] = float(row["substitution_ratio"])


def interpolate(series, year, default):
    """Value in a year: base-year default, linear between points, flat after the last."""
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


def calculate(scenario):
    given = points[scenario]

    def value(parameter, target, year, default, from_fuel="", to_fuel=""):
        return interpolate(given.get((parameter, target, from_fuel, to_fuel)), year, default)

    emission_rows, energy_rows = [], []
    coal_use = {}
    for year in YEARS:
        plant_fuel = []
        # demand
        use = {}
        for (path, fuel), base in demand.items():
            activity = value("activity_index", path, year, value("activity_index", "Demand", year, 1.0))
            intensity = value("intensity_factor", f"{path}\\{fuel}", year, value("intensity_factor", path, year, 1.0))
            use[(path, fuel)] = base * activity * intensity
        for (parameter, target, from_fuel, to_fuel), series in given.items():
            if parameter != "fuel_shift":
                continue
            fraction = interpolate(series, year, 0.0)
            moved = use.get((target, from_fuel), 0.0) * fraction
            ratio = ratios.get((scenario, (parameter, target, from_fuel, to_fuel)), 1.0)
            use[(target, from_fuel)] = use.get((target, from_fuel), 0.0) - moved
            use[(target, to_fuel)] = use.get((target, to_fuel), 0.0) + moved * ratio
        totals = defaultdict(lambda: defaultdict(float))
        for (path, fuel), tj in use.items():
            # a fuel that a shift introduces takes the factors of the same fuel elsewhere in the sector
            factors = demand_factors.get((path, fuel)) or next(
                (f for (p, name), f in demand_factors.items() if name == fuel and p.split("\\")[1] == path.split("\\")[1]),
                (0.0, 0.0, 0.0))
            group = totals[(category[path], path)]
            group["co2"] += tj * factors[0] / 1000
            group["ch4"] += tj * factors[1] / 1_000_000
            group["n2o"] += tj * factors[2] / 1_000_000
            energy_rows.append((scenario, year, "final energy use", path, fuel, tj))

        # transformation
        for module, carrier in MODULES.items():
            required = sum(tj for (path, fuel), tj in use.items() if fuel == carrier)
            losses = value("losses", carrier, year, base_losses[carrier]) / 100
            supply = required / (1 - losses)
            imports = value("net_imports", carrier, year, base_imports) if carrier == "Electricity" else 0.0
            output = supply - imports
            base_total = sum(process_output[module].values())
            base_share = {name: 100 * tj / base_total for name, tj in process_output[module].items()}
            fixed = {}
            for key, series in given.items():
                if key[0] == "process_share" and key[1].split("\\")[0] == module:
                    name = key[1].split("\\")[1]
                    fixed[name] = interpolate(series, year, base_share.get(name, 0.0))
            free = {name: tj for name, tj in process_output[module].items() if name not in fixed}
            remainder = max(0.0, 100.0 - sum(fixed.values()))
            shares = dict(fixed)
            for name, tj in free.items():
                shares[name] = remainder * tj / sum(free.values()) if free else 0.0
            energy_rows.append((scenario, year, "network losses", module, carrier, supply - required))
            if imports:
                energy_rows.append((scenario, year, "net imports", module, carrier, imports))
            for process, share in shares.items():
                produced = output * share / 100
                energy_rows.append((scenario, year, "output", module, process, produced))
                if (module, process) not in THERMAL:
                    continue
                efficiency = value("efficiency", module, year, base_efficiency[(module, process)]) / 100
                fuel_in = produced / efficiency
                factors = process_factors[(module, process)]
                group = totals[("1.A.1.a", f"Transformation\\{module}")]
                group["co2"] += fuel_in * factors[0] / 1000
                group["ch4"] += fuel_in * factors[1] / 1_000_000
                group["n2o"] += fuel_in * factors[2] / 1_000_000
                energy_rows.append((scenario, year, "plant fuel input", module, process, fuel_in))
                plant_fuel.append((process, fuel_in))

        # fugitive
        coal_use[year] = (sum(tj for (path, fuel), tj in use.items() if fuel == "Coal")
                          + sum(tj for (process, tj) in plant_fuel if process == "Coal"))
        for (source, gas), kt in fugitive.items():
            index = value("fugitive_index", source, year, 1.0)
            link = value("fugitive_coal_link", source, year, 0.0)
            index = link * coal_use[year] / coal_use[BASE_YEAR] + (1 - link) * index
            abatement = value("fugitive_factor", f"{source}\\{gas}", year, value("fugitive_factor", source, year, 1.0))
            totals[(fugitive_category[source], f"Non Energy\\Fugitive\\{source}")][gas] += kt * index * abatement

        for (code, branch), gases in sorted(totals.items()):
            emission_rows.append({
                "scenario": scenario, "year": year, "crt_category": code, "branch": branch,
                "co2_kt": round(gases["co2"], 4), "ch4_kt": round(gases["ch4"], 6), "n2o_kt": round(gases["n2o"], 6),
                "co2eq_kt_ar5": round(sum(gases[gas] * GWP[gas] for gas in GWP), 4),
            })
    return emission_rows, energy_rows


emissions, energy = [], []
for name in scenarios:
    emission_rows, energy_rows = calculate(name)
    emissions.extend(emission_rows)
    energy.extend(energy_rows)

with RESULTS.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=emissions[0].keys())
    writer.writeheader()
    writer.writerows(emissions)
with ENERGY.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["scenario", "year", "flow", "branch", "fuel_or_process", "value_tj"])
    writer.writerows((s, y, flow, branch, fuel, round(tj, 3)) for s, y, flow, branch, fuel, tj in energy)

print(f"Wrote {len(emissions)} records to {RESULTS} and {len(energy)} records to {ENERGY}")
for name in scenarios:
    line = [f"{name}:"]
    for year in (2024, 2030, 2040, 2050):
        total = sum(row["co2eq_kt_ar5"] for row in emissions if row["scenario"] == name and row["year"] == year)
        line.append(f"{year} {total:,.1f}")
    print("  " + "  ".join(line) + "  kt CO2eq")
