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
3. Other splits of plant fuel between heat and electricity: heat at an efficiency of 75%,
   and one efficiency for both; emissions of all scenarios by group.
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
12. Heat efficiency from the types of plants in the balance of 2024 (the split used in the
   scenarios), and the split of 2024 if the fuels of each type of plant are kept apart.
13. Nuclear output against the official capacity of 6.0 GW in 2040 and 8.4 GW in 2050;
   Official plans with other readings of the 50% of alternative sources.
14. Official plans with numerical targets that are not in the scenario: methane -42% by
   2035, energy use of buildings per person (from 2021) or floor area, energy intensity of industry, and exit from
   coal-fired generation or CCS on it. Upper bounds of the effect.
15. Hydro and hydrogen output of Low-carbon power and Combined in 2030-2050, and
   emissions if hydro stays at the output of 2024 and hydrogen is not used.
16. The same scenarios with the limits lifted one by one and with coal and gas exchanged
   as the cover of missing output.
17. National coal project as a lower limit of coal-fired output: 5.3 GW of new capacity, or
   7.8 GW with the modernised one, at capacity factors of 0.6 and 0.7. Rule: output below
   the limit is raised to it; gas gives way first, then wind and solar (second rule: wind
   and solar first, then gas); nuclear and hydro are not touched. Other coal plants are not
   counted, so the limit is a minimum. In 2030 not all units of the project will be running,
   so the row of 2030 is an upper bound of the limit.
18. Demand elasticity and nuclear output changed together, Official plans and Combined.
19. The demand rule applied to the past: from 2015 and 2017 to 2024 with the actual GDP.

Functions of scripts/analyze_energy_scenario_sensitivity.py are reused.
Output: data/processed/energy_supporting_checks_crt2026.csv
Run from the repository root (about 20 s; functions of the sensitivity script are imported):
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
            use["primary"] += tj / (sens.POWER_EFFICIENCY / 100)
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
if abs(PLANT_TYPES - sens.HEAT_EFFICIENCY) > 0.05:
    raise SystemExit(f"Heat efficiency of the branch plan {sens.HEAT_EFFICIENCY} differs from the balance {PLANT_TYPES}")

# ---- fuel split: heat at 75% ------------------------------------------------------------------
E, H = "Electricity generation", "Heat production"
for label, changes in (("equal efficiency", {"heat_split": sens.EQUAL_EFFICIENCY}), ("heat at 75%", {"heat_split": 75.0}), ("plant types", {})):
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
for label, coal, gas in (("equal efficiency", 0.41, 0.41), ("coal 40%, gas 55% (illustrative)", 0.40, 0.55)):
    add("coal and gas", "", "", 2024, f"emissions avoided per unit of output, {label}",
        100 * (1 - factor["Natural gas"] / gas / (factor["Coal"] / coal)), "%")

# ---- electricity for hydrogen ------------------------------------------------------------------------
ELECTROLYSIS = 0.70                          # Holtz et al. (2025, p. 37)
for variant in VARIANTS:
    output = plant_output("Combined", variant)
    need = output["Hydrogen"] / (sens.POWER_EFFICIENCY / 100) / ELECTROLYSIS
    add("hydrogen", "Combined", variant, 2050, "output of power plants on hydrogen", output["Hydrogen"], "TWh")
    add("hydrogen", "Combined", variant, 2050, "electricity to produce the hydrogen", need, "TWh",
        f"plant efficiency {sens.POWER_EFFICIENCY:.2f}%, electrolysis 70%, no transport or storage losses")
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
GDP = {}                                     # filled by changed_rows


