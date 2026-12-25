"""Cross-country comparison: Kazakhstan against six countries and the world.

Reads
  data/processed/country_comparison_indicators.csv   (OWID and Ember series)
  data/metadata/country_scenarios_comparison.csv     (official plans, rows C...)
  data/processed/leap_energy_scenario_energy_2024_2050_crt2026.csv (model scenarios)
and writes
  data/processed/country_comparison_summary.csv
      selected indicators in the first, middle and latest years;
  data/processed/country_coal_plans_index.csv
      coal in power in official plans and in the model scenarios for
      Kazakhstan, as printed and as an index (first year of each series = 100);
  figures/figure_10_country_coal_share_and_intensity_2000_2025.png
  figures/figure_11_country_coal_plans_index.png

The official plans use different metrics (generation or capacity), different
start years and different plant coverage; the index only shows the direction
and pace that each plan states. The Kazakhstan lines are results of the
exploratory model scenarios, not official plans.
"""

import csv
import re
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PROCESSED = Path("data/processed")
FIGURES = Path("figures")
INDICATORS = PROCESSED / "country_comparison_indicators.csv"
PLANS = Path("data/metadata/country_scenarios_comparison.csv")
MODEL = PROCESSED / "leap_energy_scenario_energy_2024_2050_crt2026.csv"
SUMMARY = PROCESSED / "country_comparison_summary.csv"
COAL_PLANS = PROCESSED / "country_coal_plans_index.csv"

COUNTRIES = ("Kazakhstan", "Poland", "South Africa", "Russia", "Azerbaijan", "Uzbekistan", "Kyrgyzstan", "World")
EMBER, OWID_ENERGY, OWID_CO2 = "Ember yearly electricity", "OWID Energy", "OWID CO2 and GHG"
SELECTED = (
    # indicator, dataset, label, years (None = latest available)
    ("share_of_generation_coal", EMBER, "Coal share of electricity generation", (2000, 2015, 2025)),
    ("electricity_generation_coal", EMBER, "Electricity generation from coal", (2000, 2015, 2025)),
    ("share_of_generation_wind_and_solar", EMBER, "Wind and solar share of electricity generation", (2015, 2025)),
    ("share_of_generation_clean", EMBER, "Clean share of electricity generation", (2000, 2015, 2025)),
    ("emissions_intensity_total_generation", EMBER, "Emissions intensity of electricity generation", (2000, 2015, 2025)),
    ("coal_share_energy", OWID_ENERGY, "Coal share of primary energy", (2000, 2024)),
    ("energy_per_gdp", OWID_ENERGY, "Primary energy per unit of GDP", (2000, 2022)),
    ("ghg_excluding_lucf_per_capita", OWID_CO2, "GHG per capita excluding land use", (2000, 2024)),
    ("co2_per_capita", OWID_CO2, "CO2 per capita", (2000, 2025)),
    ("methane_share_of_total_ghg", "OWID CO2 and GHG (derived)", "Methane share of total GHG", (2024,)),
)

SURFACE, INK, INK2, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"


def read(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(text):
    """Number as printed in a source: "108,8", "23 334", "165008,8", "39.6"."""
    match = re.search(r"-?\d[\d  ]*(?:[.,]\d+)?", text)
    return float(match.group(0).replace(" ", "").replace(" ", "").replace(",", "."))


series = defaultdict(dict)      # (country, indicator, dataset) -> year -> value
units = {}
for row in read(INDICATORS):
    key = (row["country"], row["indicator"], row["source_dataset"])
    series[key][int(row["year"])] = float(row["value"])
    units[(row["indicator"], row["source_dataset"])] = row["unit"]

# ---- summary table ----------------------------------------------------------------
summary = []
for indicator, dataset, label, years in SELECTED:
    for country in COUNTRIES:
        values = series.get((country, indicator, dataset), {})
        for year in years:
            summary.append({
                "country": country, "indicator": label, "unit": units[(indicator, dataset)], "year": year,
                "value": values.get(year, ""), "source_dataset": dataset, "source_indicator": indicator,
            })
# peak of coal generation
for country in COUNTRIES:
    values = series.get((country, "electricity_generation_coal", EMBER), {})
    if values and max(values.values()) > 0:
        peak = max(values, key=values.get)
        summary.append({"country": country, "indicator": "Electricity generation from coal, peak year of the series",
                        "unit": "TWh", "year": peak, "value": values[peak], "source_dataset": EMBER,
                        "source_indicator": "electricity_generation_coal"})
with SUMMARY.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=summary[0].keys())
    writer.writeheader()
    writer.writerows(summary)
