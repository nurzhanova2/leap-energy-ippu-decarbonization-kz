"""Which emission sources have a dated numerical official target, and is it enough if all targets are met.

NOT scenarios: the seven Energy and three IPPU scenarios are not changed. The classes
are read from data/metadata/policy_target_coverage.csv (document, page, basis, and an
empty field for a second expert). They describe the documents read: "no target" means
that a target was not found in them, not that none exists.

Classes of a source (branch of the model and gas)
  A  numerical target for energy use, output or technology that reaches 2050;
  B  numerical target that ends before 2050;
  C  no target of its own, demand touched by targets of class A (heat production);
  D  no numerical target found (there may be an intention or a measure without a number);
  E  the source is not named separately in the documents.
A target need not be a target for emissions, and having one does not mean it will be met.
Targets for the whole economy (NDC, Strategy levels, energy intensity of GDP, quotas) do
not name a source and are left out of the classes. The same holds for CO2 capture at all
thermal plants by 2050 (Green Economy Concept): it has a date but no capture rate and is stated
subject to technical and economic possibility. Both are tested apart: "CO2 capture" (90% capture,
an assumption from the literature) and "emissions trading, upper bound" (own use of the energy
industries and CO2 of fugitive emissions counted as covered; the limit by industry was not found).

Three readings of heat production: counted as covered; covered only in the part that
buildings and industry use; not covered.

"All numerical targets" = scenario Official plans with methane -42% by 2035, energy use
of buildings per person (from 2021), energy intensity of industry, and exit from
coal-fired generation. Emissions of the targets that are met are an upper bound of the
effect (see scripts/analyze_energy_supporting_checks.py, check 14).

Targets of NDC 3.0 for 2035 (as described in BTR2/NC9, PDF p. 73): renewable sources at least
20% and low-carbon sources at least 35% of generation. They are not in Official plans, so
they are checked here. Renewable sources = wind and solar (small hydro is not a separate
process of the model, so the share is slightly understated). Rule: the wind and solar share
missing in 2035 is added in 2035; the addition starts from zero in 2030 and is back at zero
in 2050, on straight lines, and replaces coal. The targets of 2030 and 2050 are therefore
unchanged. Second reading: the share of 2035 does not fall afterwards.
Methane -42% is a conditional target (PDF p. 94); the exit from coal applies "where such
technologies are available". The sum of targets is also given without them.

Blocks of the output data/processed/policy_target_coverage_crt2026.csv:
  coverage by class, coverage by source, readings of heat, all targets met,
  remainder without targets, robustness, NDC 3.0 shares in 2035, NDC 3.0 targets met,
  CO2 capture, emissions trading (upper bound), nuclear capacity as in BTR2, mix and demand
  (why a target for demand can raise emissions of 2040), all targets with other assumptions.
data/processed/policy_document_compatibility_crt2026.csv: whether the official numbers
for nuclear power, alternative sources, gas, exit from coal and the national coal
project fit together, in TWh and in emissions.
Figures 17 and 18 are drawn from these files by scripts/plot_article_figures.py.

Run from the repository root (about 15 s):
    python scripts/analyze_policy_coverage.py
"""

import contextlib
import csv
import io
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt



def without_writing(name):
    """Import a script that writes its files on import, without writing them."""
    path_open, savefig = Path.open, plt.Figure.savefig

    def guarded(self, mode="r", *args, **kwargs):
        return io.StringIO() if "w" in mode else path_open(self, mode, *args, **kwargs)

    Path.open, plt.Figure.savefig = guarded, lambda *args, **kwargs: None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return __import__(name)
    finally:
        Path.open, plt.Figure.savefig = path_open, savefig
        plt.close("all")


checks = without_writing("analyze_energy_supporting_checks")
sens, model, builder = checks.sens, checks.model, checks.builder

CLASSES = Path("data/metadata/policy_target_coverage.csv")
COVERAGE = Path("data/processed/policy_target_coverage_crt2026.csv")
COMPATIBILITY = Path("data/processed/policy_document_compatibility_crt2026.csv")
IPPU = Path("data/processed/leap_ippu_common_growth_results_2024_2050_crt2026.csv")
VARIANTS = ("low demand", "high demand")
LEVEL = {2030: builder.K("K015"), 2040: builder.K("K016"), 2050: builder.K("K017")}      # all sectors without land use
ALL_TARGETS = (checks.methane, checks.buildings, checks.industry, checks.coal_exit)
MT = "Mt CO2eq (AR5)"
FULL_NAME = "Official plans and four further targets"
HEAT = "Transformation\\Heat production"
rows = []


