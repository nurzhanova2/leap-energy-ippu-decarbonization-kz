"""Supporting checks of the Energy conclusions. NOT scenarios: the seven Energy
scenarios and their results are not changed.

1. Official GDP energy intensity target (updated NDC 2023, PDF p. 5; registry K049):
   50% below 2008 by 2050. The NDC gives no definition of the indicator, so three
   series of the Bureau of National Statistics (BNS) are used:
     primary, 2015 USD   primary energy consumption / GDP in 2015 USD (the BNS headline indicator);
     primary, PPP        the same energy / GDP at PPP, 2021 prices;
     final, 2015 USD     final energy consumption / GDP in 2015 USD.
   Projection: level of 2024 x growth index of energy in the model / GDP index of
   the scenarios. The model covers fuel combustion, not the whole national balance;
   it gives 103% of the BNS primary energy and 99% of the final energy of 2024.
   Primary energy of the model = fuels burned + net electricity imports + hydro,
   wind and solar output + nuclear output / 0.33 (convention of IEA, 2023, Net Zero
   Roadmap, PDF p. 210) + hydrogen for power as fuel at the plant efficiency,
   without production losses.
   The published series falls by about a third in 2013-2015. A break in the series is
   likely but not proved, so the same change is also given with the fall of these two
   years removed; this is the upper bound of the correction.
2. Demand elasticities of 0.14 (history of 2010-2024) and 1.08 (2015-2024) in both
   demand variants; growth of energy and GDP in 2025, official and in the model.
3. Heat given fuel at an efficiency of 75%: emissions of all scenarios by group.
4. Nuclear output in TWh and GW, and Combined and Low-carbon power with 2.4 GW only.
5. Coal against gas per unit of output under equal and unequal efficiency.
6. Electricity needed to make the hydrogen used by power plants.
7. Natural gas use of all scenarios in billion m3, at the net calorific value of the
   2026 inventory, CRT Table1.A(b): 34.78 TJ per million m3.
8. Moderate IPPU scenario under growth shared with Energy: other uses of carbonates
   (2.A.4) left out, constant, or with the factors of the mineral group.
9. Efficiency of boiler houses in the fuel and energy balance of 2024.
10. Output of the national coal project at illustrative capacity factors: 5.3 GW of
   new and 2.5 GW of modernised capacity.
11. GDP energy intensity against 2021 (Green Economy Concept as amended in 2024:
   -15, -25 and -35% by 2030, 2040 and 2050), and the target from 2008 with other
   last years of the step in the statistics.
12. Heat efficiency from the types of plants in the balance of 2024: boiler houses as
   reported, fuel of CHP plants divided in proportion to output.
13. Nuclear output with the official capacity of 6.0 GW in 2040 and 8.4 GW in 2050.
14. Official plans with numerical targets that are not in the scenario: methane -42% by
   2035, energy use of buildings per person, energy intensity of industry, and exit from
   coal-fired generation or CCS on it. Upper bounds of the effect.
15. Hydro and hydrogen output of Low-carbon power and Combined in 2030-2050, and
   emissions if hydro stays at the output of 2024 and hydrogen is not used.

Functions of scripts/analyze_energy_scenario_sensitivity.py are reused.
Output: data/processed/energy_supporting_checks_crt2026.csv
Run from the repository root (about 40 s; the sensitivity script is imported):
    python scripts/analyze_energy_supporting_checks.py
"""

import contextlib
import csv
import io
from math import log, prod
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import load_workbook

BALANCE = Path("data/raw/bns/energy_balance")
OUTPUT = Path("data/processed/energy_supporting_checks_crt2026.csv")
NUCLEAR_EFFICIENCY = 0.33
MT = "Mt CO2eq (AR5)"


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


sens = without_writing("analyze_energy_scenario_sensitivity")
model, builder, summary = sens.model, sens.builder, sens.summary
VARIANTS = sens.VARIANTS
rows = []


def add(block, scenario, variant, year, item, value, unit, note=""):
    rows.append({"block": block, "scenario": scenario, "demand_variant": variant, "year": year, "item": item,
                 "value": f"{value:.4f}", "unit": unit, "note": note})