def changed_rows(scenario, variant, year, *modify, changes=None):
    """Emission rows of one year after functions change the yearly series of a scenario in memory."""
    sens.cache.clear()
    series, ratios = sens.build(scenario, variant, changes or {})
    on_demand = [function for function in modify if function in ON_DEMAND]
    GDP.clear()                              # the limit of industry follows the GDP of the run
    GDP.update(sens.gdp_path({**sens.REFERENCE, **(changes or {})}))
    for function in on_demand:
        function(series, variant)
    if on_demand:                            # nuclear and hydro are limits in GW and TWh: find the shares again
        sens.set_power_mix(series, ratios, scenario, changes)
        if scenario == "Official plans":
            sens.official_changes(series, changes or {})
    for function in modify:
        if function not in on_demand:
            function(series, variant)
    model.points["sensitivity"] = series
    for old in [k for k in model.ratios if k[0] == "sensitivity"]:
        del model.ratios[old]
    model.ratios.update({("sensitivity", k): v for k, v in ratios.items()})
    model.YEARS = (sens.BASE,) if year == sens.BASE else (sens.BASE, year)
    return [r for r in model.calculate("sensitivity")[0] if r["year"] == year]


def changed(scenario, variant, year, *modify, changes=None):
    """Total emissions of the same run, Mt."""
    return sum(r["co2eq_kt_ar5"] for r in changed_rows(scenario, variant, year, *modify, changes=changes)) / 1000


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


def balance_of_buildings(year):
    """Final energy of housing and services, TJ. Only the sum is used: the border between the two moves from year to year."""
    names = ("Commercial and", "Housing sector")
    return sum(float(r["value"]) for r in table("bns_energy_balance_2021_2025.csv")
               if r["balance_year"] == str(year) and r["unit_basis"] == "TJ" and r["product"] == "Total"
               and r["section"] == "final_energy_other" and r["flow_label"].startswith(names))


def driver(indicator, year):
    return next(float(r["value"]) for r in table("energy_demand_drivers_kz.csv")
                if r["indicator"] == indicator and r["breakdown"] == "total" and r["year"] == str(year))


# The targets for buildings count from 2021; the model starts in 2024.
USE_CHANGE = balance_of_buildings(2024) / balance_of_buildings(2021)
PER_PERSON_2021 = driver("population_mid_year", 2024) / driver("population_mid_year", 2021) / USE_CHANGE         # level of 2021, 2024 = 1
PER_AREA_2021 = driver("housing_stock_floor_area", 2024) / driver("housing_stock_floor_area", 2021) / USE_CHANGE
AREA_2024 = driver("housing_floor_area_per_resident", 2024)
AREA_GROWTH = (AREA_2024 - driver("housing_floor_area_per_resident", 2012)) / 12 / AREA_2024                     # of the 2024 value, per year


def limit_buildings(series, variant, levers, level_2021, area_growth=0.0):
    """Energy use does not exceed people x (floor area per person) x target path from the level of 2021."""
    goal = {2024: 1.0, **{year: level_2021 * (1 - builder.K(lever) / 100) for year, lever in zip((2029, 2040, 2050), levers)}}
    people = sens.reference[f"Baseline ({variant})"][("activity_index", sens.RESIDENTIAL, "", "")]
    limit_use(series, sens.BUILDINGS, {y: people[y] * (1 + area_growth * (y - 2024)) * model.interpolate(goal, y, 1.0) for y in sens.ALL_YEARS})


def buildings(series, variant):
    """Energy use per person 5, 12 and 20% below 2021 in 2029, 2040 and 2050."""
    limit_buildings(series, variant, ("K377", "K378", "K379"), PER_PERSON_2021)


def buildings_from_2024(series, variant):
    """The same percentages counted from 2024."""
    limit_buildings(series, variant, ("K377", "K378", "K379"), 1.0)


def buildings_area(series, variant):
    """Energy use per floor area 10, 25 and 40% below 2021; floor area per person stays at the 2024 value."""
    limit_buildings(series, variant, ("K374", "K375", "K376"), PER_AREA_2021)


