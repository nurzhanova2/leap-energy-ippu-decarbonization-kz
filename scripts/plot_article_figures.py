"""Draw the two new figures of the joint article (Energy and IPPU).

1. Emissions of the Energy and IPPU sectors in selected years, 1990-2024
   (complete sectors, CRT 2026, AR5). The sectors are shown in two panels with
   different scales and are not added up.
2. The three IPPU scenarios in 2050 with constant production and with the
   industrial growth of the Energy model (low and high demand).

The script only reads CSV files; it does not calculate new results.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PROCESSED = Path("data/processed")
FIGURES = Path("figures")
SELECTED_YEARS = (1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024)
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#898781"
SURFACE, INK, INK2, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"


def read(name: str) -> list[dict]:
    with (PROCESSED / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def style_axes(ax) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.grid(axis="x", visible=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=INK2, labelsize=8, length=0)
    ax.set_axisbelow(True)


def sector_history() -> None:
    energy = {int(r["inventory_year"]): float(r["co2_ch4_n2o_kt_co2eq_ar5"]) / 1000
              for r in read("unfccc_energy_emissions_1990_2024_crt2026.csv") if r["category_code"] == "1"}
    ippu = {int(r["inventory_year"]): float(r["total_ippu_kt_co2eq_ar5"]) / 1000
            for r in read("ippu_historical_summary_1990_2024_crt2026.csv")}
    if sorted(energy) != list(range(1990, 2025)) or sorted(ippu) != sorted(energy):
        raise SystemExit("The Energy and IPPU series must both cover 1990-2024")

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.7))
    fig.patch.set_facecolor(SURFACE)
    notes = []
    for ax, name, series, color, digits, top in (
            (axes[0], "Energy", energy, BLUE, 0, 400), (axes[1], "IPPU", ippu, ORANGE, 1, 30)):
        style_axes(ax)
        values = [series[year] for year in SELECTED_YEARS]
        ax.bar(range(len(values)), values, width=0.68, color=color)
        for i, value in enumerate(values):
            ax.text(i, value + top * 0.012, f"{value:.{digits}f}", ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_xticks(range(len(values)), SELECTED_YEARS)
        ax.set_ylim(0, top)
        ax.set_title(f"{name} (axis to {top} Mt)", loc="left", fontsize=9, color=INK)
        low, high = min(series, key=series.get), max(series, key=series.get)
        notes.append(f"{name}: minimum {series[low]:.1f} in {low}, maximum {series[high]:.1f} in {high}")
        print(name, {year: round(series[year], 1) for year in SELECTED_YEARS}, notes[-1])
    axes[0].set_ylabel("Mt CO$_2$eq (AR5)", color=INK2, fontsize=8.5)
    fig.suptitle("Greenhouse gas emissions of the Energy and IPPU sectors, Kazakhstan", x=0.02, ha="left",
                 fontsize=10, color=INK)
    fig.text(0.02, 0.02, "The two vertical scales differ. Selected years; over all years 1990–2024 (Mt):\n" + "; ".join(notes) + ".",
             fontsize=7.5, color=INK2, ha="left", va="bottom", linespacing=1.4)
    fig.tight_layout(rect=(0, 0.1, 1, 0.97), w_pad=2)
    fig.savefig(FIGURES / "figure_12_energy_ippu_emissions_1990_2024_crt2026.png", dpi=300, facecolor=SURFACE)
    plt.close(fig)


def ippu_common_growth() -> None:
    rows = read("leap_ippu_common_growth_summary_2024_2050_crt2026.csv")
    value = {(r["demand_variant"], r["scenario"], int(r["year"])): r for r in rows}
    scenarios = {"Baseline": "Baseline", "Moderate mitigation": "Moderate", "Ambitious mitigation": "Ambitious"}
    cases = (("Constant production", "low demand", "constant_production_kt", GREY),
             ("Common growth, low demand", "low demand", "co2eq_kt_ar5", ORANGE),
             ("Common growth, high demand", "high demand", "co2eq_kt_ar5", BLUE))
    base = float(value[("low demand", "Baseline", 2024)]["co2eq_kt_ar5"])

    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    fig.patch.set_facecolor(SURFACE)
    style_axes(ax)
    for k, (label, variant, column, color) in enumerate(cases):
        for i, scenario in enumerate(scenarios):
            level = float(value[(variant, scenario, 2050)][column])
            x = i + (k - 1) * 0.28
            ax.bar(x, level, width=0.255, color=color, label=label if i == 0 else None)
            # Keep the label off the dashed 2024 line when the bar ends just below it.
            label_y = base + 500 if base - 2500 < level < base else level + 500
            ax.text(x, label_y, f"{level:,.0f}", ha="center", va="bottom", fontsize=8, color=INK, zorder=5,
                    bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 0.8})
            print(scenario, label, round(level, 1))
    ax.axhline(base, color=INK, linewidth=1, linestyle="--", zorder=3)
    ax.text(2.98, base + 500, f"2024: {base:,.0f}", ha="right", va="bottom", fontsize=8, color=INK)
    ax.set_xlim(-0.5, 3.0)
    ax.set_xticks(range(3), scenarios.values(), fontsize=9, color=INK)
    ax.set_ylim(0, 52000)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_ylabel("kt CO$_2$eq (AR5)", color=INK2, fontsize=8.5)
    ax.legend(facecolor=SURFACE, edgecolor="none", framealpha=1, fontsize=8, loc="upper right", labelcolor=INK2)
    fig.suptitle("IPPU process emissions in 2050 by scenario and production growth, Kazakhstan", x=0.02, ha="left",
                 fontsize=10, color=INK)
    fig.text(0.02, 0.02, "15 branches of the IPPU model. Common growth applies the industrial energy-use index of the Energy model to output\n"
                         "(author assumption). Exploratory scenarios, not forecasts. The dashed line is the 2024 level.",
             fontsize=7.5, color=INK2, ha="left", va="bottom", linespacing=1.4)
    fig.tight_layout(rect=(0, 0.09, 1, 0.98))
    fig.savefig(FIGURES / "figure_13_ippu_common_growth_2050_crt2026.png", dpi=300, facecolor=SURFACE)
    plt.close(fig)


if __name__ == "__main__":
    sector_history()
    ippu_common_growth()