# ---- official series ---------------------------------------------------------------
def series(file, label, unit):
    """Yearly values of the row with this label and unit; years from the header row above it."""
    sheet = load_workbook(BALANCE / file, data_only=True)["Показатель"]
    years = None
    for row in sheet.iter_rows(values_only=True):
        found = {i: int(v) for i, v in enumerate(row) if str(v).strip()[:4].isdigit() and 1990 <= int(str(v).strip()[:4]) <= 2025
                 and len(str(v).strip()) <= 6}
        if len(found) > 20:
            years = found
        texts = [str(v) for v in row if isinstance(v, str)]
        if years and any(label in t for t in texts) and any(unit in t for t in texts):
            return {year: float(row[i]) for i, year in years.items() if row[i] is not None}
    raise SystemExit(f"No row {label} / {unit} in {file}")


intensity_file = "bns_energy_intensity_gdp_timeseries_ru.xlsx"
primary = series(intensity_file, "Общее первичное потребление энергии", "ТДж")
primary_toe = series(intensity_file, "Общее первичное потребление энергии", "1000 т")
gdp_usd = series(intensity_file, "ВВП в постоянных ценах 2015", "млн. долл")
gdp_ppp = series(intensity_file, "ВВП по ППС", "млн. долл")
final = series("bns_total_final_energy_consumption_timeseries_ru.xlsx", "Общее конечное потребление энергии", "1000 т")
INDICATORS = {
    "primary, 2015 USD": ({y: primary_toe[y] / gdp_usd[y] for y in gdp_usd}, "toe per thousand USD of 2015"),
    "primary, PPP": ({y: primary[y] / gdp_ppp[y] for y in gdp_ppp}, "MJ per USD of 2021, PPP"),
    "final, 2015 USD": ({y: final[y] / gdp_usd[y] for y in gdp_usd}, "toe per thousand USD of 2015"),
}
for name, (values, unit) in INDICATORS.items():
    for year in range(2008, 2026):
        add("official series", "", "", year, name, values[year], unit)
        add("official series", "", "", year, f"{name}: change from 2008", 100 * (values[year] / values[2008] - 1), "%")

# ---- model energy --------------------------------------------------------------------
RENEWABLE = ("Hydro", "Wind", "Solar")


def flows(scenario, variant, changes, year):
    """Emission and energy rows of one year, with the substitution ratios of the scenario."""
    sens.cache.clear()                       # the shared scenario name is overwritten below
    model.points["sensitivity"], ratios = sens.build(scenario, variant, changes)
    for old in [k for k in model.ratios if k[0] == "sensitivity"]:
        del model.ratios[old]
    model.ratios.update({("sensitivity", k): v for k, v in ratios.items()})
    model.YEARS = (sens.BASE,) if year == sens.BASE else (sens.BASE, year)
    emissions, energy = model.calculate("sensitivity")
    return [r for r in emissions if r["year"] == year], [r[2:] for r in energy if r[1] == year]


def energy_use(scenario, variant, changes, year):
    """Primary and final energy of the model, TJ."""
    use = {"primary": 0.0, "final": 0.0}
    for flow, branch, fuel, tj in flows(scenario, variant, changes, year)[1]:
        if flow == "final energy use":
            use["primary"] += tj if fuel not in ("Electricity", "Heat") else 0.0
            use["final"] += tj if not branch.startswith("Demand\\Energy industries own use") else 0.0
        elif flow in ("plant fuel input", "net imports"):
            use["primary"] += tj
        elif flow == "output" and fuel in RENEWABLE:
            use["primary"] += tj
        elif flow == "output" and fuel == "Nuclear":
            use["primary"] += tj / NUCLEAR_EFFICIENCY
        elif flow == "output" and fuel == "Hydrogen":
            use["primary"] += tj / (sens.REFERENCE["efficiency"] / 100)
    return use


def plant_output(scenario, variant, year=2050):
    """Electricity output by process, TWh."""
    return {fuel: tj / 3600 for flow, branch, fuel, tj in flows(scenario, variant, {}, year)[1]
            if flow == "output" and branch == "Electricity generation"}


base_use = energy_use("Baseline", "low demand", {}, 2024)
add("model coverage", "", "", 2024, "primary energy of the model", base_use["primary"], "TJ")
add("model coverage", "", "", 2024, "official primary energy consumption", primary[2024], "TJ")
coverage = {"primary": base_use["primary"] / primary[2024],
            "final": base_use["final"] / (final[2024] * 41.868)}