def buildings_area_trend(series, variant):
    """The same with floor area per person growing on the straight line of 2012-2024."""
    limit_buildings(series, variant, ("K374", "K375", "K376"), PER_AREA_2021, AREA_GROWTH)


def industry(series, variant):
    """Energy use per unit of GDP falls by 11, 25 and 40% from 2024; output of industry is assumed to follow GDP."""
    cut = path({2030: builder.K("K380"), 2040: builder.K("K381"), 2050: builder.K("K382")})
    limit_use(series, ("Demand\\Industry",), {y: GDP[y] * (1 - cut[y]) if y > 2024 else 1.0 for y in sens.ALL_YEARS})


OUTPUT_INDEX = {}                            # output of industry in the IPPU model, one index for all processes
for r in table("leap_ippu_common_growth_results_2024_2050_crt2026.csv"):
    if r["scenario"] == "Baseline":
        value = float(r["activity_index_vs_2024"])
        if abs(OUTPUT_INDEX.setdefault((r["demand_variant"], int(r["year"])), value) - value) > 1e-9:
            raise SystemExit("The IPPU model has more than one output index")


def industry_output_index(series, variant):
    """The same percentages per unit of output, with output growing as in the IPPU model instead of GDP."""
    cut = path({2030: builder.K("K380"), 2040: builder.K("K381"), 2050: builder.K("K382")})
    index = {y: OUTPUT_INDEX[variant, y] for y in sens.ALL_YEARS if (variant, y) in OUTPUT_INDEX}
    limit_use(series, ("Demand\\Industry",), {y: model.interpolate(index, y, 1.0) * (1 - cut[y]) if y > 2024 else 1.0 for y in sens.ALL_YEARS})


def shares_of(series):
    return {k[1].split("\\")[1]: v for k, v in series.items() if k[0] == "process_share" and k[1].startswith(E)}


def coal_takes_the_rest(series):
    """Oil products, biomass and biogas keep their output, so that later changes of the shares move coal only."""
    shares, output = shares_of(series), model.process_output[E]
    if "Coal" in shares:
        return shares
    free = {name: tj for name, tj in output.items() if name not in shares}
    rest = {y: 100 - sum(v[y] for v in shares.values()) for y in sens.ALL_YEARS}
    for name, tj in free.items():
        if name != "Coal":
            series[("process_share", f"{E}\\{name}", "", "")] = {y: rest[y] * tj / sum(free.values()) for y in sens.ALL_YEARS}
    return shares_of(series)


def coal_exit(series, variant):
    """50 and 80% of coal-fired output, and of nothing else, replaced by sources without emissions; capture would leave coal mining."""
    cut = path({2030: builder.K("K371"), 2040: builder.K("K372"), 2050: builder.K("K373")})
    shares = coal_takes_the_rest(series)
    for y in sens.ALL_YEARS:
        coal = 100 - sum(v[y] for v in shares.values()) if "Coal" not in shares else shares["Coal"][y]
        if "Coal" in shares:
            shares["Coal"][y] -= cut[y] * coal
        shares["Wind"][y] += cut[y] * coal


ON_DEMAND = (buildings, buildings_from_2024, buildings_area, buildings_area_trend, industry, industry_output_index)
CHECKS = {"methane": (methane,), "buildings": (buildings,), "buildings, counted from 2024": (buildings_from_2024,),
          "buildings per floor area, constant area per person": (buildings_area,),
          "buildings per floor area, area per person on its trend": (buildings_area_trend,), "industry": (industry,), "coal": (coal_exit,),
          "methane, buildings and industry": (methane, buildings, industry),
          "both targets for buildings, constant area per person": (buildings, buildings_area),
          "both targets for buildings, area per person on its trend": (buildings, buildings_area_trend),
          "industry, output as in the IPPU model": (industry_output_index,),
          "all four": (methane, buildings, industry, coal_exit)}
