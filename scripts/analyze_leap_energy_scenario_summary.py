"""Summary tables and figures of the energy scenarios.

Reads data/processed/leap_energy_scenario_results_2024_2050_crt2026.csv
(written by scripts/analyze_leap_energy_scenarios.py) and writes:

  data/processed/leap_energy_scenario_summary_2024_2050_crt2026.csv
      total emissions of each scenario in the reporting years, the change
      against 2024, the difference from the baseline of the same demand
      variant and the cumulative difference from 2025;
  data/processed/leap_energy_scenario_by_sector_2024_2050_crt2026.csv
      the same emissions by sector group;
  figures/figure_8_energy_scenario_pathways_2024_2050_crt2026.png
  figures/figure_9_energy_combined_by_sector_2050_crt2026.png

The scenarios are exploratory: not forecasts, not cost-optimal pathways and
not an assessment of NDC compliance.
"""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PROCESSED = Path("data/processed")
FIGURES = Path("figures")
RESULTS = PROCESSED / "leap_energy_scenario_results_2024_2050_crt2026.csv"
SUMMARY = PROCESSED / "leap_energy_scenario_summary_2024_2050_crt2026.csv"
BY_SECTOR = PROCESSED / "leap_energy_scenario_by_sector_2024_2050_crt2026.csv"
BASE_YEAR, LAST_YEAR = 2024, 2050
REPORT_YEARS = (2024, 2030, 2035, 2040, 2045, 2050)
VARIANTS = ("high demand", "low demand")
SCENARIOS = ("Baseline", "Official plans", "Coal to gas", "Low-carbon power", "Efficiency", "Methane", "Combined")
GROUPS = ("Electricity generation", "Heat production", "Energy industries own use", "Industry", "Transport",
          "Buildings and other sectors", "Fugitive: coal", "Fugitive: oil and gas")

SURFACE, INK, INK2, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"


def group_of(branch):
    parts = branch.split("\\")
    if parts[0] == "Transformation":
        return parts[1]
    if parts[0] == "Non Energy":
        return "Fugitive: coal" if parts[2].startswith(("Coal", "Solid")) else "Fugitive: oil and gas"
    return {"Energy industries own use": "Energy industries own use", "Industry": "Industry",
            "Transport": "Transport", "Other sectors": "Buildings and other sectors"}[parts[1]]


emissions = defaultdict(float)     # (scenario name, year, group) -> kt CO2eq
with RESULTS.open(encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        emissions[(row["scenario"], int(row["year"]), group_of(row["branch"]))] += float(row["co2eq_kt_ar5"])


def total(name, year):
    return sum(emissions[(name, year, group)] for group in GROUPS)


summary, by_sector = [], []
for variant in VARIANTS:
    baseline = f"Baseline ({variant})"
    for scenario in SCENARIOS:
        name = f"{scenario} ({variant})"
        for year in REPORT_YEARS:
            value = total(name, year)
            cumulative = sum(total(name, y) - total(baseline, y) for y in range(BASE_YEAR + 1, year + 1))
            summary.append({
                "demand_variant": variant, "scenario": scenario, "year": year,
                "co2eq_kt_ar5": round(value, 1),
                "change_from_2024_percent": round(100 * (value / total(name, BASE_YEAR) - 1), 1),
                "difference_from_baseline_kt": round(value - total(baseline, year), 1),
                "cumulative_difference_from_baseline_since_2025_kt": round(cumulative, 1),
            })
            for group in GROUPS:
                by_sector.append({
                    "demand_variant": variant, "scenario": scenario, "year": year, "sector_group": group,
                    "co2eq_kt_ar5": round(emissions[(name, year, group)], 1),
                    "difference_from_baseline_kt": round(emissions[(name, year, group)] - emissions[(baseline, year, group)], 1),
                })

for path, rows in ((SUMMARY, summary), (BY_SECTOR, by_sector)):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} records to {path}")


