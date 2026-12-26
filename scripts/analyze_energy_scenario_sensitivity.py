"""How far the Energy results depend on the main author assumptions.

A sensitivity analysis, NOT new scenarios: the seven Energy scenarios, their
parameter file and their results are not changed. The scenarios are recalculated
in memory with the functions of scripts/analyze_leap_energy_scenarios.py while
one assumption (or a set of them) takes another value.

Blocks of the output (column "block"):
  one at a time        each assumption at its lower and upper value;
  uniform 20 percent   each assumption multiplied by 0.8 and 1.2 (kept inside its
                       bounds), so that the ranking does not depend on the ranges;
  conclusion           whether a conclusion of the article still holds at the
                       lower and upper value, and the nearest value at which it
                       stops holding, searched up to the bounds;
  extreme case         all assumptions at the values that lower (raise) emissions.
                       These are extreme cases, not a likely interval;
  no nuclear output    the same with coal or gas in its place;
  fuel split           heat and electricity of Combined under another split of plant fuel;
  nuclear start        later start of nuclear output, cumulative effect;
  substitution ratio   electricity per unit of energy replaced: road transport by
                       fuel, and the ratios of the back-calculation of Section 3.8.

No probability is attached to any value. The ranges are illustrative author
assumptions unless "range_basis" names a source. Nothing here was run in LEAP.

Output: data/processed/energy_scenario_sensitivity_2030_2050_crt2026.csv
        figures/figure_15_energy_scenario_sensitivity_2050_crt2026.png

Run from the repository root:
    python scripts/analyze_energy_scenario_sensitivity.py
"""

import contextlib
import csv
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def without_writing(names):
    """Import scripts that write their files on import, without writing them."""
    path_open, savefig = Path.open, plt.Figure.savefig

    def guarded(self, mode="r", *args, **kwargs):
        return io.StringIO() if "w" in mode else path_open(self, mode, *args, **kwargs)

    Path.open, plt.Figure.savefig = guarded, lambda *args, **kwargs: None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return [__import__(name) for name in names]
    finally:
        Path.open, plt.Figure.savefig = path_open, savefig
        plt.close("all")


builder, model, summary = without_writing(["build_leap_energy_scenario_parameters", "analyze_leap_energy_scenarios",
                                           "analyze_leap_energy_scenario_summary"])

OUTPUT = Path("data/processed/energy_scenario_sensitivity_2030_2050_crt2026.csv")
mix = builder.mix
FIGURE = Path("figures/figure_15_energy_scenario_sensitivity_2050_crt2026.png")
SCENARIOS, SHOWN = summary.SCENARIOS, ("Baseline", "Official plans", "Combined")
VARIANTS = ("low demand", "high demand")
BASE, LAST = 2024, 2050
ALL_YEARS = range(BASE, LAST + 1)
ELASTICITY = {"high demand": builder.high_elasticity, "low demand": builder.low_elasticity}
E, H = builder.E, builder.H
LEVEL_2050 = builder.K("K017")               # Strategy, all sectors without land use
RESIDENTIAL = "Demand\\Other sectors\\Residential"
BUILDINGS = (RESIDENTIAL, "Demand\\Other sectors\\Commercial and public services")
ROAD = "Demand\\Transport\\Road"
OWN = "Demand\\Energy industries own use\\"
CUT_2050 = builder.N("N300")                 # 22% over 2022-2060
OIL_INDEX = {year: model.interpolate(builder.oil, year, 1.0) for year in ALL_YEARS}
LOW_CARBON = ("Low-carbon power", "Combined")

# fuel of the plants in 2024 (TJ of output / percent) and the efficiency that heat and electricity would share
THERMAL_OUTPUT = {module: sum(tj for process, tj in model.process_output[module].items() if (module, process) in model.THERMAL) for module in (E, H)}
POWER_EFFICIENCY, HEAT_EFFICIENCY = model.base_efficiency[(E, "Coal")], model.base_efficiency[(H, "Coal")]
PLANT_FUEL = THERMAL_OUTPUT[E] / POWER_EFFICIENCY + THERMAL_OUTPUT[H] / HEAT_EFFICIENCY
EQUAL_EFFICIENCY = sum(THERMAL_OUTPUT.values()) / PLANT_FUEL