for name, value in (("energy use of housing and services in 2024 against 2021", USE_CHANGE), ("use per person in 2021 against 2024", PER_PERSON_2021),
                    ("use per floor area in 2021 against 2024", PER_AREA_2021), ("floor area per person in 2050 on the trend of 2012-2024", 1 + 26 * AREA_GROWTH)):
    add("targets for buildings, base year", "", "", 2021, name, value, "ratio", "BNS balance, mid-year population, housing stock")
for variant in VARIANTS:
    for year in (2030, 2040, 2050):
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

# ---- fuels of each type of plant kept apart -----------------------------------------------------------------------
by_type = {}
for r in table("leap_energy_base_year_2024.csv"):
    if r["leap_module"] == "Transformation" and r["flow"] == "input":
        group = r["branch_group"]
        kind = ("boiler" if group.startswith("Heating boiler houses") else "CHP" if group.startswith("Combined Heat and Power") else
                "TPP" if group.startswith("Electricity plants") else "")
        fuel = "Coal" if r["model_fuel"] in ("Energy coal", "Lignite") else r["model_fuel"]
        if kind and fuel in ("Coal", "Natural gas"):
            by_type[kind, fuel] = by_type.get((kind, fuel), 0.0) + float(r["value_tj"])
heat_part = heat["CHP output"] / (heat["CHP output"] + heat["CHP power"])
heat_fuel = {fuel: (by_type["boiler", fuel] + by_type["CHP", fuel] * heat_part)
             / sum(by_type.get((kind, fuel), 0.0) for kind in ("boiler", "CHP", "TPP")) for fuel in ("Coal", "Natural gas")}
emitted = dict.fromkeys((E, H), 0.0)
for flow, branch, fuel, tj in flows("Baseline", "low demand", {}, 2024)[1]:
    if flow == "plant fuel input":
        co2, ch4, n2o = model.process_factors[(branch, fuel)]
        value = tj * (co2 + (ch4 * model.GWP["ch4"] + n2o * model.GWP["n2o"]) / 1000) / 1e6
        if fuel in heat_fuel:
            emitted[H] += value * heat_fuel[fuel]
            emitted[E] += value * (1 - heat_fuel[fuel])
        else:
            emitted[branch] += value
for fuel, part in heat_fuel.items():
    add("plant types by fuel", "", "", 2024, f"part of plant {fuel.lower()} that goes to heat", 100 * part, "%", "BNS balance; CHP fuel divided in proportion to output")
for module, value in emitted.items():
    add("plant types by fuel", "Baseline", "low demand", 2024, module, value, MT, "each fuel of the inventory divided by its own part")

# ---- other readings of the alternative sources in Official plans ------------------------------------------------------
def earlier_wind_and_solar(series, variant):
    """Wind and solar as if only 2.4 GW of nuclear capacity were counted in the 50%; more nuclear output replaces coal."""
    shares, output = shares_of(series), sens.generation(series, sens.ratio_of[f"Official plans ({variant})"])
    rest = builder.MIX_RULES["official_alternative"] - builder.MIX_RULES["official_hydro"] - 100 * official_twh / output[2035]
    set_wind_and_solar(shares, lambda y: model.interpolate({2030: 15.0, 2050: rest}, y, 15.0))


def target_path(series, variant):
    """All alternative sources on a straight line 22% (2030) - 30% (2040) - 50% (2050); nuclear and hydro come first."""
    shares = shares_of(series)
    goal = {2030: 15.0 + shares["Hydro"][2030], 2040: builder.K("K369"), 2050: builder.K("K370")}
    set_wind_and_solar(shares, lambda y: max(0.0, model.interpolate(goal, y, 15.0) - shares["Hydro"][y] - shares["Nuclear"][y]))


def set_wind_and_solar(shares, value):
    for y in range(2031, 2051):
        both = shares["Wind"][y] + shares["Solar"][y]
        for process in ("Wind", "Solar"):
            shares[process][y] *= value(y) / both