def style_axes(ax, grid_axis="y"):
    ax.set_facecolor(SURFACE)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.6)
    ax.grid(axis="x" if grid_axis == "y" else "y", visible=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=INK2, labelsize=8.5, length=0)
    ax.set_axisbelow(True)


# ---- figure 8: emissions in 2030 and 2050 by scenario -------------------------------
DEMAND_ORDER = ("low demand", "high demand")   # as in the tables of the article
VARIANT_COLORS = {"high demand": "#257de0", "low demand": "#f47230"}
# Strategy for carbon neutrality (2023), Table 2: all sectors together, excluding land use, Mt CO2eq
STRATEGY = {2030: 344.7, 2050: 135.8}
base_level = total(f"Baseline ({VARIANTS[0]})", BASE_YEAR) / 1000
fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.8), sharey=True)
fig.patch.set_facecolor(SURFACE)
height = 0.36
for ax, year in zip(axes, (2030, LAST_YEAR)):
    style_axes(ax, grid_axis="x")
    for offset, variant in zip((-height / 2 - 0.02, height / 2 + 0.02), DEMAND_ORDER):
        values = [total(f"{scenario} ({variant})", year) / 1000 for scenario in SCENARIOS]
        positions = [i + offset for i in range(len(SCENARIOS))]
        ax.barh(positions, values, height=height, color=VARIANT_COLORS[variant], label=variant.capitalize())
        for position, value in zip(positions, values):
            ax.text(value + 6, position, f"{value:,.0f}", ha="left", va="center", fontsize=8, color=INK2, zorder=5,
                    bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 1.2})
    ax.axvline(base_level, color=INK, linewidth=1, linestyle="--", zorder=3)
    ax.axvline(STRATEGY[year], color=INK, linewidth=1.2, linestyle=":", zorder=3)
    for level, text in ((base_level, f"2024:\n{base_level:,.0f}"), (STRATEGY[year], f"Strategy:\n{STRATEGY[year]:,.0f}")):
        right = level == max(base_level, STRATEGY[year])     # labels on the outer sides of the two lines
        ax.text(level + (6 if right else -6), -0.86, text, ha="left" if right else "right", va="center", fontsize=8,
                color=INK, linespacing=1.05)
    ax.set_title(str(year), loc="left", fontsize=10, color=INK)
    ax.set_xlim(0, 640)
    ax.set_xlabel("Mt CO$_2$eq (AR5)", color=INK2, fontsize=9)
axes[0].set_yticks(range(len(SCENARIOS)))
axes[0].set_yticklabels(SCENARIOS, color=INK, fontsize=9)
axes[0].set_ylim(len(SCENARIOS) - 0.4, -1.3)
handles, labels = axes[1].get_legend_handles_labels()
fig.legend(handles, labels, frameon=False, fontsize=8.5, loc="upper right", ncol=2, labelcolor=INK2, bbox_to_anchor=(0.99, 0.945))
fig.suptitle("Energy emissions in seven scenarios under two demand variants, Kazakhstan",
             x=0.02, ha="left", fontsize=10, color=INK)
fig.text(0.02, 0.015, "IPCC sector 1 (fuel combustion and fugitive emissions), base year 2024 from CRT 2026.\n"
                      "Exploratory scenarios, not forecasts. Dashed line: 2024 level of Energy. Dotted line: level of the "
                      "Strategy\nfor all sectors together, excluding land use (2030: 345; 2050: 136).",
         fontsize=7.5, color=INK2, ha="left")
fig.tight_layout(rect=(0, 0.105, 1, 0.98))
figure_8 = FIGURES / "figure_8_energy_scenario_pathways_2024_2050_crt2026.png"
fig.savefig(figure_8, dpi=300, facecolor=SURFACE)
plt.close(fig)

# ---- figure 9: from the baseline to the combined scenario in 2050, by sector group ----
SHORT = {"Electricity generation": "Electricity", "Heat production": "Heat", "Energy industries own use": "Energy\nindustries",
         "Industry": "Industry", "Transport": "Transport", "Buildings and other sectors": "Buildings\nand other",
         "Fugitive: coal": "Fugitive:\ncoal", "Fugitive: oil and gas": "Fugitive:\noil and gas"}