# ---- assumptions ---------------------------------------------------------------------
# key: (label, unit, reference, lower, upper, bounds of the search, basis of the range)
ILL = "illustrative author assumption"
A = {
    "elasticity": ("Energy demand growth against GDP growth (elasticity, multiple of the variant's value)", "multiple", 1.0, 0.6, 1.4, (0.0, 2.0),
                   ILL + "; gives 0.32-1.14 over the two variants; the historical ratio was 0.14 (2010-2024) and 1.09 (2015-2024)"),
    "gdp_2029": ("GDP growth in 2025-2029 (-1 pessimistic, 0 baseline, 1 optimistic official forecast)", "position", 0.0, -1.0, 1.0, (-1.0, 1.0),
                 "MNE forecast 2025-2029, pessimistic and optimistic variants (K065-K069, K060-K064)"),
    "gdp_after_2035": ("GDP growth after 2035", "% per year", 3.0, 2.0, 4.0, (0.0, 6.0), ILL),
    "residential": ("Residential fuel and heat use per person", "% per year", 0.0, -0.5, 0.5, (-3.0, 3.0), ILL),
    "own_use": ("Own use of refining and other energy industries: share that follows GDP (rest follows oil output)", "share", 1.0, 0.0, 1.0, (0.0, 1.0),
                ILL + "; one-sided"),
    "oil": ("Oil production index in 2050 (2024 = 1)", "index", OIL_INDEX[LAST], 0.95, 1.45, (0.0, 3.0), ILL),
    "coal_link": ("Share of coal mining emissions that follows coal use in the model", "share", 0.7252, 0.5, 1.0, (0.0, 1.0), ILL),
    "efficiency": ("Efficiency of thermal plants in 2050 (multiple of the 2024 value, electricity and heat alike)", "multiple", 1.0, 1.12, 0.89, (0.67, 1.34), ILL),
    "heat_split": ("Efficiency given to heat when plant fuel of 2024 is split between heat and electricity", "%", HEAT_EFFICIENCY, 75.0, EQUAL_EFFICIENCY,
                   (36.0, 90.0), "75%: average boiler efficiency in the Electricity Concept 2023-2029, section 2.5 (K210); "
                   "other end: the same efficiency for heat and electricity"),
    "heat_losses": ("Heat network losses in 2050", "%", 7.9693, 5.0, 17.0, (0.0, 42.0),
                    "upper: official statistics as cited by IEA (2022), p. 81 (K284); lower: " + ILL),
    "power_losses": ("Electricity network losses in 2050", "%", 8.563, 5.0, 12.0, (0.0, 30.0), ILL),
    "official_gas": ("Official plans: gas share of generation in 2050 (coal takes the rest)", "%", 27.0, 38.0, builder.base_share["Natural gas"], (0.0, 50.0),
                     "38%: Energy Balance to 2035 as cited by IEA (2022), p. 74 (K295); other end: the 2024 share"),
    "official_res_2030": ("Official plans: wind and solar share in 2030", "%", 15.0, 20.0, 10.0, (0.0, 40.0), ILL),
    "official_alternative": ("Official plans: alternative sources in 2050", "%", 50.0, 65.0, 35.0, (20.0, 73.0), ILL),
    "official_heat": ("Official plans: gas share of heat in 2050 (no heat measure in the scenario)", "%", builder.heat_share["Natural gas"], 61.712473,
                      builder.heat_share["Natural gas"], (0.0, 96.55), "gas share of the scenario Coal to gas; one-sided"),
    "nuclear": ("Nuclear output (multiple of the scenario value)", "multiple", 1.0, 1.2, 0.0, (0.0, 1.5),
                ILL + "; 0 = no nuclear output, replaced mainly by coal; wind and solar keep the scenario share"),
    "nuclear_cover": ("Combined and Low-carbon power: share of gas in what covers missing nuclear, hydro and hydrogen output before 2035", "share",
                      0.0, 1.0, 0.0, (0.0, 1.0), ILL + "; coal covers the rest; one-sided"),
    "cover_after": ("Combined and Low-carbon power: share of gas in what covers missing nuclear, hydro and hydrogen output from 2035", "share",
                    1.0, 1.0, 0.0, (0.0, 1.0), ILL + "; coal covers the rest; one-sided"),
    "hydro_limit": ("Combined and Low-carbon power: limit of hydro output (multiple of the scenario value)", "multiple", 1.0, 1.2, 0.8, (0.0, 2.0), ILL),
    "renewables": ("Combined and Low-carbon power: wind and solar share in 2050", "%", 28.474441, 38.5, 18.5, (0.0, 60.0), ILL + " (10 percentage points)"),
    "coal_left": ("Combined and Low-carbon power: coal share in 2050 (gas takes the rest)", "%", 1.517572, 0.0, 15.0, (0.0, 34.0), ILL),
    "hydrogen": ("Combined and Low-carbon power: share of the hydrogen output that is realised", "share", 1.0, 1.0, 0.0, (0.0, 1.0),
                 ILL + "; gas replaces the rest; one-sided"),
    "heat_gas": ("Combined and Coal to gas: gas share of heat in 2050", "%", 61.712473, 78.7, 44.7, (27.7566, 96.55), ILL + " (half of the assumed growth more or less)"),
    "buildings_gas": ("Coal in buildings replaced by gas by 2040", "share", 1.0, 1.0, 0.5, (0.0, 1.0), ILL + "; one-sided"),
    "retrofit": ("Buildings retrofitted per year", "% of stock", 2.0, 3.0, 1.0, (0.0, 3.7), ILL),
    "industry": ("Efficiency gain of industry by 2060", "%", CUT_2050, 33.0, 11.0, (0.0, 60.0), ILL + " (half more or less)"),
    "ev_delay": ("Road electrification: delay behind the IEA NZE pathway", "years", 10.0, 5.0, 15.0, (0.0, 25.0), ILL),
    "ev_ratio": ("Electricity per unit of motor fuel replaced", "ratio", 0.33, 0.25, 0.50, (0.0, 2.0),
                 "electric vehicles two to four times as efficient: IEA (2023), PDF p. 117"),
    "methane": ("Depth of the methane cuts (multiple of the scenario value)", "multiple", 1.0, 1.2, 0.5, (0.0, 1.333), ILL),
}
# lower/upper above mean the value that lowers/raises emissions, whatever its sign.
# Row by row, "lowers emissions" describes Baseline, Official plans and Combined in 2050 as a rule; for the mining link and
# own use the sign can differ in one scenario or year, and the difference column shows it.
REFERENCE = {key: row[2] for key, row in A.items()}
REFERENCE["nuclear_gas"] = 0.0               # part of missing nuclear output covered by gas instead of coal; tested separately
UNIFORM_SKIP = ("gdp_2029", "residential", "nuclear_cover")          # the reference value is zero
if abs(REFERENCE["renewables"] - (13.099042 + 15.375399)) > 1e-9:
    raise SystemExit("Reference share of wind and solar")