for variant in VARIANTS:
    for year in (2035, 2040, 2050):
        output = plant_output("Official plans", variant, year)
        generation = sum(output.values())
        add("alternative sources", "Official plans", variant, year, "all alternative sources", 100 * sum(
            output[p] for p in ("Hydro", "Wind", "Solar", "Nuclear")) / generation, "% of generation")
        add("alternative sources", "Official plans", variant, year, "wind and solar", output["Wind"] + output["Solar"], "TWh")
        add("alternative sources", "Official plans", variant, year, "nuclear", output["Nuclear"], "TWh")
        if year > 2035:
            add("alternative sources", "Official plans", variant, year, "left for wind and solar inside the official share",
                {2040: 0.30, 2050: 0.50}[year] * generation - output["Hydro"] - output["Nuclear"], "TWh",
                "30% in 2040 and 50% in 2050 less hydro and official nuclear output")
        for name, function in (("additional nuclear output replaces coal, wind and solar as with 2.4 GW", earlier_wind_and_solar),
                               ("alternative sources exactly 30% in 2040 where nuclear and hydro allow", target_path)):
            add("alternative sources", "Official plans", variant, year, f"emissions: {name}", changed("Official plans", variant, year, function), MT)
        add("alternative sources", "Official plans", variant, year, "emissions in the scenario", changed("Official plans", variant, year), MT)

# ---- limits lifted, cover exchanged ------------------------------------------------------------------------------------
SWITCHES = {
    "in the scenario": {},
    "gas instead of coal before 2035": {"nuclear_cover": 1.0},
    "coal instead of gas from 2035": {"cover_after": 0.0},
    "both exchanged": {"nuclear_cover": 1.0, "cover_after": 0.0},
}
LIFTED = {"no limit of hydro output": {"hydro_twh": None}, "hydrogen on the source path from the start": {"hydrogen_full_from": None},
          "no limit of nuclear capacity": {"nuclear_gw": None}}
for scenario in ("Low-carbon power", "Combined"):
    for variant in VARIANTS:
        for year in (2030, 2040, 2050):
            for name, changes in SWITCHES.items():
                add("limits and cover", scenario, variant, year, f"emissions: {name}", sens.total(scenario, variant, changes, year), MT)
            for name, rules in LIFTED.items():
                def lifted(series, variant):
                    given = sens.generation(series, sens.ratio_of[f"{scenario} ({variant})"])
                    found = builder.mix.low_carbon_mix(given, builder.base_share, builder.SOURCE_SHARE, {**builder.MIX_RULES, **rules})[0]
                    for process, values in found.items():
                        series[("process_share", f"{E}\\{process}", "", "")] = values
                add("limits and cover", scenario, variant, year, f"emissions: {name}", changed(scenario, variant, year, lifted), MT)