for kind, value in coverage.items():
    add("model coverage", "", "", 2024, f"{kind} energy of the model relative to the official series", 100 * value, "%")

KIND = {"primary, 2015 USD": "primary", "primary, PPP": "primary", "final, 2015 USD": "final"}
gdp_index = builder.gdp[2050]
add("projection", "", "", 2050, "GDP index of the scenarios (2024 = 1)", gdp_index, "index")


def without_step(name, change):
    """The same change from 2008 (%) if the fall between 2013 and 2015 is removed."""
    values = INDICATORS[name][0]
    return 100 * ((1 + change / 100) * values[2013] / values[2015] - 1)


for name, (values, unit) in INDICATORS.items():
    add("fall of 2013-2015", "", "", 2015, f"{name}: change of the indicator", 100 * (values[2015] / values[2013] - 1), "%")
    add("fall of 2013-2015", "", "", 2024, f"{name}: change from 2008 without the fall",
        without_step(name, 100 * (values[2024] / values[2008] - 1)), "%")
for name, values, unit in (("primary energy", primary_toe, "thousand toe"), ("final energy", final, "thousand toe"),
                           ("GDP", gdp_usd, "million USD of 2015")):
    for year in (2013, 2015):
        add("fall of 2013-2015", "", "", year, name, values[year], unit)
    add("fall of 2013-2015", "", "", 2015, f"{name}: change", 100 * (values[2015] / values[2013] - 1), "%")


def change_from_2008(name, use, gdp):
    """Percent change of the indicator from 2008."""
    values, kind = INDICATORS[name][0], KIND[name]
    index = use[kind] / base_use[kind]
    return 100 * (values[2024] * index / gdp / values[2008] - 1)


for scenario in ("Baseline", "Official plans", "Combined"):
    for variant in VARIANTS:
        for year in (2030, 2040, 2050):
            use = energy_use(scenario, variant, {}, year)
            for kind in ("primary", "final"):
                add("projection", scenario, variant, year, f"{kind} energy index (2024 = 1)", use[kind] / base_use[kind], "index")
            for name in INDICATORS:
                add("projection", scenario, variant, year, f"{name}: change from 2008",
                    change_from_2008(name, use, builder.gdp[year]), "%")
                add("projection", scenario, variant, year, f"{name}: change from 2008 without the fall of 2013-2015",
                    without_step(name, change_from_2008(name, use, builder.gdp[year])), "%")

            for name in INDICATORS:
                values = INDICATORS[name][0]
                add("target from 2021", scenario, variant, year, f"{name}: change from 2021",
                    100 * ((1 + change_from_2008(name, use, builder.gdp[year]) / 100) * values[2008] / values[2021] - 1), "%")
            if year == 2050:
                for last in (2014, 2015, 2016, 2017):
                    values = INDICATORS["primary, 2015 USD"][0]
                    now = change_from_2008("primary, 2015 USD", use, builder.gdp[year])
                    add("step end", scenario, variant, year, f"primary, 2015 USD: change from 2008 without the change of 2013-{last}",
                        100 * ((1 + now / 100) * values[2013] / values[last] - 1), "%")
for name, (values, unit) in INDICATORS.items():
    add("target from 2021", "", "", 2024, f"{name}: change from 2021", 100 * (values[2024] / values[2021] - 1), "%")

# ---- first year after the base ----------------------------------------------------------
for name, values in (("primary energy", primary_toe), ("final energy", final), ("GDP", gdp_usd)):
    add("growth in 2025", "official", "", 2025, name, 100 * (values[2025] / values[2024] - 1), "%")
add("growth in 2025", "model", "", 2025, "GDP", 100 * (builder.gdp[2025] - 1), "%")
for variant in VARIANTS:
    use = energy_use("Baseline", variant, {}, 2025)
    for kind in ("primary", "final"):
        add("growth in 2025", "Baseline", variant, 2025, f"{kind} energy", 100 * (use[kind] / base_use[kind] - 1), "%")