def add(block, case, variant, year, item, value, unit, note=""):
    rows.append({"block": block, "case": case, "demand_variant": variant, "year": year, "item": item,
                 "value": f"{value:.4f}", "unit": unit, "note": note})


register = list(csv.DictReader(CLASSES.open(encoding="utf-8")))
ENERGY_CLASS = {(r["model_branch"], r["gas"]): r["class"] for r in register if r["sector"] == "Energy"}
IPPU_CLASS = {r["model_branch"]: r["class"] for r in register if r["sector"] == "IPPU"}


def class_of(branch, gas):
    """The longest branch of the register that contains the branch of the model."""
    found = [key for key in ENERGY_CLASS if key[1] == gas and (branch + "\\").startswith(key[0] + "\\")]
    if not found:
        raise SystemExit(f"No class for {branch}, {gas}")
    return ENERGY_CLASS[max(found, key=lambda key: len(key[0]))]


def by_source(emission_rows):
    """(branch, gas) -> Mt; methane and the other gases are separate for fugitive emissions."""
    out = defaultdict(float)
    for r in emission_rows:
        total, ch4 = r["co2eq_kt_ar5"] / 1000, r["ch4_kt"] * model.GWP["ch4"] / 1000
        if r["branch"].startswith("Non Energy"):
            out[r["branch"], "CH4"] += ch4
            out[r["branch"], "CO2"] += total - ch4
        else:
            out[r["branch"], "all"] += total
    return out


def by_class(sources):
    out = dict.fromkeys("ABCDE", 0.0)
    for (branch, gas), value in sources.items():
        out[class_of(branch, gas)] += value
    return out


def methane_without_coal(series, variant):
    """The methane target applied to oil and gas only."""
    checks.methane(series, variant)
    for key in [k for k in series if k[0] == "fugitive_factor" and k[1].startswith(("Coal mining", "Solid fuel"))]:
        del series[key]


# ---- IPPU: 15 branches with the growth of the same demand variant, no new measures ---------------------
ippu, ippu_by_class = defaultdict(float), defaultdict(float)
for r in csv.DictReader(IPPU.open(encoding="utf-8")):
    value, year = float(r["emissions_kt_co2eq_ar5"]) / 1000, int(r["year"])
    ippu[r["scenario"], r["demand_variant"], year] += value
    if r["scenario"] == "Baseline":
        ippu_by_class[r["demand_variant"], year, IPPU_CLASS[r["process"]]] += value

# ---- coverage and all targets met -----------------------------------------------------------------------
CASES = {"Baseline": ("Baseline", ()), "Official plans": ("Official plans", ()), FULL_NAME: ("Official plans", ALL_TARGETS)}
total, classes, source = {}, {}, {}
for case, (scenario, functions) in CASES.items():
    for variant in VARIANTS:
        for year in (2024, 2030, 2040, 2050):
            if year == 2024 and case != "Baseline":
                continue
            found = by_source(checks.changed_rows(scenario, variant, year, *functions))
            key = case, variant, year
            source[key], classes[key], total[key] = found, by_class(found), sum(found.values())
            for name, value in classes[key].items():
                add("coverage by class", case, variant, year, f"Energy, class {name}", value, MT)
                add("coverage by class", case, variant, year, f"Energy, class {name}, share", 100 * value / total[key], "% of Energy")
            add("coverage by class", case, variant, year, "Energy, total", total[key], MT)
            for (branch, gas), value in found.items():
                if abs(value) > 1e-9:
                    add("coverage by source", case, variant, year, f"{branch} ({gas}): class {class_of(branch, gas)}", value, MT)
stored = sens.summary.total
for variant in VARIANTS:
    for case in ("Baseline", "Official plans"):
        for year in (2030, 2040, 2050):
            if abs(total[case, variant, year] - stored(f"{case} ({variant})", year) / 1000) > 1e-3:
                raise SystemExit("Control: the run differs from the stored scenario")
