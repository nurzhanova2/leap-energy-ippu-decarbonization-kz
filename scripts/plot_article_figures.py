"""Draw the figures of the joint article that cover both sectors (Energy and IPPU).

1. Emissions of the Energy and IPPU sectors in selected years, 1990-2024
   (complete sectors, CRT 2026, AR5). The sectors are shown in two panels with
   different scales and are not added up.
2. The three IPPU scenarios in 2050 with constant production and with the
   industrial growth of the Energy model (low and high demand).
3. Emission sources by the kind of official target they have, 2024 and 2050.
4. Emissions if all numerical targets are met, against the Strategy level.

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


def number(rows: list[dict], **keys) -> float:
    found = [float(r["value"]) for r in rows if all(r[k] == v for k, v in keys.items())]
    if len(found) != 1:
        raise SystemExit(f"{len(found)} values for {keys}")
    return found[0]


def target_coverage() -> None:
    """Three panels with the same scale; the colour shows whether a source has its own numerical target to 2050."""
    rows = read("policy_target_coverage_crt2026.csv")
    groups = (("Electricity generation", "A", ("Transformation\\Electricity",)), ("Industry (fuel combustion)", "A", ("Demand\\Industry",)),
              ("Housing and services", "A", ("Demand\\Other sectors\\Residential", "Demand\\Other sectors\\Commercial")),
              ("Fugitive methane (target to 2035)", "B", ("Non Energy",)), ("Heat production", "C", ("Transformation\\Heat",)),
              ("Transport", "D", ("Demand\\Transport",)), ("Energy industries own use", "D", ("Demand\\Energy industries",)),
              ("Fugitive and flaring CO$_2$", "D", ("Non Energy",)), ("Agriculture and other fuel use", "DE", ("Demand\\Other sectors\\Agriculture", "Demand\\Other sectors\\Not specified")),
              ("IPPU, 15 processes", "D", ()))
    colors = {"A": BLUE, "B": GREY, "C": GREY, "D": ORANGE, "DE": ORANGE}
    panels = (("2024", "low demand", "2024"), ("2050 Baseline, low demand", "low demand", "2050"), ("2050 Baseline, high demand", "high demand", "2050"))
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 4.4), sharey=True, sharex=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, (title, variant, year) in zip(axes, panels):
        style_axes(ax)
        ax.grid(axis="x", color=GRID, linewidth=0.6, visible=True)
        ax.grid(axis="y", visible=False)
        covered = whole = 0.0
        for i, (label, kind, prefixes) in enumerate(groups):
            if prefixes:
                value = sum(float(r["value"]) for r in rows if r["block"] == "coverage by source" and r["case"] == "Baseline"
                            and r["demand_variant"] == variant and r["year"] == year and r["item"].startswith(prefixes)
                            and r["item"][-1] in kind)
            else:
                value = number(rows, block="coverage by class", case="Baseline", demand_variant=variant, year=year, item="IPPU (15 branches), class D")
            whole += value
            covered += value if kind == "A" else 0.0
            ax.barh(i, value, height=0.66, color=colors[kind])
            ax.text(value + 3, i, f"{value:.1f}", va="center", ha="left", fontsize=8, color=INK)
        ax.set_title(f"{title}\n{whole:.1f} Mt, {100 * covered / whole:.0f}% with target", loc="left", fontsize=8, color=INK)
        ax.set_xlim(0, 195)
        ax.set_xticks((0, 50, 100, 150))
        print(title, round(whole, 1), round(100 * covered / whole, 1))
    axes[0].set_yticks(range(len(groups)), [g[0] for g in groups], fontsize=8, color=INK)
    axes[0].invert_yaxis()
    axes[1].set_xlabel("Mt CO$_2$eq (AR5)", color=INK2, fontsize=8.5)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, GREY, ORANGE)]
    fig.legend(handles, ["Own numerical target to 2050", "Target to 2035, or covered indirectly", "No numerical target found"],
               loc="upper left", ncol=3, fontsize=8, frameon=False, labelcolor=INK2, bbox_to_anchor=(0.005, 0.95))
    fig.suptitle("Emission sources with and without an official numerical target, Kazakhstan", x=0.015, ha="left", fontsize=10, color=INK)
    fig.text(0.015, 0.015, "Targets found in the documents read; a target may concern energy use or technology, not emissions. Heat has no target of its own,\n"
                           "but its demand is touched by targets for buildings and industry. IPPU without F-gases and product use.",
             fontsize=7.5, color=INK2, ha="left", va="bottom", linespacing=1.4)
    fig.tight_layout(rect=(0, 0.08, 1, 0.92), w_pad=0.8)
    fig.savefig(FIGURES / "figure_17_policy_target_coverage_2024_2050_crt2026.png", dpi=300, facecolor=SURFACE)
    plt.close(fig)


def all_targets_met() -> None:
    rows = read("policy_target_coverage_crt2026.csv")
    case = "Official plans and four further targets"
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    fig.patch.set_facecolor(SURFACE)
    style_axes(ax)
    ticks, names = [], []
    for i, year in enumerate(("2030", "2040", "2050")):
        for k, variant in enumerate(("low demand", "high demand")):
            left = {c: number(rows, block="all targets met", case=case, demand_variant=variant, year=year, item=f"left in class {c}") for c in "ABCDE"}
            process = number(rows, block="coverage by class", case="Baseline", demand_variant=variant, year=year, item="IPPU (15 branches), class D")
            x, bottom = i + (k - 0.5) * 0.4, 0.0
            for value, color, label, hatch in ((left["A"], BLUE, "Energy: own target to 2050", None),
                                               (left["B"] + left["C"], GREY, "Energy: target to 2035, or covered indirectly", None),
                                               (left["D"] + left["E"], ORANGE, "Energy: no numerical target found", None),
                                               (process, SURFACE, "IPPU, 15 processes, no new measures", "////")):
                ax.bar(x, value, bottom=bottom, width=0.36, color=color, edgecolor=ORANGE if hatch else SURFACE, linewidth=0.8, hatch=hatch,
                       label=label if not ticks else None)
                line = number(rows, block="all targets met", case="Strategy level, all sectors without land use", year=year, item="level")
                middle = bottom + value / 2
                if abs(middle - line) < 14 and value > 60:                               # keep the label off the dashed line
                    middle = line + 18
                ax.text(x, middle, f"{value:.1f}", ha="center", va="center", fontsize=8, color="white" if color == BLUE else INK,
                        bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 0.6} if hatch else None)
                bottom += value
            level = number(rows, block="all targets met", case="Strategy level, all sectors without land use", year=year, item="level")
            above = level + 6 if level - 22 < bottom < level else bottom + 5          # keep the total off the dashed line
            ax.text(x - (0.06 if year == "2050" else 0), above, f"{bottom:.1f}", ha="center", va="bottom", fontsize=8.5, color=INK)
            firm = process + number(rows, block="NDC 3.0 targets met", case="all targets without methane and without the exit from coal",
                                    demand_variant=variant, year=year, item="Energy")
            if year == "2050":   # earlier years: Table S41; the marks would hide the totals
                ax.plot(x + 0.11, firm, marker="D", markersize=5, color=INK, markerfacecolor=SURFACE, linestyle="none", zorder=6,
                        label="Total without conditional targets, 2050" if k == 0 else None)
                ax.text(x + 0.11, firm + 11, f"{firm:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
            ticks.append(x)
            names.append(f"{year}\n{variant.split()[0]}")
            print(year, variant, round(bottom, 1))
        ax.plot((i - 0.41, i + 0.5), (level, level), color=INK, linewidth=1.3, linestyle="--", zorder=4)
        ax.text(i + 0.41, level + 4, f"{level:.1f}", ha="left", va="bottom", fontsize=8, color=INK, zorder=5)
    ax.plot([], [], color=INK, linewidth=1.3, linestyle="--", label="Strategy level, all sectors without land use")
    ax.set_xlim(-0.55, 2.65)
    ax.set_ylim(0, 600)
    ax.set_xlabel("Year and demand variant", color=INK2, fontsize=8.5)
    ax.set_xticks(ticks, names, fontsize=8)
    ax.set_ylabel("Mt CO$_2$eq (AR5)", color=INK2, fontsize=8.5)
    ax.legend(facecolor=SURFACE, edgecolor="none", framealpha=1, fontsize=7, loc="upper left", ncol=2, labelcolor=INK2, borderaxespad=0.1, columnspacing=1.0)
    fig.suptitle("Emissions of Energy and IPPU if all numerical targets are met, against the Strategy level", x=0.02, ha="left", fontsize=10, color=INK)
    fig.text(0.02, 0.02, "Official plans plus targets for methane, buildings (per person), industry and exit from coal-fired power; CO$_2$ capture is not counted.\n"
                         "A check, not a scenario or forecast. The Strategy level also has to hold agriculture and waste, which are not shown.",
             fontsize=7.5, color=INK2, ha="left", va="bottom", linespacing=1.4)
    fig.tight_layout(rect=(0, 0.09, 1, 0.98))
    fig.savefig(FIGURES / "figure_18_all_numerical_targets_2030_2050_crt2026.png", dpi=300, facecolor=SURFACE)
    plt.close(fig)


if __name__ == "__main__":
    sector_history()
    ippu_common_growth()
    target_coverage()
    all_targets_met()