# ---- reference series with a value in every year --------------------------------------
reference, ratio_of = {}, {}
for scenario in SCENARIOS:
    for variant in VARIANTS:
        name = f"{scenario} ({variant})"
        series = {}
        for key, points in model.points[name].items():
            default = {"fuel_shift": 0.0, "fugitive_coal_link": 0.0}.get(key[0], 1.0)
            if key[0] == "process_share":
                module, process = key[1].split("\\")
                default = {E: builder.base_share, H: builder.heat_share}[module].get(process, 0.0)
            series[key] = {year: model.interpolate(points, year, default) for year in ALL_YEARS}
        reference[name] = series
        ratio_of[name] = {key[1]: value for key, value in model.ratios.items() if key[0] == name}

official_gdp = {side: [builder.K(f"K{first + i:03d}") / 100 for i in range(5)] for side, first in ((-1, 65), (0, 55), (1, 60))}
nze = {year: builder.N(lever) / 100 for year, lever in ((2030, "N084"), (2035, "N085"), (2050, "N086"))}


def linear(start, end, year, first=BASE):
    """Straight line from the start value in the first year to the end value in 2050."""
    return start + (end - start) * max(0, year - first) / (LAST - first)


def road_fraction(delay):
    """Fraction of motor fuel replaced; the scenario rule with another delay behind IEA NZE."""
    def fraction(share):
        return share / (0.33 + share * (1 - 0.33))
    points = {year + delay: fraction(share) for year, share in nze.items() if year + delay <= LAST}
    if LAST not in points:
        source = LAST - delay
        years = sorted(nze)
        if source < years[0]:
            share = nze[2030] * max(0.0, source - BASE) / (2030 - BASE)
        else:
            earlier = max(y for y in years if y <= source)
            later = min(y for y in years if y > source)
            share = nze[earlier] + (nze[later] - nze[earlier]) * (source - earlier) / (later - earlier)
        points[LAST] = fraction(share)
    points[BASE] = 0.0
    known = sorted(points)

    def at(year):
        earlier = max(y for y in known if y <= year)
        later = min((y for y in known if y > year), default=None)
        if later is None:
            return points[earlier]
        return points[earlier] + (points[later] - points[earlier]) * (year - earlier) / (later - earlier)
    return at


def generation(out, ratios, years=ALL_YEARS):
    """Electricity output that the series of a scenario require, TWh."""
    return mix.generation_twh(out, ratios, builder.BASE_DEMAND, builder.LOSSES, builder.NET_IMPORTS, years)


def set_power_mix(out, ratios, scenario, v=None):
    """Find the shares again for the demand in the series: nuclear is set in GW and hydro in TWh, not in percent."""
    v = {**REFERENCE, **(v or {})}
    rules = {**builder.MIX_RULES, "official_res_2030": v["official_res_2030"], "official_alternative": v["official_alternative"],
             "gas_fill_before": v["nuclear_cover"], "gas_fill_after": v["cover_after"],
             "hydro_twh": {y: x * (v["hydro_limit"] if y > BASE else 1.0) for y, x in builder.MIX_RULES["hydro_twh"].items()}}
    if scenario == "Official plans":
        shares = mix.official_mix(generation(out, ratios), builder.base_share, rules)
    elif scenario in LOW_CARBON:
        shares = mix.low_carbon_mix(generation(out, ratios), builder.base_share, builder.SOURCE_SHARE, rules)[0]
    else:
        return
    for process, series in shares.items():
        out[("process_share", f"{E}\\{process}", "", "")] = series


def gdp_path(v):
    """GDP index (2024 = 1) with the growth assumptions of v."""
    gdp, position = {BASE: 1.0}, v["gdp_2029"]
    for year in range(BASE + 1, LAST + 1):
        growth = builder.gdp[year] / builder.gdp[year - 1]
        if year <= 2029:
            other = official_gdp[-1 if position < 0 else 1][year - 2025]
            growth += abs(position) * (other - official_gdp[0][year - 2025])
        elif year > 2035:
            growth += (v["gdp_after_2035"] - 3.0) / 100
        gdp[year] = gdp[year - 1] * growth
    return gdp


def official_changes(out, changes):
    """Changed gas share and nuclear output of Official plans; applied after set_power_mix, which would overwrite them."""
    def share(process):
        return out[("process_share", f"{E}\\{process}", "", "")]

    if "official_gas" in changes:
        for year in range(2030, LAST + 1):
            share("Natural gas")[year] = linear(27.0, changes["official_gas"], year, 2029)
    if "nuclear" in changes:
        for year in ALL_YEARS:
            share("Nuclear")[year] *= changes["nuclear"]
    if changes:                              # combined values can exceed 100%: gas then takes only what is left
        fixed = [series for key, series in out.items() if key[0] == "process_share" and key[1].startswith(E)]
        for year in ALL_YEARS:
            excess = sum(series[year] for series in fixed) - 100.0
            if excess > 0:
                share("Natural gas")[year] -= excess