for (variant, year, name), value in sorted(ippu_by_class.items()):
    if year in (2024, 2030, 2040, 2050):
        add("coverage by class", "Baseline", variant, year, f"IPPU (15 branches), class {name}", value, MT, "growth shared with Energy")
        both = total["Baseline", variant, year] + value
        add("coverage by class", "Baseline", variant, year, "Energy and IPPU, class A, share", 100 * classes["Baseline", variant, year]["A"] / both, "% of both sectors")

# heat used by buildings and industry
heat_use = defaultdict(float)
for (path, fuel), tj in model.demand.items():
    if fuel == "Heat":
        heat_use["touched" if path.startswith(sens.BUILDINGS + ("Demand\\Industry",)) else "other"] += tj
part_2024 = heat_use["touched"] / sum(heat_use.values())
add("readings of heat", "", "", 2024, "part of final heat used by buildings and industry", 100 * part_2024, "%")
for variant in VARIANTS:
    for year in (2024, 2050):
        c, whole = classes["Baseline", variant, year], total["Baseline", variant, year]
        used = {"touched": 0.0, "other": 0.0}
        for flow, path, fuel, tj in checks.flows("Baseline", variant, {}, year)[1]:
            if flow == "final energy use" and fuel == "Heat":
                used["touched" if path.startswith(sens.BUILDINGS + ("Demand\\Industry",)) else "other"] += tj
        part = used["touched"] / sum(used.values())
        for name, value in (("heat counted as covered", c["A"] + c["C"]), ("heat covered in the part used by buildings and industry", c["A"] + part * c["C"]),
                            ("heat not covered", c["A"])):
            add("readings of heat", "Baseline", variant, year, f"{name}: sources with a target to 2050", 100 * value / whole, "% of Energy")

# ---- sufficiency -------------------------------------------------------------------------------------------
for variant in VARIANTS:
    for year, level in LEVEL.items():
        process = ippu["Baseline", variant, year]
        full, base = classes[FULL_NAME, variant, year], classes["Baseline", variant, year]
        block = "all targets met"
        if variant == VARIANTS[0]:
            add(block, "Strategy level, all sectors without land use", "", year, "level", level, MT)
        for case in CASES:
            value = total[case, variant, year]
            add(block, case, variant, year, "Energy", value, MT)
            add(block, case, variant, year, "Energy above the level", value - level, MT)
            add(block, case, variant, year, "Energy and IPPU without new measures", value + process, MT)
            add(block, case, variant, year, "Energy and IPPU above the level", value + process - level, MT)
        add(block, FULL_NAME, variant, year, "Energy and IPPU in Ambitious", total[FULL_NAME, variant, year] + ippu["Ambitious mitigation", variant, year], MT,
            "Ambitious rests on the literature, not on official targets")
        for name, value in full.items():
            add(block, FULL_NAME, variant, year, f"left in class {name}", value, MT)
        for reading, functions in (("methane target without coal mines", (methane_without_coal, checks.buildings, checks.industry, checks.coal_exit)),
                                   ("buildings counted from 2024", (checks.methane, checks.buildings_from_2024, checks.industry, checks.coal_exit)),
                                   ("buildings per floor area, constant area per person", (checks.methane, checks.buildings_area, checks.industry, checks.coal_exit)),
                                   ("buildings per floor area, area per person on its trend", (checks.methane, checks.buildings_area_trend, checks.industry, checks.coal_exit)),
                                   ("both targets for buildings, constant area per person",
                                    (checks.methane, checks.buildings, checks.buildings_area, checks.industry, checks.coal_exit)),
                                   ("both targets for buildings, area per person on its trend",
                                    (checks.methane, checks.buildings, checks.buildings_area_trend, checks.industry, checks.coal_exit)),
                                   ("industry, output as in the IPPU model", (checks.methane, checks.buildings, checks.industry_output_index, checks.coal_exit)),
                                   ("both targets for buildings, constant area, and industry output as in the IPPU model",
                                    (checks.methane, checks.buildings, checks.buildings_area, checks.industry_output_index, checks.coal_exit)),
                                   ("without the exit from coal (conditional target)", (checks.methane, checks.buildings, checks.industry))):
            add(block, FULL_NAME, variant, year, f"Energy: {reading}", checks.changed("Official plans", variant, year, *functions), MT)
        # sources without a target alone, in the Baseline: does not depend on how strict the targets are
        block = "remainder without targets"
        for name, value in (("classes C, D and E", base["C"] + base["D"] + base["E"]), ("classes D and E (heat and methane counted as covered)", base["D"] + base["E"])):
            add(block, "Baseline", variant, year, f"Energy, {name}", value, MT, "all sources with a target set to zero")
            add(block, "Baseline", variant, year, f"Energy and IPPU, {name}", value + process, MT, "all sources with a target set to zero")

