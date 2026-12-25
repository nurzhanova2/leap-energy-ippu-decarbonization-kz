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
2. Demand elasticity of 0.14 (history of 2010-2024) in both demand variants.
3. Heat given fuel at an efficiency of 75%: emissions of all scenarios by group.
4. Nuclear output in TWh and GW, and Combined and Low-carbon power with 2.4 GW only.
5. Coal against gas per unit of output under equal and unequal efficiency.
6. Electricity needed to make the hydrogen used by power plants.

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


def change_from_2008(name, use, gdp):
    """Percent change of the indicator from 2008."""
    values, kind = INDICATORS[name][0], KIND[name]
    index = use[kind] / base_use[kind]
    return 100 * (values[2024] * index / gdp / values[2008] - 1)


for scenario in ("Baseline", "Official plans", "Combined"):
    for variant in VARIANTS:
        for year in (2030, 2050):
            use = energy_use(scenario, variant, {}, year)
            for kind in ("primary", "final"):
                add("projection", scenario, variant, year, f"{kind} energy index (2024 = 1)", use[kind] / base_use[kind], "index")
            for name in INDICATORS:
                add("projection", scenario, variant, year, f"{name}: change from 2008",
                    change_from_2008(name, use, builder.gdp[year]), "%")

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
for first in (2010, 2015):
    add("historical elasticity", "", "", 2024, f"{first}-2024",
        log(primary_toe[2024] / primary_toe[first]) / log(prod(volume[y] for y in range(first + 1, 2025))), "elasticity",
        "BNS primary energy (toe) and BNS volume index of GDP")
base_total = summary.total("Baseline (low demand)", 2024) / 1000
add("historical elasticity", "", "", 2024, "Energy emissions", base_total, MT)
for variant in VARIANTS:
    changes = {"elasticity": 0.14 / sens.ELASTICITY[variant]}
    for scenario in sens.SCENARIOS:
        for year in (2030, 2050):
            add("elasticity 0.14", scenario, variant, year, "emissions", sens.total(scenario, variant, changes, year), MT)
    add("elasticity 0.14", "Combined", variant, 2050, "distance to the Strategy level of 2050",
        sens.total("Combined", variant, changes, 2050) - sens.LEVEL_2050, MT)
    groups = sens.run("Combined", variant, changes, (2050,))[2050]
    add("elasticity 0.14", "Combined", variant, 2050, "heat and electricity share of the remainder",
        100 * (groups["Heat production"] + groups["Electricity generation"]) / sum(groups.values()), "%")

# ---- fuel split: heat at 75% ------------------------------------------------------------------
E, H = "Electricity generation", "Heat production"
for label, changes in (("equal efficiency", {}), ("heat at 75%", {"heat_split": 75.0})):
    groups = dict.fromkeys(summary.GROUPS, 0.0)
    for row in flows("Baseline", "low demand", changes, 2024)[0]:
        groups[summary.group_of(row["branch"])] += row["co2eq_kt_ar5"] / 1000
    output = sum(model.process_output[E].values()) / 3600
    for group in (E, H):
        add(f"fuel split: {label}", "Baseline", "low demand", 2024, group, groups[group], MT)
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

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} records to {OUTPUT}")
