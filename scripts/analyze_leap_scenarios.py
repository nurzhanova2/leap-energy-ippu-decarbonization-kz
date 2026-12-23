"""Create reproducible tables and article figures from LEAP scenario assumptions.

The calculations duplicate the formulas written to the LEAP import workbook:
Current Accounts is the 2024 base year (2023 inventory proxy), Baseline is
flat after 2024, and mitigation scenarios linearly interpolate to their 2030
and 2050 targets. Only branches included in the LEAP IPPU model are reported.

--inventory crt2025 (default) uses the CRT 2025 proxy base of the archived
conference version; --inventory crt2026 uses the CRT 2026 inventory 2024 base
(data/metadata/leap_scenario_parameters_crt2026.csv) and writes outputs with the
suffix _crt2026.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt

from inventory_versions import VERSIONS, selected_version


PROCESSED = Path("data/processed")
FIGURES = Path("figures")
VERSION = selected_version()
SUFFIX = VERSIONS[VERSION]["suffix"]
PARAMETERS = Path(f"data/metadata/leap_scenario_parameters{SUFFIX}.csv")

# Base values in tonnes of gas and 2030/2050 factors, shared with
# scripts/fill_leap_import_template.py. In the LEAP import workbook the CH4
# (ferroalloys) and N2O (nitric acid) branches are entered in kg, the template
# unit, i.e. 1000 times the tonne values used here.
with PARAMETERS.open(encoding="utf-8", newline="") as handle:
    PARAMS = list(csv.DictReader(handle))

BASE = {row["process"]: (row["group"], row["gas"], float(row["base_t"])) for row in PARAMS}
FACTORS = {
    row["process"]: {
        "Moderate mitigation": (float(row["moderate_f2030"]), float(row["moderate_f2050"])),
        "Ambitious mitigation": (float(row["ambitious_f2030"]), float(row["ambitious_f2050"])),
    }
    for row in PARAMS
}

# AR5 GWP100. The raw CH4 and N2O LEAP effects are converted for aggregate charts.
GWP = {"CO2": 1, "CH4": 28, "N2O": 265}


def factors(name: str, scenario: str) -> tuple[float, float]:
    if scenario == "Baseline":
        return 1.0, 1.0
    if scenario in FACTORS[name]:
        return FACTORS[name][scenario]
    raise ValueError(scenario)


def factor_in_year(name: str, scenario: str, year: int) -> float:
    if year == 2024 or scenario == "Baseline":
        return 1.0
    f2030, f2050 = factors(name, scenario)
    if year <= 2030:
        return 1 + (f2030 - 1) * (year - 2024) / 6
    return f2030 + (f2050 - f2030) * (year - 2030) / 20


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def figures_crt2026(years: list[int], totals: dict, group_totals: dict) -> None:
    """Figures 4 and 5 for the CRT 2026 base in the common project palette."""
    blue, orange, grey = "#257de0", "#f47230", "#898781"
    surface, ink, ink2, grid, axis = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"
    thousands = plt.FuncFormatter(lambda v, _: f"{v:,.0f}")

    def style_axes(ax) -> None:
        ax.set_facecolor(surface)
        ax.grid(axis="y", color=grid, linewidth=0.6)
        ax.grid(axis="x", visible=False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(axis)
            ax.spines[side].set_linewidth(0.8)
        ax.tick_params(colors=ink2, labelsize=8, length=0)
        ax.yaxis.set_major_formatter(thousands)
        ax.set_axisbelow(True)

    # Figure 4: each line is named at its end, so no legend covers the Baseline.
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    fig.patch.set_facecolor(surface)
    style_axes(ax)
    for scenario, color in (("Baseline", grey), ("Moderate mitigation", orange), ("Ambitious mitigation", blue)):
        line = totals[scenario]
        ax.plot(years, line, color=color, linewidth=2, solid_capstyle="round", clip_on=False)
        for year in (2030, 2050):
            ax.scatter(year, line[years.index(year)], s=30, color=color, edgecolor=surface, linewidth=1.2,
                       zorder=4, clip_on=False)
        ax.annotate(f"{scenario.split()[0]}\n{line[-1]:,.0f}", (2050, line[-1]), xytext=(8, 0),
                    textcoords="offset points", va="center", fontsize=8, color=ink, annotation_clip=False)
    ax.set_xlim(2024, 2050)
    ax.set_xticks([2024, 2030, 2040, 2050])
    ax.set_ylim(0, 25000)
    ax.set_ylabel("kt CO$_2$eq (AR5)", color=ink2, fontsize=8.5)
    fig.suptitle("IPPU process emissions in three scenarios with constant production, Kazakhstan", x=0.02, ha="left",
                 fontsize=10, color=ink)
    fig.text(0.02, 0.02, "15 branches of the IPPU model; base year 2024 from CRT 2026. Exploratory scenarios, not forecasts.",
             fontsize=7.5, color=ink2, ha="left")
    fig.subplots_adjust(left=0.11, right=0.87, top=0.89, bottom=0.14)
    fig.savefig(FIGURES / f"figure_4_leap_ippu_scenario_pathways_2024_2050{SUFFIX}.png", dpi=300, facecolor=surface)
    plt.close(fig)

    # Figure 5: avoided emissions by process group.
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.1), sharey=True)
    fig.patch.set_facecolor(surface)
    for ax, scenario in zip(axes, ("Moderate mitigation", "Ambitious mitigation")):
        style_axes(ax)
        for x, year in enumerate((2030, 2050)):
            i, bottom = years.index(year), 0.0
            for group, color in (("Mineral industry", blue), ("Metal industry", orange), ("Chemical industry", grey)):
                avoided = group_totals["Baseline"][group][i] - group_totals[scenario][group][i]
                ax.bar(x, avoided, bottom=bottom, width=0.56, color=color,
                       label=group if x == 0 else None)
                if bottom:
                    ax.plot([x - 0.28, x + 0.28], [bottom, bottom], color=surface, linewidth=0.5, solid_capstyle="butt")
                bottom += avoided
            ax.text(x, bottom + 170, f"{bottom:,.0f}", ha="center", va="bottom", fontsize=8, color=ink)
        ax.set_xticks((0, 1), ("2030", "2050"))
        ax.set_xlim(-0.5, 1.5)
        ax.set_ylim(0, 14000)
        ax.set_title(scenario.split()[0], loc="left", fontsize=9, color=ink)
    axes[0].set_ylabel("Avoided emissions vs. Baseline,\nkt CO$_2$eq (AR5)", color=ink2, fontsize=8.5)
    axes[0].legend(facecolor=surface, edgecolor="none", framealpha=1, fontsize=8, loc="upper left", labelcolor=ink2,
                   reverse=True)
    fig.suptitle("Avoided IPPU process emissions by process group with constant production, Kazakhstan", x=0.02,
                 ha="left", fontsize=10, color=ink)
    fig.text(0.02, 0.02, "15 branches of the IPPU model; base year 2024 from CRT 2026. Numbers above the bars are totals.",
             fontsize=7.5, color=ink2, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.98), w_pad=2)
    fig.savefig(FIGURES / f"figure_5_leap_ippu_avoided_emissions_2024_2050{SUFFIX}.png", dpi=300, facecolor=surface)
    plt.close(fig)


def main() -> None:
    PROCESSED.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    scenarios = ["Baseline", "Moderate mitigation", "Ambitious mitigation"]
    years = list(range(2024, 2051))
    detail_rows = []
    totals = {scenario: [] for scenario in scenarios}
    group_totals = {scenario: {group: [] for group in ("Mineral industry", "Metal industry", "Chemical industry")}
                    for scenario in scenarios}

    for scenario in scenarios:
        for year in years:
            by_group = {group: 0.0 for group in group_totals[scenario]}
            for process, (group, gas, tonnes) in BASE.items():
                kt_co2eq = tonnes * GWP[gas] / 1000 * factor_in_year(process, scenario, year)
                by_group[group] += kt_co2eq
                detail_rows.append({
                    "scenario": scenario,
                    "year": year,
                    "process": process,
                    "group": group,
                    "gas": gas,
                    "emissions_kt_co2eq_ar5": round(kt_co2eq, 6),
                })
            totals[scenario].append(sum(by_group.values()))
            for group in by_group:
                group_totals[scenario][group].append(by_group[group])

    write_csv(PROCESSED / f"leap_ippu_scenario_results_2024_2050{SUFFIX}.csv", detail_rows)

    if VERSION == "crt2026":
        figures_crt2026(years, totals, group_totals)
        print("Wrote scenario table and figures.")
        return

    # Figures of the CRT 2025 base are kept exactly as first published.
    plt.style.use("seaborn-v0_8-whitegrid")
    colors = {"Baseline": "#455A64", "Moderate mitigation": "#F57C00", "Ambitious mitigation": "#00796B"}
    fig, ax = plt.subplots(figsize=(9.8, 5.7), layout="constrained")
    for scenario in scenarios:
        ax.plot(years, totals[scenario], label=scenario, color=colors[scenario], linewidth=2.5)
        for year in (2030, 2050):
            idx = years.index(year)
            ax.scatter(year, totals[scenario][idx], color=colors[scenario], s=24, zorder=3)
    ax.axvline(2024, color="#616161", linewidth=0.9, linestyle="--")
    ax.text(2024.15, max(totals["Baseline"]) * 1.012, "calibration year",
            fontsize=8, color="#424242")
    ax.set_xlim(2024, 2050)
    ax.set_ylim(bottom=0)
    ax.set_xlabel("Year")
    ax.set_ylabel("kt CO$_2$eq (AR5)")
    ax.set_title("LEAP IPPU scenario pathways, Kazakhstan, 2024–2050")
    ax.legend(frameon=False, loc="upper right")
    fig.savefig(FIGURES / f"figure_4_leap_ippu_scenario_pathways_2024_2050{SUFFIX}.png", dpi=300)
    plt.close(fig)

    # Avoided emissions by broad process group, relative to flat Baseline.
    target_years = [2030, 2050]
    groups = ["Mineral industry", "Metal industry", "Chemical industry"]
    group_colors = {"Mineral industry": "#4E79A7", "Metal industry": "#E15759", "Chemical industry": "#59A14F"}
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 5.6), sharey=True)
    for ax, scenario in zip(axes, ["Moderate mitigation", "Ambitious mitigation"]):
        bottoms = [0.0, 0.0]
        for group in groups:
            avoided = []
            for year in target_years:
                i = years.index(year)
                avoided.append(group_totals["Baseline"][group][i] - group_totals[scenario][group][i])
            ax.bar([str(year) for year in target_years], avoided, bottom=bottoms,
                   color=group_colors[group], label=group)
            bottoms = [a + b for a, b in zip(bottoms, avoided)]
        for i, value in enumerate(bottoms):
            ax.text(i, value + 170, f"{value:,.0f}", ha="center", fontsize=9)
        ax.set_title(scenario)
        ax.set_ylim(0, max(sum(group_totals["Baseline"][g][years.index(2050)] - group_totals["Ambitious mitigation"][g][years.index(2050)] for g in groups) * 1.13, 1))
    axes[0].set_ylabel("Avoided emissions vs. Baseline\n(kt CO$_2$eq, AR5)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.supxlabel("Year", y=0.105)
    fig.legend(handles, labels, ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 0.005))
    fig.suptitle("Avoided IPPU process emissions by group")
    fig.subplots_adjust(left=0.10, right=0.98, top=0.86, bottom=0.22, wspace=0.02)
    fig.savefig(FIGURES / f"figure_5_leap_ippu_avoided_emissions_2024_2050{SUFFIX}.png", dpi=300)
    plt.close(fig)

    print("Wrote scenario table and figures.")


if __name__ == "__main__":
    main()