# ---- how much demand would the target still allow ----------------------------------------
# Largest multiple of the demand elasticity at which Official plans meet -50% in 2050, and its emissions.
for variant in VARIANTS:
    for name in INDICATORS:
        def value(multiple):
            return change_from_2008(name, energy_use("Official plans", variant, {"elasticity": multiple}, 2050), gdp_index)
        low, high = 0.0, 3.0
        if value(low) > -50:
            raise SystemExit(f"The target is not met even at constant demand: {variant} {name}")
        for _ in range(22):
            middle = (low + high) / 2
            low, high = (middle, high) if value(middle) <= -50 else (low, middle)
        add("largest demand that meets the target", "Official plans", variant, 2050, f"{name}: elasticity",
            low * sens.ELASTICITY[variant], "elasticity")
        add("largest demand that meets the target", "Official plans", variant, 2050, f"{name}: emissions",
            sens.total("Official plans", variant, {"elasticity": low}, 2050), MT)

# The same for the target of 35% below 2021 (primary energy, 2015 prices).
for variant in VARIANTS:
    values = INDICATORS["primary, 2015 USD"][0]

    def from_2021(multiple):
        use = energy_use("Official plans", variant, {"elasticity": multiple}, 2050)
        return 100 * ((1 + change_from_2008("primary, 2015 USD", use, gdp_index) / 100) * values[2008] / values[2021] - 1)
    low, high = 0.0, 3.0
    for _ in range(22):
        middle = (low + high) / 2
        low, high = (middle, high) if from_2021(middle) <= -35 else (low, middle)
    add("target from 2021", "Official plans", variant, 2050, "largest elasticity that meets the target", low * sens.ELASTICITY[variant], "elasticity")
    add("target from 2021", "Official plans", variant, 2050, "emissions at that elasticity", sens.total("Official plans", variant, {"elasticity": low}, 2050), MT)

# ---- lower GDP growth ----------------------------------------------------------------------
for scenario in ("Baseline", "Official plans"):
    for variant in VARIANTS:
        gdp = builder.gdp[2035] * 1.02 ** 15
        use = energy_use(scenario, variant, {"gdp_after_2035": 2.0}, 2050)
        for name in INDICATORS:
            add("GDP growth of 2% after 2035", scenario, variant, 2050, f"{name}: change from 2008",
                change_from_2008(name, use, gdp), "%")

# ---- historical elasticity --------------------------------------------------------------------
volume = {int(r["year"]): float(r["value"]) / 100
          for r in csv.DictReader(Path("data/processed/energy_demand_drivers_kz.csv").open(encoding="utf-8"))
          if r["indicator"] == "gdp_production_volume_index" and r["breakdown"] == "Gross domestic product"}
for first in range(2010, 2021):
    add("historical elasticity", "", "", 2024, f"{first}-2024",
        log(primary_toe[2024] / primary_toe[first]) / log(prod(volume[y] for y in range(first + 1, 2025))), "elasticity",
        "BNS primary energy (toe) and BNS volume index of GDP")
base_total = summary.total("Baseline (low demand)", 2024) / 1000
add("historical elasticity", "", "", 2024, "Energy emissions", base_total, MT)
for value, label in ((0.14, "elasticity 0.14"), (1.08, "elasticity 1.08")):
    for variant in VARIANTS:
        changes = {"elasticity": value / sens.ELASTICITY[variant]}
        for scenario in sens.SCENARIOS:
            for year in (2030, 2050):
                add(label, scenario, variant, year, "emissions", sens.total(scenario, variant, changes, year), MT)
        add(label, "Combined", variant, 2050, "distance to the Strategy level of 2050",
            sens.total("Combined", variant, changes, 2050) - sens.LEVEL_2050, MT)
        groups = sens.run("Combined", variant, changes, (2050,))[2050]
        add(label, "Combined", variant, 2050, "heat and electricity share of the remainder",
            100 * (groups["Heat production"] + groups["Electricity generation"]) / sum(groups.values()), "%")

# ---- boiler houses in the balance ------------------------------------------------------------------------
heat = {"boiler input": 0.0, "boiler output": 0.0, "CHP output": 0.0, "CHP power": 0.0, "CHP input": 0.0}
PROCESSED = Path("data/processed")


def table(name):
    return list(csv.DictReader((PROCESSED / name).open(encoding="utf-8")))