# ---- coal project as a lower limit of coal-fired output ------------------------------------------------------------------
NEW_UNITS = 5.3
for scenario in ("Official plans", "Low-carbon power", "Combined"):
    for variant in VARIANTS:
        for year in (2030, 2040, 2050):
            output = plant_output(scenario, variant, year)
            coal = output["Coal"]
            unchanged = changed(scenario, variant, year)
            add("coal project limit", scenario, variant, year, "coal output in the scenario", coal, "TWh")
            add("coal project limit", scenario, variant, year, "emissions in the scenario", unchanged, MT)
            for capacity in (NEW_UNITS, 7.8):
                for load in (0.6, 0.7):
                    limit = capacity * 8.76 * load
                    label = f"{capacity} GW at {load}"
                    add("coal project limit", scenario, variant, year, f"{label}: output added", max(0.0, limit - coal), "TWh")
                    for rule, order in (("gas gives way first", ("Natural gas", "Wind", "Solar")), ("wind and solar give way first", ("Wind", "Solar", "Natural gas"))):
                        def raised(series, variant):
                            need = max(0.0, limit - coal)
                            now = dict(output)
                            now["Coal"] += need
                            if order[0] == "Wind":           # wind and solar in proportion to their output
                                both = output["Wind"] + output["Solar"]
                                taken = min(need, both)
                                for process in ("Wind", "Solar"):
                                    now[process] -= taken * output[process] / both
                                now["Natural gas"] -= need - taken
                            else:
                                for process in order:
                                    taken = min(need, now[process])
                                    now[process] -= taken
                                    need -= taken
                            generation = sens.generation(series, sens.ratio_of[f"{scenario} ({variant})"], (year,))[year]
                            if min(now.values()) < -1e-9:
                                raise SystemExit("The coal limit does not fit into the mix")
                            for process, twh in now.items():
                                series[("process_share", f"{E}\\{process}", "", "")] = {year: 100 * twh / generation}
                        result = changed(scenario, variant, year, raised)
                        add("coal project limit", scenario, variant, year, f"{label}, {rule}: emissions", result, MT)
                        if capacity == NEW_UNITS and rule.startswith("gas"):
                            co2, ch4, n2o = model.process_factors[(E, "Coal")]
                            per_tj = (co2 + (ch4 * model.GWP["ch4"] + n2o * model.GWP["n2o"]) / 1000) / 1e6
                            for unit in (42.0, 45.0):
                                saved = limit * 3600 * (100 / sens.POWER_EFFICIENCY - 100 / unit) * per_tj
                                add("coal project limit", scenario, variant, year, f"{label}, {rule}, new units at {unit:.0f}%: emissions", result - saved, MT,
                                    "42% and 45%: upper values for supercritical and ultra-supercritical units (N038, N040); stack emissions only")

# ---- demand elasticity and nuclear output together -------------------------------------------------------------------------
for scenario in ("Official plans", "Combined"):
    for value in (0.2, 0.4, sens.ELASTICITY["low demand"], sens.ELASTICITY["high demand"], 1.0, 1.2):
        variant = "low demand"
        changes = {"elasticity": value / sens.ELASTICITY[variant]}
        output = {r[2]: r[3] / 3600 for r in flows(scenario, variant, changes, 2050)[1] if r[0] == "output" and r[1] == E}
        for gw in (0.0, 2.4, 4.8, 6.0, 8.4):
            twh = gw * FACTOR * 8.76
            result = sens.total(scenario, variant, {**changes, "nuclear": twh / output["Nuclear"]}, 2050)
            add("elasticity and nuclear output", scenario, "low demand path", 2050, f"elasticity {value:.3f}, {gw} GW ({twh:.1f} TWh)", result, MT,
                "less nuclear output than in the scenario is covered by coal; more replaces coal, then gas")
        add("elasticity and nuclear output", scenario, "low demand path", 2050, f"elasticity {value:.3f}, as in the scenario ({output['Nuclear']:.1f} TWh)",
            sens.total(scenario, variant, changes, 2050), MT)

# ---- the demand rule applied to the past --------------------------------------------------------------------------------------
for first in (2015, 2017):
    growth = prod(volume[y] for y in range(first + 1, 2025))
    add("demand rule on the past", "", "", 2024, f"{first}-2024: GDP index", growth, "index", "BNS volume index")
    for name, values in (("primary energy", primary_toe), ("final energy", final)):
        actual = values[2024] / values[first]
        add("demand rule on the past", "", "", 2024, f"{first}-2024: {name}, actual index", actual, "index")
        for variant in VARIANTS:
            rule = growth ** sens.ELASTICITY[variant]
            add("demand rule on the past", "", variant, 2024, f"{first}-2024: {name}, index by the rule", rule, "index", "elasticity of the variant applied to all energy")
            add("demand rule on the past", "", variant, 2024, f"{first}-2024: {name}, rule against actual", 100 * (rule / actual - 1), "%")

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} records to {OUTPUT}")