def build(scenario, variant, changes):
    """Series of a scenario with the given assumption values; untouched ones keep the reference series."""
    name = f"{scenario} ({variant})"
    v = {**REFERENCE, **changes}
    out = {key: dict(series) for key, series in reference[name].items()}
    ratios = dict(ratio_of[name])

    # demand -------------------------------------------------------------------
    e = ELASTICITY[variant]
    if any(key in changes for key in ("elasticity", "gdp_2029", "gdp_after_2035", "residential", "own_use", "oil")):
        gdp = gdp_path(v)
        oil = {year: OIL_INDEX[year] if year <= 2029 else linear(OIL_INDEX[2029], v["oil"], year, 2029) for year in ALL_YEARS}
        for key in [key for key in out if key[0] == "activity_index"]:
            path = key[1]
            electricity = ("intensity_factor", path + "\\Electricity", "", "")
            for year in ALL_YEARS:
                before = out[key][year]
                power = before * out[electricity][year] if electricity in out else None
                shift = (gdp[year] / builder.gdp[year]) ** (e * v["elasticity"])
                if path == RESIDENTIAL:
                    after = before * (1 + v["residential"] / 100) ** (year - BASE)
                else:
                    after = before ** v["elasticity"] * shift
                if power is not None:
                    power = power ** v["elasticity"] * shift
                if path.startswith(OWN) and not path.endswith("Power and heat plants"):
                    after = v["own_use"] * after + (1 - v["own_use"]) * oil[year]
                    power = v["own_use"] * power + (1 - v["own_use"]) * oil[year]
                out[key][year] = after
                if power is not None:
                    out[electricity][year] = power / after
        for source in ("Oil", "Venting", "Flaring"):
            out[("fugitive_index", source, "", "")] = oil

    # fugitive emissions -------------------------------------------------------
    for key, series in out.items():
        if key[0] == "fugitive_coal_link" and "coal_link" in changes:
            out[key] = dict.fromkeys(ALL_YEARS, v["coal_link"])
        elif key[0] == "fugitive_factor" and "methane" in changes:
            out[key] = {year: 1 - (1 - value) * v["methane"] for year, value in series.items()}

    # plants and networks --------------------------------------------------------
    if "efficiency" in changes or "heat_split" in changes:
        # another split keeps the plant fuel and the emissions of 2024: electricity gets the fuel that heat does not
        base = {H: v["heat_split"], E: THERMAL_OUTPUT[E] / (PLANT_FUEL - THERMAL_OUTPUT[H] / v["heat_split"])}
        for module in (E, H):
            out[("efficiency", module, "", "")] = {
                y: base[module] * linear(1.0, v["efficiency"], y) for y in ALL_YEARS}
    for parameter, carrier in (("heat_losses", "Heat"), ("power_losses", "Electricity")):
        if parameter in changes:
            out[("losses", carrier, "", "")] = {y: linear(REFERENCE[parameter], v[parameter], y) for y in ALL_YEARS}

    # measures on use --------------------------------------------------------------
    for key, series in out.items():
        parameter, target, fuel, _ = key
        if parameter == "intensity_factor" and scenario in ("Efficiency", "Combined"):
            if "retrofit" in changes and target.startswith(BUILDINGS) and not target.endswith("\\Electricity"):
                out[key] = {year: 1 - (1 - value) * v["retrofit"] / 2.0 for year, value in series.items()}
            if "industry" in changes and not target.endswith("\\Electricity") and (
                    target.startswith("Demand\\Industry") or target.startswith(OWN)):
                end = (1 - v["industry"] / 100) ** ((LAST - BASE) / (2060 - 2022))
                out[key] = {year: linear(1.0, end, year) for year in ALL_YEARS}
        elif parameter == "fuel_shift" and target == ROAD:
            if "ev_delay" in changes:
                path = road_fraction(v["ev_delay"])
                out[key] = {year: path(year) for year in ALL_YEARS}
            if "ev_ratio" in changes:
                ratios[key] = v["ev_ratio"]
        elif parameter == "fuel_shift" and "buildings_gas" in changes:
            out[key] = {year: value * v["buildings_gas"] for year, value in series.items()}

    # heat mix (coal takes the rest) -------------------------------------------------
    def share(module, process):
        return out[("process_share", f"{module}\\{process}", "", "")]

    if "heat_gas" in changes and scenario in ("Coal to gas", "Combined"):
        for year in ALL_YEARS:
            share(H, "Natural gas")[year] = linear(builder.heat_share["Natural gas"], v["heat_gas"], year)
    if "official_heat" in changes and scenario == "Official plans":
        for process in builder.heat_share:
            if process != "Coal":
                end = v["official_heat"] if process == "Natural gas" else builder.heat_share[process]
                out[("process_share", f"{H}\\{process}", "", "")] = {
                    year: linear(builder.heat_share[process], end, year) for year in ALL_YEARS}

    # power mix ----------------------------------------------------------------------
    if changes:
        set_power_mix(out, ratios, scenario, v)
    if scenario == "Official plans":
        official_changes(out, changes)
    if scenario in LOW_CARBON:
        for year in ALL_YEARS:
            coal, gas = share(E, "Coal"), share(E, "Natural gas")

            def less_fossil(points):
                """Take points from coal, then from gas."""
                from_coal = min(points, coal[year])
                coal[year] -= from_coal
                gas[year] = max(0.0, gas[year] - (points - from_coal))

            if "coal_left" in changes:
                moved = max(-coal[year], linear(0.0, v["coal_left"] - REFERENCE["coal_left"], year))
                coal[year] += moved
                gas[year] -= moved
            if "hydrogen" in changes:
                lost = share(E, "Hydrogen")[year] * (1 - v["hydrogen"])
                share(E, "Hydrogen")[year] -= lost
                gas[year] += lost
            if "renewables" in changes:
                delta = linear(0.0, v["renewables"] - REFERENCE["renewables"], year)
                total = share(E, "Wind")[year] + share(E, "Solar")[year]
                delta = max(-total, min(delta, coal[year] + gas[year]))
                for process in ("Wind", "Solar"):
                    share(E, process)[year] *= (total + delta) / total
                if delta > 0:
                    less_fossil(delta)
                else:
                    gas[year] -= delta
            if "nuclear" in changes:
                delta = share(E, "Nuclear")[year] * (v["nuclear"] - 1)
                delta = min(delta, coal[year] + gas[year])
                share(E, "Nuclear")[year] += delta
                if delta > 0:
                    less_fossil(delta)
                else:
                    coal[year] -= delta * (1 - v["nuclear_gas"])
                    gas[year] -= delta * v["nuclear_gas"]
    if scenario in LOW_CARBON or scenario == "Official plans":
        shares = [series for key, series in out.items() if key[0] == "process_share" and key[1].startswith(E)]
        for year in ALL_YEARS:
            if sum(series[year] for series in shares) > 100.09 or min(series[year] for series in shares) < -1e-9:
                raise SystemExit(f"Impossible power mix in {name}, {year}: {changes}")   # 100.08: rounding in the source table
    return out, ratios