for r in table("bns_energy_balance_2021_2025.csv"):
    if r["balance_year"] == "2024" and r["unit_basis"] == "TJ" and r["row_level"] == "item":
        boiler = r["flow_label"].startswith("Heating boiler houses")
        if boiler and r["section"] == "transformation_input" and r["product"] == "Total":
            heat["boiler input"] += float(r["value"]) / 1000
        elif r["section"] == "transformation_output" and r["product"] == "Thermal energy":
            heat["boiler output" if boiler else "CHP output"] += float(r["value"]) / 1000
        if r["flow_label"].startswith("Combined Heat and Power"):
            if r["section"] == "transformation_input" and r["product"] == "Total":
                heat["CHP input"] += float(r["value"]) / 1000
            elif r["section"] == "transformation_output" and r["product"] == "Electricity":
                heat["CHP power"] += float(r["value"]) / 1000
add("boiler houses", "", "", 2024, "fuel input", heat["boiler input"], "PJ")
add("boiler houses", "", "", 2024, "heat output", heat["boiler output"], "PJ")
add("boiler houses", "", "", 2024, "efficiency", 100 * heat["boiler output"] / heat["boiler input"], "%")
add("boiler houses", "", "", 2024, "share of heat output", 100 * heat["boiler output"] / (heat["boiler output"] + heat["CHP output"]), "%")

chp = (heat["CHP output"] + heat["CHP power"]) / heat["CHP input"]
PLANT_TYPES = 100 * (heat["boiler output"] + heat["CHP output"]) / (heat["boiler input"] + heat["CHP output"] / chp)
add("plant types", "", "", 2024, "efficiency of CHP plants, electricity and heat together", 100 * chp, "%")
add("plant types", "", "", 2024, "efficiency of heat production", PLANT_TYPES, "%", "CHP fuel divided in proportion to output")

# ---- fuel split: heat at 75% ------------------------------------------------------------------
E, H = "Electricity generation", "Heat production"
for label, changes in (("equal efficiency", {}), ("heat at 75%", {"heat_split": 75.0}), ("plant types", {"heat_split": PLANT_TYPES})):
    groups = dict.fromkeys(summary.GROUPS, 0.0)
    for row in flows("Baseline", "low demand", changes, 2024)[0]:
        groups[summary.group_of(row["branch"])] += row["co2eq_kt_ar5"] / 1000
    output = sum(model.process_output[E].values()) / 3600
    for group in (E, H):
        add(f"fuel split: {label}", "Baseline", "low demand", 2024, group, groups[group], MT)
    if label == "plant types":
        fuel_heat, fuel_all = 0.0, 0.0
        for flow, branch, fuel, tj in flows("Baseline", "low demand", changes, 2024)[1]:
            if flow == "plant fuel input":
                fuel_all += tj
                fuel_heat += tj if branch == H else 0.0
        thermal = sum(tj for (process, tj) in model.process_output[E].items() if (E, process) in model.THERMAL)
        add("plant types", "", "", 2024, "efficiency of electricity generation from fuel", 100 * thermal / (fuel_all - fuel_heat), "%")
    add(f"fuel split: {label}", "", "", 2024, "emissions of electricity per kWh", 1000 * groups[E] / output, "g CO2eq per kWh")
    for scenario in sens.SCENARIOS:
        for variant in VARIANTS:
            groups = sens.run(scenario, variant, changes, (2050,))[2050]
            add(f"fuel split: {label}", scenario, variant, 2050, "total", sum(groups.values()), MT)
            for group in (E, H):
                add(f"fuel split: {label}", scenario, variant, 2050, group, groups[group], MT)
            add(f"fuel split: {label}", scenario, variant, 2050, "heat and electricity", groups[E] + groups[H], MT)

# ---- nuclear output ----------------------------------------------------------------------------
CAPACITY, FACTOR = 2.4, 0.9
official_twh = CAPACITY * FACTOR * 8.76
add("nuclear", "", "", 2035, "output of 2.4 GW at a capacity factor of 0.9", official_twh, "TWh")
for scenario in ("Official plans", "Low-carbon power", "Combined"):
    for variant in VARIANTS:
        twh = plant_output(scenario, variant)["Nuclear"]
        add("nuclear", scenario, variant, 2050, "output", twh, "TWh")
        add("nuclear", scenario, variant, 2050, "capacity at a factor of 0.9", twh / FACTOR / 8.76, "GW")
        if scenario != "Official plans":
            part = official_twh / twh
            add("nuclear", scenario, variant, 2050, "2.4 GW relative to the scenario", 100 * part, "%")
            for fuel, gas in (("coal", 0.0), ("gas", 1.0)):
                changes = {"nuclear": part, "nuclear_gas": gas}
                groups = sens.run(scenario, variant, changes, (2050,))[2050]
                add("nuclear", scenario, variant, 2050, f"emissions with 2.4 GW, {fuel} for the rest", sum(groups.values()), MT)