# ---- targets of NDC 3.0 for 2035 -------------------------------------------------------------------------
RES_2035, LOW_CARBON_2035 = builder.K("K429"), builder.K("K430")


def ndc_shares(series, variant, held=False):
    """Wind and solar raised to the shares of 2035; coal, which takes the rest, gives way."""
    shares = checks.coal_takes_the_rest(series)
    if "Coal" in shares:
        raise SystemExit("Coal is expected to take the rest of generation")
    variable = {y: shares["Wind"][y] + shares["Solar"][y] for y in sens.ALL_YEARS}
    low_carbon = variable[2035] + shares["Hydro"][2035] + shares["Nuclear"][2035]
    extra = max(0.0, RES_2035 - variable[2035], LOW_CARBON_2035 - low_carbon)
    for y in sens.ALL_YEARS:
        more = extra * model.interpolate({2024: 0.0, 2030: 0.0, 2035: 1.0, 2050: 0.0}, y, 0.0)
        if held and y >= 2035:
            more = max(0.0, variable[2035] + extra - variable[y])
        for name in ("Wind", "Solar"):
            shares[name][y] += more * shares[name][y] / variable[y] if variable[y] else 0.0


def ndc_shares_held(series, variant):
    ndc_shares(series, variant, held=True)


def mix_of(functions, variant, year):
    """Emissions, Mt, and output of the plants, TWh, in one run."""
    emissions = checks.changed("Official plans", variant, year, *functions)
    output = {fuel: tj / 3600 for r in model.calculate("sensitivity")[1] if r[1] == year
              for flow, branch, fuel, tj in (r[2:],) if flow == "output" and branch == "Electricity generation"}
    return emissions, output


SUMS = {"Official plans": (), FULL_NAME: ALL_TARGETS,
        "all targets without methane": (checks.buildings, checks.industry, checks.coal_exit),
        "all targets without methane and without the exit from coal": (checks.buildings, checks.industry)}
for case, functions in SUMS.items():
    for variant in VARIANTS:
        for year in (2030, 2035, 2040, 2050):
            before, output = mix_of(functions, variant, year)
            if not functions and abs(before - stored(f"Official plans ({variant})", year) / 1000) > 1e-3:
                raise SystemExit("Control: Official plans differ from the stored scenario")
            if year == 2035:
                whole, variable = sum(output.values()), output["Wind"] + output["Solar"]
                for name, value in (("wind and solar", variable), ("wind, solar and hydro", variable + output["Hydro"]),
                                    ("wind, solar, hydro and nuclear", variable + output["Hydro"] + output["Nuclear"])):
                    add("NDC 3.0 shares in 2035", case, variant, year, name, 100 * value / whole, "% of generation")
                add("NDC 3.0 shares in 2035", case, variant, year, "wind and solar missing to the renewable target",
                    max(0.0, RES_2035 / 100 * whole - variable), "TWh")
            add("NDC 3.0 targets met", case, variant, year, "Energy without them", before, MT)
            for label, function in (("Energy", ndc_shares), ("Energy, wind and solar share held after 2035", ndc_shares_held)):
                after, new = mix_of((*functions, function), variant, year)
                if abs(sum(new.values()) - sum(output.values())) > 1e-6 or new["Coal"] < 0:
                    raise SystemExit("Control: the added output has to replace coal only")
                if year in (2030, 2050) and function is ndc_shares and abs(after - before) > 1e-6:
                    raise SystemExit("Control: 2030 and 2050 have to stay as they are")
                add("NDC 3.0 targets met", case, variant, year, label, after, MT, "check, not a scenario")
                add("NDC 3.0 targets met", case, variant, year, f"{label}: change", after - before, MT)
                add("NDC 3.0 targets met", case, variant, year, f"{label}: wind and solar", new["Wind"] + new["Solar"], "TWh")
                add("NDC 3.0 targets met", case, variant, year, f"{label}: coal", new["Coal"], "TWh")