print(f"Wrote {len(summary)} records to {SUMMARY}")

# ---- coal in power: plans ------------------------------------------------------------
plans = {row["row_id"]: row for row in read(PLANS)}


def plan_series(*groups):
    """Each group is a tuple of row ids whose values are added for one year."""
    points = {}
    for group in groups:
        rows = [plans[row_id] for row_id in group]
        points[int(rows[0]["year"])] = sum(number(row["value"]) for row in rows)
    return points


model = defaultdict(dict)       # scenario -> year -> coal generation, TWh
for row in read(MODEL):
    if row["flow"] == "output" and row["branch"] == "Electricity generation" and row["fuel_or_process"] == "Coal":
        model[row["scenario"]][int(row["year"])] = float(row["value_tj"]) / 3600

MODEL_YEARS = (2024, 2030, 2035, 2040, 2045, 2050)
COAL_SERIES = [
    # label, country, line style, metric, unit, points, source rows
    ("Poland, NECP 2026 with additional measures", "Poland", "-", "coal generation", "TWh",
     plan_series(("C072",), ("C073",), ("C074",), ("C075",)), "C072-C075"),
    ("Poland, NECP 2026 with existing measures", "Poland", "--", "coal generation", "TWh",
     plan_series(("C095", "C100"), ("C096", "C101"), ("C097", "C102"), ("C098", "C103")), "C095-C098, C100-C103"),
    ("South Africa, JET IP (capacity)", "South Africa", "-", "coal capacity in operation", "GW",
     plan_series(("C294",), ("C295",), ("C296",)), "C294-C296"),
    ("Russia, General Scheme to 2042", "Russia", "-", "coal generation", "TWh",
     {year: value / 1000 for year, value in plan_series(("C337",), ("C338",), ("C339",)).items()}, "C337-C339"),
    ("Kazakhstan, Official plans (model)", "Kazakhstan", "-", "coal generation", "TWh",
     {year: model["Official plans (high demand)"][year] for year in MODEL_YEARS}, "model scenario, high demand"),
    ("Kazakhstan, Official plans, low demand (model)", "Kazakhstan", "--", "coal generation", "TWh",
     {year: model["Official plans (low demand)"][year] for year in MODEL_YEARS}, "model scenario, low demand"),
    ("Kazakhstan, Low-carbon power (model)", "Kazakhstan", ":", "coal generation", "TWh",
     {year: model["Low-carbon power (high demand)"][year] for year in MODEL_YEARS}, "model scenario, high demand"),
]
coal_rows = []
for label, country, _, metric, unit, points, source in COAL_SERIES:
    first = points[min(points)]
    for year in sorted(points):
        coal_rows.append({"series": label, "country": country, "metric": metric, "unit": unit, "year": year,
                          "value": round(points[year], 3), "index_first_year_100": round(100 * points[year] / first, 1),
                          "source_rows": source})
with COAL_PLANS.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=coal_rows[0].keys())
    writer.writeheader()
    writer.writerows(coal_rows)
print(f"Wrote {len(coal_rows)} records to {COAL_PLANS}")


def style_axes(ax):
    ax.set_facecolor(SURFACE)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.grid(axis="x", visible=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=INK2, labelsize=8.5, length=0)
    ax.set_axisbelow(True)


# ---- figure 10: 2000 against 2025 ---------------------------------------------------------
EARLY, LATE = "#898781", "#257de0"
fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.8))
fig.patch.set_facecolor(SURFACE)
panels = (("share_of_generation_coal", "Coal share of generation, %", "{:.0f}", 112),
          ("emissions_intensity_total_generation", "Emissions per kWh, g CO$_2$eq", "{:.0f}", 1320))