# ---- coal and gas per unit of output --------------------------------------------------------------
factor = {}
for process in ("Coal", "Natural gas"):
    co2, ch4, n2o = model.process_factors[(E, process)]
    factor[process] = co2 + (ch4 * model.GWP["ch4"] + n2o * model.GWP["n2o"]) / 1000      # t CO2eq per TJ of fuel
for label, coal, gas in (("equal efficiency", 0.447478, 0.447478), ("coal 40%, gas 55% (illustrative)", 0.40, 0.55)):
    add("coal and gas", "", "", 2024, f"emissions avoided per unit of output, {label}",
        100 * (1 - factor["Natural gas"] / gas / (factor["Coal"] / coal)), "%")

# ---- electricity for hydrogen ------------------------------------------------------------------------
ELECTROLYSIS = 0.70                          # Holtz et al. (2025, p. 37)
for variant in VARIANTS:
    output = plant_output("Combined", variant)
    need = output["Hydrogen"] / (sens.REFERENCE["efficiency"] / 100) / ELECTROLYSIS
    add("hydrogen", "Combined", variant, 2050, "output of power plants on hydrogen", output["Hydrogen"], "TWh")
    add("hydrogen", "Combined", variant, 2050, "electricity to produce the hydrogen", need, "TWh",
        "plant efficiency 44.75%, electrolysis 70%, no transport or storage losses")
    add("hydrogen", "Combined", variant, 2050, "relative to generation", 100 * need / sum(output.values()), "%")

# ---- natural gas ---------------------------------------------------------------------------------------
GAS_NCV = 34.78                              # TJ per million m3
gas = {}
for r in table("leap_energy_scenario_energy_2024_2050_crt2026.csv"):
    if r["fuel_or_process"] == "Natural gas" and r["flow"] in ("final energy use", "plant fuel input") and r["year"] in ("2024", "2050"):
        key = r["scenario"], r["year"]
        gas[key] = gas.get(key, 0.0) + float(r["value_tj"]) / GAS_NCV / 1000
add("natural gas", "", "", 2024, "use", gas["Baseline (low demand)", "2024"], "billion m3")
for scenario in sens.SCENARIOS:
    for variant in VARIANTS:
        add("natural gas", scenario, variant, 2050, "use", gas[f"{scenario} ({variant})", "2050"], "billion m3")

# ---- IPPU: other uses of carbonates --------------------------------------------------------------------
ippu = [r for r in table("leap_ippu_common_growth_results_2024_2050_crt2026.csv") if r["scenario"] == "Moderate mitigation"]
for variant in VARIANTS:
    use = {(r["process"], r["year"]): r for r in ippu if r["demand_variant"] == variant and r["year"] in ("2024", "2050")}
    kt = {k: float(r["emissions_kt_co2eq_ar5"]) for k, r in use.items()}
    rest = {y: sum(v for (p, year), v in kt.items() if year == y and p != "Other carbonate uses") for y in ("2024", "2050")}
    carbonates = {y: kt["Other carbonate uses", y] for y in ("2024", "2050")}
    mineral = float(use["Cement clinker", "2050"]["f"])
    for item, start, end in (
            ("as in the scenario", rest["2024"] + carbonates["2024"], rest["2050"] + carbonates["2050"]),
            ("2.A.4 left out", rest["2024"], rest["2050"]),
            ("2.A.4 constant", rest["2024"] + carbonates["2024"], rest["2050"] + carbonates["2024"]),
            ("2.A.4 with the factors of the mineral group", rest["2024"] + carbonates["2024"], rest["2050"] + mineral * carbonates["2050"])):
        add("Moderate and 2.A.4", "Moderate", variant, 2050, f"{item}: emissions", end, "kt CO2eq (AR5)")
        add("Moderate and 2.A.4", "Moderate", variant, 2050, f"{item}: change from 2024", 100 * (end / start - 1), "%")