# ---- CO2 capture at thermal plants -----------------------------------------------------------------------------
# Green Economy Concept (Decree No. 568), section 3.4, measure 3: capture at all operating thermal plants by 2050 "taking into
# account the availability of the technology and the technical, technological and economic possibility". No capture rate is given.
# Rate 90%: World Bank (2022), PDF p. 31. Energy for capture: the efficiency of a power plant falls by 7-10 percentage points,
# IEA (2012), PDF p. 21; the same relative growth of fuel is assumed for CHP heat. Only CO2 is captured, and only from the fuel
# that is left after the other targets, so the exit from coal is not counted twice. Boiler houses are not power plants.
CAPTURE_RATE = 0.90
CHP_PART = {fuel: checks.by_type["CHP", fuel] * checks.heat_part / (checks.by_type["CHP", fuel] * checks.heat_part + checks.by_type["boiler", fuel])
            for fuel in ("Coal", "Natural gas")}
for fuel, part in CHP_PART.items():
    add("CO2 capture", "", "", 2024, f"part of the {fuel.lower()} for heat that CHP plants burn", 100 * part, "%", "BNS balance; CHP fuel divided in proportion to output")


def with_capture(functions, variant, chp_heat, penalty, changes=None):
    """Emissions of 2050, Mt, and captured CO2, Mt."""
    growth = sens.POWER_EFFICIENCY / (sens.POWER_EFFICIENCY - penalty)
    whole = sum(checks.by_type[k, f] for k in ("CHP", "boiler") for f in CHP_PART if k == "boiler") + sum(checks.by_type["CHP", f] * checks.heat_part for f in CHP_PART)
    chp_all = sum(checks.by_type["CHP", f] * checks.heat_part for f in CHP_PART) / whole

    def less_efficient(series, variant):
        for module, factor in ((sens.E, growth), (sens.H, 1 + chp_all * (growth - 1) if chp_heat else 1.0)):
            key = ("efficiency", module, "", "")
            start = model.base_efficiency[(module, "Coal")]
            now = series.get(key, dict.fromkeys(sens.ALL_YEARS, start))
            series[key] = {y: v / (factor if y == 2050 else 1.0) for y, v in now.items()}
    emissions = checks.changed("Official plans", variant, 2050, *functions, less_efficient, changes=changes)
    captured = 0.0
    for r in model.calculate("sensitivity")[1]:
        if r[1] == 2050 and r[2] == "plant fuel input" and r[4] != "Biomass":
            module, fuel, tj = r[3], r[4], r[5]
            if module == sens.E:
                part = 1.0
            else:
                part = CHP_PART.get(fuel, 0.0) if chp_heat else 0.0
                part = part * growth / (1 + part * (growth - 1))
            captured += CAPTURE_RATE * part * tj * model.process_factors[(module, fuel)][0] / 1e6
    return emissions - captured, captured


CAPTURE = {("electricity only", penalty): (False, penalty) for penalty in (0.0, 7.0, 10.0)}
CAPTURE.update({("electricity and heat of CHP plants", penalty): (True, penalty) for penalty in (0.0, 7.0, 10.0)})
for case, functions in ((FULL_NAME, ALL_TARGETS), ("Official plans", ())):
    for variant in VARIANTS:
        for (scope, penalty), (chp_heat, _) in CAPTURE.items():
            value, captured = with_capture(functions, variant, chp_heat, penalty)
            label = f"{scope}, " + ("energy for capture not counted" if not penalty else f"efficiency lower by {penalty:.0f} points")
            add("CO2 capture", case, variant, 2050, f"Energy: {label}", value, MT, "check, not a scenario; capture rate 90%")
            add("CO2 capture", case, variant, 2050, f"captured: {label}", captured, "Mt CO2")