# which scenarios an assumption can change; the others are taken from the reference run
TOUCHES = {
    **dict.fromkeys(("official_gas", "official_res_2030", "official_alternative", "official_heat"), ("Official plans",)),
    **dict.fromkeys(("nuclear_cover", "cover_after", "hydro_limit", "renewables", "coal_left", "hydrogen"), LOW_CARBON),
    "nuclear": LOW_CARBON + ("Official plans",), "nuclear_gas": LOW_CARBON,
    "heat_gas": ("Coal to gas", "Combined"), "buildings_gas": ("Coal to gas", "Combined"),
    **dict.fromkeys(("retrofit", "industry", "ev_delay", "ev_ratio"), ("Efficiency", "Combined")),
    "methane": ("Methane", "Combined"),
}
cache = {}


def run(scenario, variant, changes, years):
    """Emissions by group, Mt, for each year."""
    changes = {key: value for key, value in changes.items() if scenario in TOUCHES.get(key, SCENARIOS)}
    key = (scenario, variant, tuple(sorted(changes.items())), tuple(years))
    if key not in cache:
        name = "sensitivity"
        model.points[name], ratios = build(scenario, variant, changes)
        for old in [k for k in model.ratios if k[0] == name]:
            del model.ratios[old]
        model.ratios.update({(name, k): value for k, value in ratios.items()})
        # the base year is always needed: coal mining follows coal use against 2024
        model.YEARS = (BASE, *years)
        result = {year: dict.fromkeys(summary.GROUPS, 0.0) for year in years}
        for row in model.calculate(name)[0]:
            if row["year"] in result:
                result[row["year"]][summary.group_of(row["branch"])] += row["co2eq_kt_ar5"] / 1000
        cache[key] = result
    return cache[key]


def total(scenario, variant, changes, year):
    return sum(run(scenario, variant, changes, (year,))[year].values())


# ---- control: reference values return the stored results ---------------------------------
stored = {}
for row in summary.by_sector:
    stored[(row["scenario"], row["demand_variant"], row["year"], row["sector_group"])] = row["co2eq_kt_ar5"] / 1000
worst = 0.0
for scenario in SCENARIOS:
    for variant in VARIANTS:
        # {} takes the stored series as they are; REFERENCE rebuilds every series from the assumption values
        for changes in ({}, REFERENCE):
            for year in (2030, 2035, 2040, 2045, 2050):
                for group, value in run(scenario, variant, changes, (year,))[year].items():
                    worst = max(worst, abs(value - stored[(scenario, variant, year, group)]))
if worst > 2e-4:
    raise SystemExit(f"Control run differs from the stored results by {worst} Mt")