# ---- coal project ---------------------------------------------------------------------------------------------
for load in (0.6, 0.7):
    for capacity, kind in ((5.3, "new"), (2.5, "modernised")):
        add("coal project", "", "", 2050, f"output of {capacity} GW of {kind} capacity at a capacity factor of {load}",
            capacity * 8.76 * load, "TWh", "arithmetic, not a scenario")
for year in (2040, 2050):
    for variant in VARIANTS:
        add("Official plans, coal output", "Official plans", variant, year, "coal", plant_output("Official plans", variant, year)["Coal"], "TWh")
        add("Official plans, coal output", "Official plans", variant, year, "generation", sum(plant_output("Official plans", variant, year).values()), "TWh")

# ---- official nuclear capacity of 2040 and 2050 -------------------------------------------------------------------
for year, capacity in ((2040, builder.K("K363") / 1000), (2050, builder.K("K364") / 1000)):
    target = capacity * FACTOR * 8.76
    add("official nuclear", "", "", year, "official capacity", capacity, "GW")
    add("official nuclear", "", "", year, "output at a capacity factor of 0.9", target, "TWh")
    for variant in VARIANTS:
        output = plant_output("Official plans", variant, year)
        generation = sum(output.values())
        add("official nuclear", "Official plans", variant, year, "alternative sources in the scenario", 100 * sum(
            output[p] for p in ("Hydro", "Wind", "Solar", "Nuclear")) / generation, "% of generation")
        add("official nuclear", "Official plans", variant, year, "alternative sources in the scenario, output", sum(
            output[p] for p in ("Hydro", "Wind", "Solar", "Nuclear")), "TWh")
        add("official nuclear", "Official plans", variant, year, "hydro and official nuclear output", output["Hydro"] + target, "TWh")
        add("official nuclear", "Official plans", variant, year, "nuclear capacity in the scenario", output["Nuclear"] / FACTOR / 8.76, "GW")
        for scenario in ("Low-carbon power", "Combined"):
            twh = plant_output(scenario, variant, year)["Nuclear"]
            add("official nuclear", scenario, variant, year, "nuclear capacity in the scenario", twh / FACTOR / 8.76, "GW")
            for fuel, share in (("coal", 0.0), ("gas", 1.0)):
                changes = {"nuclear": target / twh, "nuclear_gas": share}
                add("official nuclear", scenario, variant, year, f"emissions with official capacity, {fuel} for a shortfall",
                    sum(sens.run(scenario, variant, changes, (year,))[year].values()), MT, "a surplus replaces coal, then gas")
for variant in VARIANTS:
    part = official_twh / plant_output("Combined", variant)["Nuclear"]
    use = sum(tj for flow, branch, fuel, tj in flows("Combined", variant, {"nuclear": part, "nuclear_gas": 1.0}, 2050)[1]
              if fuel == "Natural gas" and flow in ("final energy use", "plant fuel input"))
    add("natural gas", "Combined", variant, 2050, "use with 2.4 GW, gas for the rest", use / GAS_NCV / 1000, "billion m3")


# ---- changed series of a scenario ------------------------------------------------------------------------------------
def changed(scenario, variant, year, *modify):
    """Total emissions, Mt, after functions change the yearly series of a scenario in memory."""
    sens.cache.clear()
    series, ratios = sens.build(scenario, variant, {})
    for function in modify:
        function(series, variant)
    model.points["sensitivity"] = series
    for old in [k for k in model.ratios if k[0] == "sensitivity"]:
        del model.ratios[old]
    model.ratios.update({("sensitivity", k): v for k, v in ratios.items()})
    model.YEARS = (sens.BASE, year)
    return sum(r["co2eq_kt_ar5"] for r in model.calculate("sensitivity")[0] if r["year"] == year) / 1000


def methane(series, variant):
    """The cut of 42% by 2035 of the scenario Methane, constant afterwards."""
    for key, values in sens.reference[f"Methane ({variant})"].items():
        if key[0] == "fugitive_factor":
            series[key] = {y: max(v, values[2035]) for y, v in values.items()}


def path(points):
    return {y: model.interpolate({2024: 0.0, **points}, y, 0.0) / 100 for y in sens.ALL_YEARS}