# ---- emissions trading system -------------------------------------------------------------------------------------
# BTR2/NC9, PDF p. 71 and 77: limit of about 163.6 Mt CO2 in 2026, decreasing; installations above 20,000 t CO2 in power, oil and
# gas, mining, metallurgy, chemistry and building materials. The limits by year and sector were not found in the documents read,
# so only an upper bound of coverage is given: all energy industries' own use and all fugitive CO2 are counted as covered.
for variant in VARIANTS:
    for year in (2024, 2050):
        found_now, all_now = source["Baseline", variant, year], total["Baseline", variant, year]
        own = sum(v for (b, g), v in found_now.items() if class_of(b, g) == "D" and "own use" in b)
        fugitive_co2 = sum(v for (b, g), v in found_now.items() if class_of(b, g) == "D" and b.startswith("Non Energy"))
        d = classes["Baseline", variant, year]["D"]
        for name, value, unit in (("own use of energy industries", own, MT), ("CO2 of fugitive emissions and flares", fugitive_co2, MT),
                                  ("class D", d, MT), ("class D, share", 100 * d / all_now, "% of Energy"),
                                  ("class D without them, share", 100 * (d - own - fugitive_co2) / all_now, "% of Energy")):
            add("emissions trading, upper bound", "Baseline", variant, year, name, value, unit)

# ---- nuclear capacity as in the projections of BTR2/NC9 --------------------------------------------------------------
def nuclear_as_in_btr(second):
    """1.2 GW in 2035 (PDF p. 74, 107, 108); in 2040 a second unit of 1.2 GW (p. 74) or a second plant of 2.4 GW (p. 107, 108)."""
    def function(series, variant):
        output = sens.generation(series, sens.ratio_of[f"Official plans ({variant})"])
        gw = {2035: 1.2, 2040: 1.2 + second, 2050: builder.K("K364") / 1000}
        checks.shares_of(series)["Nuclear"].update({y: 100 * model.interpolate(gw, y, 0.0) * checks.FACTOR * 8.76 / output[y] if y >= 2035 else 0.0
                                                    for y in sens.ALL_YEARS})
    return function


for case, before_exit, after in (("Official plans", (), ()), (FULL_NAME, (checks.methane, checks.buildings, checks.industry), (checks.coal_exit,))):
    for variant in VARIANTS:
        for year in (2035, 2040, 2050):
            for label, middle in (("Strategy: 2.4 GW in 2035, 6.0 GW in 2040", ()), ("BTR2: 1.2 GW in 2035, 2.4 GW in 2040", (nuclear_as_in_btr(1.2),)),
                                  ("BTR2: 1.2 GW in 2035, 3.6 GW in 2040", (nuclear_as_in_btr(2.4),))):
                value, output = mix_of((*before_exit, *middle, *after), variant, year)
                whole = sum(output.values())
                add("nuclear capacity as in BTR2", case, variant, year, f"Energy: {label}", value, MT, "8.4 GW in 2050 in every row; coal covers the difference")
                add("nuclear capacity as in BTR2", case, variant, year, f"low-carbon share: {label}",
                    100 * sum(output[p] for p in ("Hydro", "Wind", "Solar", "Nuclear")) / whole, "% of generation")

# ---- why less demand can raise emissions --------------------------------------------------------------------------------
# Nuclear output is fixed in GW. With less generation it takes a larger part of the 50% of 2050, wind and solar are left with less, and
# their path from 15% in 2030 falls in every year between. Before 2050 coal takes the difference.
def shares_of_the_scenario(series, variant):
    """Wind and solar keep the shares of Official plans."""
    for process in ("Wind", "Solar"):
        series[("process_share", f"{sens.E}\\{process}", "", "")] = dict(sens.reference[f"Official plans ({variant})"][("process_share", f"{sens.E}\\{process}", "", "")])


for name, functions in (("Official plans", ()), ("industry", (checks.industry,)), ("buildings", (checks.buildings,)),
                        ("buildings and industry", (checks.buildings, checks.industry))):
    for variant in VARIANTS:
        for year in (2035, 2040, 2045):
            for label, last in (("mix found again", ()), ("wind and solar shares of the scenario", (shares_of_the_scenario,))):
                value, output = mix_of((*functions, *last), variant, year)
                add("mix and demand", name, variant, year, f"Energy: {label}", value, MT)
                add("mix and demand", name, variant, year, f"wind and solar: {label}", 100 * (output["Wind"] + output["Solar"]) / sum(output.values()), "% of generation")
                add("mix and demand", name, variant, year, f"generation: {label}", sum(output.values()), "TWh")