HEIGHT = 0.36
for ax, (indicator, title, pattern, limit) in zip(axes, panels):
    style_axes(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    order = sorted(COUNTRIES, key=lambda country: -series[(country, indicator, EMBER)][2025])
    for position, country in enumerate(order):
        values = series[(country, indicator, EMBER)]
        for offset, year, color, ink in ((-HEIGHT / 2 - 0.02, 2000, EARLY, INK2), (HEIGHT / 2 + 0.02, 2025, LATE, INK)):
            ax.barh(position + offset, values[year], height=HEIGHT, color=color,
                    label=str(year) if position == 0 else None, zorder=3)
            ax.text(values[year] + limit * 0.012, position + offset, pattern.format(values[year]),
                    ha="left", va="center", fontsize=8, color=ink)
    ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.set_xlim(0, limit)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order, fontsize=8.5, color=INK)
    for tick in ax.get_yticklabels():
        if tick.get_text() == "Kazakhstan":
            tick.set_fontweight("bold")
    ax.invert_yaxis()
axes[1].legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=INK2)
fig.suptitle("Coal in electricity and emissions per kWh, 2000 and 2025",
             x=0.02, ha="left", fontsize=10, color=INK)
fig.text(0.02, 0.012, "Source: Ember yearly electricity data. Lifecycle emission factors; values differ from national inventories.",
         fontsize=7.5, color=INK2, ha="left")
fig.tight_layout(rect=(0, 0.035, 1, 0.98))
figure_10 = FIGURES / "figure_10_country_coal_share_and_intensity_2000_2025.png"
fig.savefig(figure_10, dpi=300, facecolor=SURFACE)
plt.close(fig)

# ---- figure 11: coal in power at the end of each plan ---------------------------------------
PLAN, MODEL_COLOR = "#898781", "#257de0"
bars = []
for label, country, _, metric, unit, points, _ in COAL_SERIES:
    years = sorted(points)
    bars.append((100 * points[years[-1]] / points[years[0]] - 100, f"{label}, {years[0]}–{years[-1]}", country))
bars.sort()
fig, ax = plt.subplots(figsize=(7.2, 4.1))
fig.patch.set_facecolor(SURFACE)
style_axes(ax)
ax.grid(axis="y", visible=False)
ax.grid(axis="x", color=GRID, linewidth=0.6)
for position, (change, label, country) in enumerate(bars):
    ax.barh(position, change, height=0.58, color=MODEL_COLOR if country == "Kazakhstan" else PLAN)
    text = "0%" if round(change) == 0 else f"{change:+.0f}%".replace("-", "−")
    ax.text(change - 1.5, position, text, ha="right", va="center", fontsize=8.5, color=INK)
ax.set_yticks(range(len(bars)))
names = [label.replace(", NECP 2026 with", ", with").replace("Official plans (model)", "Official plans, high demand (model)")
         .replace("Low-carbon power (model)", "Low-carbon power, high demand (model)").replace(" (model),", ",").replace(", 20", "\n20")
         for _, label, _ in bars]
ax.set_yticklabels(names, fontsize=8, color=INK)
ax.invert_yaxis()
ax.axvline(0, color=AXIS, linewidth=0.8)
ax.set_xlim(-118, 4)
ax.set_xlabel("Change between the first and the last year of the series, %", color=INK2, fontsize=8.5)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=PLAN, label="Official plan"), Patch(color=MODEL_COLOR, label="Model scenario for Kazakhstan")],
          frameon=False, fontsize=8, loc="lower left", labelcolor=INK2)
fig.suptitle("Coal in power: plans of other countries and model scenarios for Kazakhstan",
             x=0.02, ha="left", fontsize=10, color=INK)
fig.text(0.02, 0.012, "Coal generation except South Africa (capacity in operation). Periods differ and are given in the labels.\n"
                      "Russia: +19% in 2036 before returning to the 2023 level. Kazakhstan: exploratory model scenarios.", fontsize=7.5, color=INK2, ha="left")
fig.tight_layout(rect=(0, 0.085, 1, 0.98))
figure_11 = FIGURES / "figure_11_country_coal_plans_index.png"
fig.savefig(figure_11, dpi=300, facecolor=SURFACE)
plt.close(fig)
print(f"Wrote {figure_10} and {figure_11}")