def limit_use(series, branches, limit):
    """Fuel, heat and electricity of the branches do not exceed the yearly index."""
    for key in [k for k in series if k[0] == "activity_index" and k[1].startswith(branches)]:
        electricity = ("intensity_factor", key[1] + "\\Electricity", "", "")
        power = {y: series[key][y] * (series[electricity][y] if electricity in series else 1.0) for y in sens.ALL_YEARS}
        series[key] = {y: min(series[key][y], limit[y]) for y in sens.ALL_YEARS}
        series[electricity] = {y: min(power[y], limit[y]) / series[key][y] for y in sens.ALL_YEARS}


def buildings(series, variant):
    """Energy use per person falls by 5, 12 and 20% from 2024 (the target counts from 2021)."""
    cut = path({2029: builder.K("K377"), 2040: builder.K("K378"), 2050: builder.K("K379")})
    people = sens.reference[f"Baseline ({variant})"][("activity_index", sens.RESIDENTIAL, "", "")]
    limit_use(series, sens.BUILDINGS, {y: people[y] * (1 - cut[y]) for y in sens.ALL_YEARS})


def industry(series, variant):
    """Energy use per unit of GDP falls by 11, 25 and 40% from 2024; output of industry is assumed to follow GDP."""
    cut = path({2030: builder.K("K380"), 2040: builder.K("K381"), 2050: builder.K("K382")})
    limit_use(series, ("Demand\\Industry",), {y: builder.gdp[y] * (1 - cut[y]) if y > 2024 else 1.0 for y in sens.ALL_YEARS})


def coal_exit(series, variant):
    """50 and 80% of coal-fired output replaced by sources without emissions; full capture would leave coal mining."""
    cut = path({2030: builder.K("K371"), 2040: builder.K("K372"), 2050: builder.K("K373")})
    shares = {k[1].split("\\")[1]: v for k, v in series.items() if k[0] == "process_share" and k[1].startswith(E)}
    for y in sens.ALL_YEARS:
        coal = 100 - sum(v[y] for v in shares.values()) if "Coal" not in shares else shares["Coal"][y]
        if "Coal" in shares:
            shares["Coal"][y] -= cut[y] * coal
        shares["Wind"][y] += cut[y] * coal


CHECKS = {"methane": (methane,), "buildings": (buildings,), "industry": (industry,), "coal": (coal_exit,),
          "methane, buildings and industry": (methane, buildings, industry),
          "all four": (methane, buildings, industry, coal_exit)}
for variant in VARIANTS:
    for year in (2040, 2050):
        reference = changed("Official plans", variant, year)
        if abs(reference - summary.total(f"Official plans ({variant})", year) / 1000) > 1e-3:
            raise SystemExit("Control of the changed series")
        for name, functions in CHECKS.items():
            add("targets outside the scenario", "Official plans", variant, year, name, changed("Official plans", variant, year, *functions), MT,
                "check, not a scenario")

# ---- hydro and hydrogen -----------------------------------------------------------------------------------------------
hydro_2024 = plant_output("Baseline", "low demand", 2024)["Hydro"]
add("hydro and hydrogen", "", "", 2024, "hydro output", hydro_2024, "TWh")
for scenario in ("Low-carbon power", "Combined"):
    for variant in VARIANTS:
        for year in (2030, 2040, 2050):
            output = plant_output(scenario, variant, year)
            generation = sum(output.values())
            for process in ("Hydro", "Hydrogen"):
                add("hydro and hydrogen", scenario, variant, year, f"{process} output", output[process], "TWh")
            add("hydro and hydrogen", scenario, variant, year, "emissions in the scenario", changed(scenario, variant, year), MT)
            for fuel in ("Coal", "Natural gas"):
                def replace(series, variant):
                    def share(process):
                        return series[("process_share", f"{E}\\{process}", "", "")]
                    missing = share("Hydro")[year] - 100 * hydro_2024 / generation + share("Hydrogen")[year]
                    share("Hydro")[year] = 100 * hydro_2024 / generation
                    share("Hydrogen")[year] = 0.0
                    share(fuel)[year] += missing
                add("hydro and hydrogen", scenario, variant, year, f"emissions with the hydro output of 2024 and no hydrogen, {fuel.lower()} instead",
                    changed(scenario, variant, year, replace), MT)

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} records to {OUTPUT}")