# ---- all targets under the assumptions of the sensitivity analysis -------------------------------------------------------
# Assumptions that do not change the targets themselves; the others (gas, wind and solar, alternative sources, nuclear) are targets.
FREE = ("elasticity", "gdp_2029", "gdp_after_2035", "residential", "own_use", "oil", "coal_link", "efficiency", "heat_split", "heat_losses", "power_losses")
DEMAND = ("elasticity", "gdp_2029", "gdp_after_2035", "residential", "own_use")
base_2024 = total["Baseline", VARIANTS[0], 2024]


def full_with(variant, changes):
    return checks.changed("Official plans", variant, 2050, *ALL_TARGETS, changes=changes)


for variant in VARIANTS:
    add("all targets, assumptions", "reference", variant, 2050, "Energy", full_with(variant, {}), MT)
    for key in FREE:
        label, unit, base, lower, upper, bounds, _ = sens.A[key]
        for side, value in (("lowers emissions", lower), ("raises emissions", upper)):
            if abs(value - base) > 1e-12:
                add("all targets, assumptions", label, variant, 2050, f"{side}: {value:.4g} {unit}", full_with(variant, {key: value}), MT)
        for name, level in (("the level of 2024", base_2024), ("twice the Strategy level", 2 * LEVEL[2050]), ("the Strategy level", LEVEL[2050])):
            for end in bounds:                # value of the assumption at which emissions cross the level
                if abs(end - base) > 1e-12 and full_with(variant, {key: end}) < level < full_with(variant, {}):
                    a, b = base, end
                    for _ in range(12):
                        middle = (a + b) / 2
                        a, b = (middle, b) if full_with(variant, {key: middle}) > level else (a, middle)
                    add("all targets, assumptions", label, variant, 2050, f"value at which emissions fall to {name}", b, unit, "reference " + f"{base:.4g}")
    for side, column in (("favourable", 3), ("unfavourable", 4)):
        together = {key: sens.A[key][column] for key in FREE}
        add("all targets, assumptions", "all of them together", variant, 2050, side, full_with(variant, together), MT, "extreme case, not a likely interval")
        add("all targets, assumptions", "all of them except demand growth", variant, 2050, side,
            full_with(variant, {k: v for k, v in together.items() if k not in DEMAND}), MT, "extreme case, not a likely interval")
        if side == "favourable":              # together with the furthest reading of CO2 capture
            add("all targets, assumptions", "all of them together and CO2 capture at power and CHP plants", variant, 2050, side,
                with_capture(ALL_TARGETS, variant, True, 0.0, together)[0], MT, "extreme case, energy for capture not counted")
    for label, changes in (("no nuclear output, coal and the exit from coal in its place", {"nuclear": 0.0}),):
        add("all targets, assumptions", label, variant, 2050, "Energy", full_with(variant, changes), MT, "the target for nuclear capacity is not met")

# ---- robustness ----------------------------------------------------------------------------------------------
TESTS = [("reference", v, {}) for v in VARIANTS]
TESTS += [("heat efficiency 75%", v, {"heat_split": 75.0}) for v in VARIANTS]
TESTS += [("one efficiency for heat and electricity", v, {"heat_split": sens.EQUAL_EFFICIENCY}) for v in VARIANTS]
TESTS += [(f"elasticity {e}", "low demand", {"elasticity": e / sens.ELASTICITY["low demand"]}) for e in (0.14, 1.08)]
for label, variant, changes in TESTS:
    base = {year: by_class(by_source(checks.changed_rows("Baseline", variant, year, changes=changes))) for year in (2024, 2050)}
    full = checks.changed("Official plans", variant, 2050, *ALL_TARGETS, changes=changes)
    end = base[2050]
    for item, value, unit in (
            ("class A in 2024, share", 100 * base[2024]["A"] / sum(base[2024].values()), "% of Energy"),
            ("class C (heat) in 2024, share", 100 * base[2024]["C"] / sum(base[2024].values()), "% of Energy"),
            ("class A in 2050, share", 100 * end["A"] / sum(end.values()), "% of Energy"),
            ("all targets met in 2050, Energy", full, MT), ("all targets met in 2050, Energy above the level", full - LEVEL[2050], MT),
            ("classes C, D and E in 2050", end["C"] + end["D"] + end["E"], MT), ("classes D and E in 2050", end["D"] + end["E"], MT)):
        add("robustness", label, variant if not label.startswith("elasticity") else "low demand path", 2050, item, value, unit)