fig, axes = plt.subplots(2, 1, figsize=(7.2, 6.6), sharey=True)
fig.patch.set_facecolor(SURFACE)
for ax, variant in zip(axes, DEMAND_ORDER):
    style_axes(ax)
    start = total(f"Baseline ({variant})", LAST_YEAR) / 1000
    end = total(f"Combined ({variant})", LAST_YEAR) / 1000
    ax.bar(0, start, width=0.7, color=INK2)
    ax.text(0, start + 8, f"{start:,.0f}", ha="center", fontsize=8.5, color=INK)
    level = start
    for i, group in enumerate(GROUPS, start=1):
        change = (emissions[(f"Combined ({variant})", LAST_YEAR, group)]
                  - emissions[(f"Baseline ({variant})", LAST_YEAR, group)]) / 1000
        ax.bar(i, change, bottom=level, width=0.7, color="#257de0")
        ax.plot([i - 1.35, i + 0.35], [level, level], color=AXIS, linewidth=0.7)
        level += change
        ax.text(i, level - 8, f"{change:,.0f}".replace("-", "−"), ha="center", va="top", fontsize=8.5, color=INK, zorder=5,
                bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 0.8})
    last = len(GROUPS) + 1
    ax.plot([last - 1.35, last + 0.35], [level, level], color=AXIS, linewidth=0.7)
    ax.bar(last, end, width=0.7, color=INK2)
    ax.text(last, end + 8, f"{end:,.0f}", ha="center", fontsize=8.5, color=INK)
    ax.axhline(base_level, color=INK, linewidth=1, linestyle="--")
    ax.text(1, base_level - 8, f"2024: {base_level:,.0f}", ha="center", va="top", fontsize=8, color=INK)
    ax.set_xticks(range(last + 1))
    ax.set_xticklabels(["Baseline\n2050"] + [SHORT[group] for group in GROUPS] + ["Combined\n2050"], fontsize=7.8, color=INK)
    ax.set_title(variant.capitalize(), loc="left", fontsize=10, color=INK)
    ax.set_ylim(0, 580)
for ax in axes:
    ax.set_ylabel("Mt CO$_2$eq (AR5)", color=INK2, fontsize=8.5)
fig.suptitle("From the Baseline to the Combined scenario in 2050: where emissions are reduced", x=0.02, ha="left",
             fontsize=10, color=INK)
fig.text(0.02, 0.012, "Blue bars: difference between the Combined scenario and the Baseline in each sector group. "
                      "Exploratory scenarios, not forecasts.", fontsize=7.5, color=INK2, ha="left")
fig.tight_layout(rect=(0, 0.035, 1, 0.985))
figure_9 = FIGURES / "figure_9_energy_combined_by_sector_2050_crt2026.png"
fig.savefig(figure_9, dpi=300, facecolor=SURFACE)
plt.close(fig)
print(f"Wrote {figure_8} and {figure_9}")

for variant in VARIANTS:
    print(variant)
    for scenario in SCENARIOS:
        row = next(r for r in summary if r["demand_variant"] == variant and r["scenario"] == scenario and r["year"] == LAST_YEAR)
        print(f"  {scenario}: 2050 {row['co2eq_kt_ar5']:,.1f} kt, {row['change_from_2024_percent']:+.1f}% from 2024, "
              f"{row['difference_from_baseline_kt']:,.1f} from baseline, cumulative {row['cumulative_difference_from_baseline_since_2025_kt']:,.1f}")
    for group in GROUPS:
        b = emissions[(f"Baseline ({variant})", LAST_YEAR, group)]
        c = emissions[(f"Combined ({variant})", LAST_YEAR, group)]
        print(f"    {group}: 2024 {emissions[(f'Baseline ({variant})', BASE_YEAR, group)]:,.1f}, baseline {b:,.1f}, combined {c:,.1f}")