def main():
    """All blocks of the output and the figure; other scripts import only the functions above."""
    rows = []


    def add(block, assumption, side, value, scenario, variant, year, result, unit, difference="", note=""):
        label, value_unit, base, *_, basis = A.get(assumption, (assumption, "", "", "", "", "", ""))
        rows.append({"block": block, "assumption": label, "assumption_unit": value_unit,
                     "reference_value": round(base, 4) if isinstance(base, float) else base, "side": side,
                     "tested_value": round(value, 4) if isinstance(value, float) else value,
                     "scenario": scenario, "demand_variant": variant, "year": year,
                     "result": round(result, 4) if isinstance(result, float) else result, "result_unit": unit,
                     "difference_from_reference": round(difference, 4) if isinstance(difference, float) else difference,
                     "range_basis": basis if block == "one at a time" else "", "note": note})


    def effects(block, key, side, changes, value):
        for scenario in SCENARIOS:
            if scenario not in SHOWN and block != "extreme case":
                continue
            for variant in VARIANTS:
                for year in (2030, 2050):
                    result = total(scenario, variant, changes, year)
                    add(block, key, side, value, scenario, variant, year, result, "Mt CO2eq", result - total(scenario, variant, {}, year))


    for key, (_, _, base, lower, upper, bounds, _) in A.items():
        for side, value in (("lowers emissions", lower), ("raises emissions", upper)):
            effects("one at a time", key, side, {key: value}, value)
        if key not in UNIFORM_SKIP:
            for side, factor in (("x 0.8", 0.8), ("x 1.2", 1.2)):
                value = min(max(base * factor, bounds[0]), bounds[1])
                effects("uniform 20 percent", key, side, {key: value}, value)

    FAVOURABLE = {key: row[3] for key, row in A.items()}
    UNFAVOURABLE = {key: row[4] for key, row in A.items()}
    # Combinations have to respect the 100% limit of the power mix; build() stops if they do not.
    for side, changes in (("favourable", FAVOURABLE), ("unfavourable", UNFAVOURABLE)):
        effects("extreme case", "all assumptions together", side, changes, "")
        without_demand = {k: x for k, x in changes.items() if k not in ("elasticity", "gdp_2029", "gdp_after_2035", "residential", "own_use")}
        effects("extreme case", "all assumptions except demand growth", side, without_demand, "")

    # ---- conclusions ---------------------------------------------------------------------------
    base_2024 = summary.total("Combined (low demand)", 2024) / 1000


    def ranking(variant, changes):
        values = {scenario: total(scenario, variant, changes, LAST) for scenario in SCENARIOS}
        return sorted(SCENARIOS, key=values.get)


    def heat_margin(variant, changes):
        groups = run("Combined", variant, changes, (LAST,))[LAST]
        return groups[H] - max(value for group, value in groups.items() if group != H)


    CONCLUSIONS = {
        "Full order of the seven scenarios in 2050 is unchanged": lambda d, c: ranking(d, c) == ranking(d, {}),
        "Combined is the lowest scenario in 2050": lambda d, c: ranking(d, c)[0] == "Combined",
        "Low-carbon power is the lowest single scenario in 2050": lambda d, c: next(s for s in ranking(d, c) if s != "Combined") == "Low-carbon power",
        "Official plans in 2050 is above 2024": lambda d, c: total("Official plans", d, c, LAST) > base_2024,
        "Combined in 2050 is above 135.8 Mt": lambda d, c: total("Combined", d, c, LAST) > LEVEL_2050,
        "Combined in 2050 is on the same side of 2024": lambda d, c: (total("Combined", d, c, LAST) > base_2024) == (total("Combined", d, {}, LAST) > base_2024),
        "Heat is the largest group of Combined in 2050": lambda d, c: heat_margin(d, c) > 0,
    }


    def first_failure(holds, base, end, steps=60):
        """Value nearest to the reference, on the way to the end, at which the conclusion stops holding."""
        if abs(end - base) < 1e-12:
            return None
        previous = base
        for i in range(1, steps + 1):
            value = base + (end - base) * i / steps
            if not holds(value):
                for _ in range(25):
                    middle = (previous + value) / 2
                    previous, value = (middle, value) if holds(middle) else (previous, middle)
                return value
            previous = value
        return None


    failures = {}
    for title, test in CONCLUSIONS.items():
        for variant in VARIANTS:
            for key, (_, _, base, lower, upper, bounds, _) in A.items():
                def holds(value, key=key):
                    return test(variant, {key: value})
                for side, tested, end in (("lowers emissions", lower, None), ("raises emissions", upper, None)):
                    if abs(tested - base) < 1e-12:
                        continue
                    add("conclusion", key, side, tested, title, variant, LAST, "holds" if holds(tested) else "does not hold", "")
                for end in bounds:
                    found = first_failure(holds, base, end)
                    inside = found is not None and min(lower, upper) - 1e-9 <= found <= max(lower, upper) + 1e-9
                    if found is not None:
                        failures[(title, variant, key, end)] = (found, inside)
                    add("conclusion", key, f"search towards {end:g}", "" if found is None else found, title, variant, LAST,
                        "holds up to the bound" if found is None else "stops holding", "",
                        note="" if found is None else ("inside the tested range" if inside else "outside the tested range"))
            for side, changes in (("favourable", FAVOURABLE), ("unfavourable", UNFAVOURABLE)):
                add("conclusion", "all assumptions together", side, "", title, variant, LAST, "holds" if test(variant, changes) else "does not hold", "")

    # ---- no nuclear output, gas instead of coal in its place ------------------------------------
    for variant in VARIANTS:
        for cover in (0.0, 1.0):
            changes = {"nuclear": 0.0, "nuclear_gas": cover}
            text = "no nuclear output, " + ("gas" if cover else "coal") + " in its place"
            result = total("Combined", variant, changes, LAST)
            add("no nuclear output", text, "", "", "Combined", variant, LAST, result, "Mt CO2eq", result - total("Combined", variant, {}, LAST),
                note=f"heat minus the next largest group: {heat_margin(variant, changes):.4f} Mt")

    # ---- heat and electricity of Combined under another split of plant fuel --------------------------
    for variant in VARIANTS:
        unchanged = run("Combined", variant, {}, (LAST,))[LAST]
        for value, changes in ((HEAT_EFFICIENCY, {}), (75.0, {"heat_split": 75.0}), (EQUAL_EFFICIENCY, {"heat_split": EQUAL_EFFICIENCY})):
            groups = run("Combined", variant, changes, (LAST,))[LAST]
            for name, members in (("heat", (H,)), ("electricity", (E,)), ("heat and electricity together", (H, E))):
                result = sum(groups[g] for g in members)
                add("fuel split", "heat_split", "", value, f"Combined, {name}", variant, LAST, result, "Mt CO2eq",
                    result - sum(unchanged[g] for g in members))

    # ---- later start of nuclear output ------------------------------------------------------------
    YEARS_AHEAD = tuple(range(BASE + 1, LAST + 1))
    for scenario in ("Official plans", "Combined"):
        for variant in VARIANTS:
            with_plant = run(scenario, variant, {}, YEARS_AHEAD)
            without = run(scenario, variant, {"nuclear": 0.0}, YEARS_AHEAD)
            for start in (2035, 2040, 2045):
                # until the start year the run without nuclear output applies, afterwards the scenario itself
                extra = sum(sum(without[y].values()) - sum(with_plant[y].values()) for y in range(2035, start))
                add("nuclear start", "first year of nuclear output (coal covers it before)", "", start, scenario, variant, "2025-2050",
                    float(extra), "Mt CO2eq, added to cumulative emissions")

    # ---- substitution ratios -------------------------------------------------------------------------
    # Road transport by fuel: cars about 70% less energy, heavy trucks 1.6 against 3.5 kWh per km (IEA 2026, PDF p. 106 and 276).
    BY_FUEL = {"Gasoline": 0.30, "LPG": 0.30, "Diesel": 1.6 / 3.5}
    road_use = {fuel: model.demand[(ROAD, fuel)] for fuel in BY_FUEL}
    mixed = sum(BY_FUEL[f] * tj for f, tj in road_use.items()) / sum(road_use.values())
    add("substitution ratio", "road transport, average weighted by the fuel use of 2024", "", "", "", "", 2024, mixed, "electricity per unit of fuel")
    for scenario, variant in ((s, d) for s in ("Efficiency", "Combined") for d in VARIANTS):
        result = total(scenario, variant, {"ev_ratio": mixed}, LAST)
        add("substitution ratio", "road transport, ratio by type of vehicle", "", mixed, scenario, variant, LAST, result, "Mt CO2eq",
            result - total(scenario, variant, {}, LAST))

    gap, = without_writing(["analyze_energy_gap_to_strategy"])
    RATIO_SETS = {
        "ratios of Section 3.8": dict(gap.RATIO),
        "lower ratios": {gap.HEAT: 0.20, gap.BUILDINGS: 0.20, gap.TRANSPORT: 0.25, gap.INDUSTRY: 0.8, gap.OWN: 0.8},
        "upper ratios": {gap.HEAT: 0.50, gap.BUILDINGS: 0.50, gap.TRANSPORT: 0.50, gap.INDUSTRY: 1.2, gap.OWN: 1.2},
        "resistance heating (heat and buildings 1.0)": {**gap.RATIO, gap.HEAT: 1.0, gap.BUILDINGS: 1.0},
    }
    for label, values in RATIO_SETS.items():
        gap.RATIO.clear()
        gap.RATIO.update(values)
        # the scenario already electrifies road transport, so its own ratio moves with the set
        for key in [key for key in model.ratios if key[0].startswith("Combined (") and key[1][1] == ROAD]:
            model.ratios[key] = values[gap.TRANSPORT]
        for variant in VARIANTS:
            gap.base_runs[(variant, LAST)] = gap.with_cuts(variant, LAST, {}, "electrification")
        for variant in VARIANTS:
            def equal_cut(x):
                return gap.total(variant, LAST, dict.fromkeys(gap.GROUPS, x), "electrification")
            note = "; ".join(f"{group} {ratio}" for group, ratio in values.items())
            add("substitution ratio", label, "", "", "Combined, equal extra cut of all groups to 135.8 Mt", variant, LAST,
                100 * gap.bisect(equal_cut, LEVEL_2050, 0.0, 1.0), "% beyond Combined", note=note)
            base = sum(gap.base_runs[(variant, LAST)][0].values())
            for group in (gap.HEAT, gap.INDUSTRY):
                add("substitution ratio", label, "", "", f"Combined, {group} moved fully to electricity", variant, LAST,
                    gap.total(variant, LAST, {group: 1.0}, "electrification") - base, "Mt CO2eq, change", note=note)

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Control: largest difference from the stored results {worst:.6f} Mt")
    print(f"Wrote {len(rows)} records to {OUTPUT}")

    # ---- figure -----------------------------------------------------------------------------------------
    SHORT = {
        "elasticity": "Demand elasticity to GDP", "gdp_2029": "GDP growth, 2025–2029", "gdp_after_2035": "GDP growth after 2035",
        "residential": "Residential use per person", "own_use": "What own use follows", "oil": "Oil production, 2050",
        "coal_link": "Mining link to coal use", "efficiency": "Plant efficiency, 2050", "heat_split": "Heat efficiency in fuel split",
        "heat_losses": "Heat network losses, 2050",
        "power_losses": "Power network losses, 2050", "official_gas": "Gas share of power, 2050", "official_res_2030": "Wind and solar, 2030",
        "official_alternative": "Alternative sources, 2050", "official_heat": "Gas share of heat, 2050", "nuclear": "Nuclear output",
        "nuclear_cover": "Cover before 2035", "cover_after": "Cover from 2035", "hydro_limit": "Limit of hydro output", "renewables": "Wind and solar share, 2050", "coal_left": "Coal share of power, 2050",
        "hydrogen": "Hydrogen output", "heat_gas": "Gas share of heat, 2050", "buildings_gas": "Coal to gas in buildings",
        "retrofit": "Building retrofit rate", "industry": "Industry efficiency gain", "ev_delay": "Road electrification delay",
        "ev_ratio": "Electricity per motor fuel", "methane": "Depth of methane cuts",
    }


    PERCENT = ("heat_losses", "power_losses", "official_gas", "official_res_2030", "official_alternative", "official_heat",
               "renewables", "coal_left", "heat_gas", "industry", "retrofit", "gdp_after_2035", "residential")
    WORDS = {"gdp_2029": ("low", "base", "high forecast"), "own_use": ("oil output", "GDP"), "nuclear": ("×1.2", "×1", "none"),
             "official_heat": ("62%", "28%"), "heat_split": ("75%", "49%", "45%"), "cover_after": ("gas", "coal"), "nuclear_cover": ("gas", "coal"),
             "efficiency": ("×1.12", "×1", "×0.89")}


    def tag(key, values):
        """Tested values as printed under the name of an assumption."""
        if key in WORDS:
            return " / ".join(WORDS[key])
        texts = [f"{value:.1f}".removesuffix(".0").replace("-", "−") if key != "ev_ratio" else f"{value:.2f}" for value in values]
        return " / ".join(("×" + text) if key == "elasticity" else text + ("%" if key in PERCENT else "") for text in texts)


    COUNT = 9
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 5.4), sharex=True)
    fig.patch.set_facecolor(summary.SURFACE)
    for ax, scenario in zip(axes, ("Official plans", "Combined")):
        summary.style_axes(ax, "x")
        base = total(scenario, "high demand", {}, LAST)
        bars = []
        for key, (_, _, ref, lower, upper, _, _) in A.items():
            low, high = (total(scenario, "high demand", {key: value}, LAST) - base for value in (lower, upper))
            bars.append((abs(high - low), key, low, high, lower, upper))
        bars.sort(reverse=True)
        for i, (_, key, low, high, lower, upper) in enumerate(bars[:COUNT]):
            for change, value, color in ((low, lower, "#f47230"), (high, upper, "#257de0")):
                if abs(change) < 0.05:
                    continue
                ax.barh(i, change, height=0.62, color=color, zorder=3)
                ax.text(change + (3 if change > 0 else -3), i, f"{change:+.0f}".replace("-", "−"), va="center",
                        ha="left" if change > 0 else "right", fontsize=8, color=summary.INK, zorder=4)
        names = []
        for _, key, low, high, lower, upper in bars[:COUNT]:
            names.append(f"{SHORT[key]}\n{tag(key, (lower, A[key][2], upper))}")
        ax.set_yticks(range(COUNT), names, fontsize=7.3)
        ax.invert_yaxis()
        ax.axvline(0, color=summary.INK, linewidth=0.9, zorder=5)
        ax.set_title(f"{scenario}: {base:.1f} Mt", fontsize=9, color=summary.INK, loc="left")
        ax.set_xlabel("Change, Mt CO$_2$eq (AR5)", color=summary.INK2, fontsize=8.5)
        ax.set_xlim(-135, 175)
    handles = [plt.Rectangle((0, 0), 1, 1, color=color) for color in ("#f47230", "#257de0")]
    fig.legend(handles, ["Value that lowers emissions", "Value that raises emissions"], loc="upper left", ncol=2, fontsize=8,
               frameon=False, labelcolor=summary.INK2, bbox_to_anchor=(0.005, 0.965))
    fig.suptitle("Effect of one assumption at a time on Energy emissions in 2050, high demand", x=0.015, ha="left", fontsize=10, color=summary.INK)
    fig.text(0.015, 0.015, "Under each name: value that lowers emissions / reference / value that raises emissions (two values: one-sided test).\n"
                           "The nine largest effects are shown. Ranges are mostly illustrative author assumptions, not likelihoods.",
             fontsize=7.5, color=summary.INK2, ha="left", va="bottom", linespacing=1.4)
    fig.tight_layout(rect=(0, 0.085, 1, 0.945))
    fig.savefig(FIGURE, dpi=300, facecolor=summary.SURFACE)
    plt.close(fig)
    print(f"Wrote {FIGURE}")


if __name__ == "__main__":
    main()