with COVERAGE.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} records to {COVERAGE}")

# ---- do the documents fit together -------------------------------------------------------------------------------
found = []


def put(variant, year, item, value, unit, note=""):
    found.append({"demand_variant": variant, "year": year, "item": item, "value": f"{value:.4f}", "unit": unit, "note": note})


SHARE = {2040: builder.K("K369") / 100, 2050: builder.K("K370") / 100}
EXIT = {2040: builder.K("K372") / 100, 2050: builder.K("K373") / 100}
co2, ch4, n2o = model.process_factors[(sens.E, "Coal")]
COAL_FACTOR = (co2 + (ch4 * model.GWP["ch4"] + n2o * model.GWP["n2o"]) / 1000) / 1e6 * 3600 / (sens.POWER_EFFICIENCY / 100)      # Mt per TWh
for year in (2040, 2050):
    for variant in VARIANTS:
        output = checks.plant_output("Official plans", variant, year)
        generation, coal = sum(output.values()), output["Coal"]
        nuclear = builder.mix.nuclear_limit(year, builder.MIX_RULES)
        goal = SHARE[year] * generation
        put(variant, year, "generation in Official plans", generation, "TWh", "depends on demand; the documents state shares, capacity or output")
        put(variant, year, "alternative sources by the official share", goal, "TWh", "30% in 2040, 50% in 2050; read as wind, solar, hydro and nuclear (author reading)")
        put(variant, year, "nuclear by the official capacity", nuclear, "TWh", "6.0 and 8.4 GW at a capacity factor of 0.9")
        put(variant, year, "nuclear and hydro together", nuclear + output["Hydro"], "TWh")
        put(variant, year, "left for wind and solar inside the official share", goal - nuclear - output["Hydro"], "TWh", "negative: nuclear and hydro alone exceed the share")
        put(variant, year, "wind and solar in Official plans", output["Wind"] + output["Solar"], "TWh")
        put(variant, year, "all alternative sources in Official plans", sum(output[p] for p in ("Hydro", "Wind", "Solar", "Nuclear")) , "TWh")
        put(variant, year, "gas by the official share", output["Natural gas"], "TWh", "27%, target of 2029 held")
        put(variant, year, "coal left by the shares", coal, "TWh")
        put(variant, year, "coal without CCS after the exit from coal", (1 - EXIT[year]) * coal, "TWh", "50% in 2040 and 80% in 2050, applied to the output left by the shares (author reading)")
        put(variant, year, "capacity factor of 5.3 GW of new coal units at that output", 100 * (1 - EXIT[year]) * coal / (5.3 * 8.76), "%", "if no other coal plant runs")
        for capacity in (5.3, 7.8):
            for load in (0.6, 0.7):
                need = capacity * 8.76 * load
                put(variant, year, f"coal project, {capacity} GW at {load}: output", need, "TWh")
                put(variant, year, f"coal project, {capacity} GW at {load}: emissions at the plants", need * COAL_FACTOR, MT, "efficiency of the model, without coal mining")
                put(variant, year, f"coal project, {capacity} GW at {load}: output that needs CCS or early closure", max(0.0, need - (1 - EXIT[year]) * coal), "TWh")
        scenario = checks.changed("Official plans", variant, year)
        put(variant, year, "emissions of Official plans", scenario, MT)
        put(variant, year, "emissions if new nuclear output replaces coal and not wind and solar", checks.changed("Official plans", variant, year, checks.earlier_wind_and_solar), MT,
            "wind and solar as with 2.4 GW of nuclear capacity")
        put(variant, year, "emissions with the exit from coal", checks.changed("Official plans", variant, year, checks.coal_exit), MT, "sources without emissions in its place")
with COMPATIBILITY.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=found[0].keys())
    writer.writeheader()
    writer.writerows(found)
print(f"Wrote {len(found)} records to {COMPATIBILITY}")
