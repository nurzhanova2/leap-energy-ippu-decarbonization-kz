"""What the Energy sector would lack to reach the Strategy levels beyond Combined.

Back-calculation (backcasting) from the 2040 and 2050 levels of the carbon
neutrality Strategy. It is a separate analysis, NOT a scenario: the seven
Energy scenarios and their results are not changed. The model has no costs,
capacities or construction times, so nothing here is an optimum, a forecast or
a statement that a level can or cannot be reached.

The Strategy levels cover all sectors without land use. Energy alone is set
against them. "Other sectors" is the part of the level that is assumed to be
taken by the rest of the economy; 0 is the weakest condition.

Extra cuts are applied on top of Combined with the functions of
scripts/analyze_leap_energy_scenarios.py, so that the linked effects are
included: less coal use lowers coal-mining emissions (not the exported part),
and electrification raises electricity demand. Two methods bound the result:

  clean carrier   the energy that causes emissions is replaced by a carrier
                  without emissions whose supply is outside the model;
  electrification fuels and heat are replaced by electricity (TJ of electricity
                  per TJ replaced: RATIO, author assumptions).

The mix of power plants follows the rules of Combined at the demand of each run:
nuclear stays within the official capacity and hydropower within its limit, so
additional electricity demand is not met by more nuclear or hydro output.

Cuts in electricity generation (emitting plants replaced by plants without
emissions) and in fugitive emissions are the same in both methods.

Output: data/processed/energy_gap_to_strategy_2040_2050_crt2026.csv (long format)
        figures/figure_14_energy_gap_to_strategy_2050_crt2026.png

Run from the repository root:
    python scripts/analyze_energy_gap_to_strategy.py
"""

import contextlib
import copy
import csv
import io
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def without_writing(names):
    """Import the scenario modules; both write their files on import, which is not wanted here."""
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


model, summary, builder = without_writing(["analyze_leap_energy_scenarios", "analyze_leap_energy_scenario_summary",
                                           "build_leap_energy_scenario_parameters"])

LEVERS = Path("data/metadata/energy_scenario_levers_kz.csv")
OUTPUT = Path("data/processed/energy_gap_to_strategy_2040_2050_crt2026.csv")
FIGURE = Path("figures/figure_14_energy_gap_to_strategy_2050_crt2026.png")
GROUPS = summary.GROUPS
ELECTRICITY, HEAT, OWN, INDUSTRY, TRANSPORT, BUILDINGS, COAL_F, OILGAS_F = GROUPS
SECTOR = {OWN: "Energy industries own use", INDUSTRY: "Industry", TRANSPORT: "Transport", BUILDINGS: "Other sectors"}
VARIANTS = ("low demand", "high demand")
METHODS = ("clean carrier", "electrification")
RATIO = {HEAT: 0.33, TRANSPORT: 0.33, BUILDINGS: 0.33, INDUSTRY: 1.0, OWN: 1.0}   # author assumptions
OTHER_SECTORS = (0, 20, 40, 60)        # Mt taken by the other sectors; illustrative
LIMITED = (INDUSTRY, COAL_F, OILGAS_F)
LIMITS = (0, 25, 50, 75)               # largest extra cut of the limited groups, percent; illustrative
SEQUENCE = (ELECTRICITY, HEAT, TRANSPORT, BUILDINGS, INDUSTRY, OWN, COAL_F, OILGAS_F)
CLEAN = "Zero-emission supply"
RESIDENTIAL = "Demand\\Other sectors\\Residential"

rows = []


def add(block, variant, year, method, item, other, value, unit):
    rows.append({"block": block, "demand_variant": variant, "year": year, "method": method, "item": item,
                 "other_sectors_mt": other, "value": f"{value:.4f}" if isinstance(value, float) else value, "unit": unit})


level = {}
for row in model.read(LEVERS):
    if row["lever_id"] in ("K016", "K017"):   # Strategy, Table 2, all sectors without land use
        level[int(row["year"])] = float(row["value"])


def run(name, year):
    """Emissions by group (Mt) and the energy rows of one year."""
    model.YEARS = (model.BASE_YEAR, year)
    emission_rows, energy_rows = model.calculate(name)
    result = dict.fromkeys(GROUPS, 0.0)
    for row in emission_rows:
        if row["year"] == year:
            result[summary.group_of(row["branch"])] += row["co2eq_kt_ar5"] / 1000
    energy = [row[2:] for row in energy_rows if row[1] == year]
    for module, carrier in model.MODULES.items():
        supply = sum(tj for flow, branch, _, tj in energy if branch == module and flow in ("output", "net imports"))
        use = sum(tj for flow, _, fuel, tj in energy if flow == "final energy use" and fuel == carrier)
        use += sum(tj for flow, branch, _, tj in energy if flow == "network losses" and branch == module)
        # The generation shares of Combined add up to 100.08% (rounding in the source table).
        if abs(supply - use) > 1e-3 * max(use, 1.0):
            raise SystemExit(f"{carrier} does not balance: {supply} against {use}")
    return result, energy


base_runs = {(v, y): run(f"Combined ({v})", y) for v in VARIANTS for y in (2040, 2050)}


def with_cuts(variant, year, cuts, method, growth=None):
    """Combined with extra cuts (group -> 0..1); growth replaces the 2050 demand index."""
    source, name = f"Combined ({variant})", "gap analysis"
    given = copy.deepcopy(model.points[source])
    ratios = {key[1]: value for key, value in model.ratios.items() if key[0] == source}

    if growth is not None:
        for path in {path for path, _ in model.demand}:
            if path != RESIDENTIAL:
                given[("activity_index", path, "", "")] = {year: growth}
        population = model.interpolate(given[("activity_index", RESIDENTIAL, "", "")], year, 1.0)
        given[("intensity_factor", RESIDENTIAL + "\\Electricity", "", "")] = {year: growth / population}

    def shift(path, fuel, to_fuel, cut, ratio):
        key = ("fuel_shift", path, fuel, to_fuel)
        if key in given and ratios.get(key, 1.0) != ratio:
            raise SystemExit(f"Two substitution ratios for {key}")
        before = model.interpolate(given.pop(key, None), year, 0.0)
        given[key] = {year: 1 - (1 - before) * (1 - cut)}
        ratios[key] = ratio

    for group, cut in cuts.items():
        if group in SECTOR:
            to_fuel = "Electricity" if method == "electrification" else CLEAN
            ratio = RATIO[group] if method == "electrification" else 1.0
            pairs = {key for key in model.demand if key[0].split("\\")[1] == SECTOR[group]}
            pairs |= {(key[1], key[3]) for key in given if key[0] == "fuel_shift" and key[1].split("\\")[1] == SECTOR[group]}
            for path, fuel in sorted(pairs):
                if fuel not in ("Electricity", "Heat", CLEAN):
                    shift(path, fuel, to_fuel, cut, ratio)
        elif group == HEAT and method == "electrification":
            for path, fuel in model.demand:
                if fuel == "Heat":
                    shift(path, "Heat", "Electricity", cut, RATIO[HEAT])
        elif group == HEAT:
            output = {p: tj for flow, branch, p, tj in base_runs[(variant, year)][1] if flow == "output" and branch == group}
            required = sum(tj for flow, _, fuel, tj in base_runs[(variant, year)][1]
                           if flow == "final energy use" and fuel == model.MODULES[group])
            required += sum(tj * (1 if flow == "network losses" else -1) for flow, branch, _, tj in base_runs[(variant, year)][1]
                            if branch == group and flow in ("network losses", "net imports"))
            replaced = 0.0
            for process, tj in output.items():
                share = 100 * tj / required
                if (group, process) in model.THERMAL:
                    replaced, share = replaced + share * cut, share * (1 - cut)
                given[("process_share", f"{group}\\{process}", "", "")] = {year: share}
            given[("process_share", f"{group}\\{CLEAN}", "", "")] = {year: replaced}
        elif group != ELECTRICITY:
            for origin, gas in model.fugitive:
                if summary.group_of(f"Non Energy\\Fugitive\\{origin}") == group:
                    whole = model.interpolate(given.get(("fugitive_factor", origin, "", "")), year, 1.0)
                    before = model.interpolate(given.get(("fugitive_factor", f"{origin}\\{gas}", "", "")), year, whole)
                    given[("fugitive_factor", f"{origin}\\{gas}", "", "")] = {year: before * (1 - cut)}

    # power plants come last: the limits in GW and TWh depend on the electricity demand of this run
    output = builder.mix.generation_twh(given, ratios, builder.BASE_DEMAND, builder.LOSSES, builder.NET_IMPORTS, (year,))
    shares = builder.mix.low_carbon_mix(output, builder.base_share, builder.SOURCE_SHARE, builder.MIX_RULES)[0]
    cut, replaced = cuts.get(ELECTRICITY, 0.0), 0.0
    for process, series in shares.items():
        share = series[year]
        if (ELECTRICITY, process) in model.THERMAL:
            replaced, share = replaced + share * cut, share * (1 - cut)
        given[("process_share", f"{ELECTRICITY}\\{process}", "", "")] = {year: share}
    if replaced:
        given[("process_share", f"{ELECTRICITY}\\{CLEAN}", "", "")] = {year: replaced}

    model.points[name] = given
    for key in [key for key in model.ratios if key[0] == name]:
        del model.ratios[key]
    model.ratios.update({(name, key): value for key, value in ratios.items()})
    return run(name, year)


def total(variant, year, cuts, method, growth=None):
    return sum(with_cuts(variant, year, cuts, method, growth)[0].values())


def bisect(function, target, low, high):
    """Argument at which a monotonic function equals the target; None if it stays above."""
    if function(low) <= target:
        return low
    if function(high) > target:
        return None
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if function(middle) > target else (low, middle)
    return high


# ---- control: no cuts returns Combined --------------------------------------------
stored = {}
for row in summary.by_sector:
    if row["scenario"] == "Combined":
        stored[(row["demand_variant"], row["year"], row["sector_group"])] = row["co2eq_kt_ar5"] / 1000
for (variant, year), (groups, _) in base_runs.items():
    for method in METHODS:
        again = with_cuts(variant, year, dict.fromkeys(GROUPS, 0.0), method)[0]
        for group in GROUPS:
            if abs(again[group] - groups[group]) > 1e-5 or abs(groups[group] - stored[(variant, year, group)]) > 6e-5:
                raise SystemExit(f"Control run differs from Combined: {variant} {year} {group}")
if abs(total("high demand", 2050, {}, METHODS[0], growth=1.648049) - sum(base_runs[("low demand", 2050)][0].values())) > 0.01:
    raise SystemExit("The high-demand run with the low-demand index does not return the low-demand run")

# ---- results ------------------------------------------------------------------------
base_2024 = summary.total("Combined (low demand)", 2024) / 1000
for (variant, year), (groups, energy) in base_runs.items():
    combined = sum(groups.values())
    for group in GROUPS:
        add("combined", variant, year, "", group, "", groups[group], "Mt CO2eq")
    add("combined", variant, year, "", "Total", "", combined, "Mt CO2eq")
    for other in OTHER_SECTORS:
        room = level[year] - other
        add("gap", variant, year, "", "level left for Energy", other, room, "Mt CO2eq")
        add("gap", variant, year, "", "gap of Combined", other, combined - room, "Mt CO2eq")
        add("gap", variant, year, "", "extra cut needed relative to Combined", other, 100 * (1 - room / combined), "%")
        add("rate", variant, year, "", "average change per year from 2024 to the level", other,
            100 * ((room / base_2024) ** (1 / (year - 2024)) - 1), "% per year")
    add("rate", variant, year, "", "average change per year from 2024 in Combined", "",
        100 * ((combined / base_2024) ** (1 / (year - 2024)) - 1), "% per year")

    for method in METHODS:
        for size in (1, 2):
            for chosen in combinations(GROUPS, size):
                add("full removal", variant, year, method, " + ".join(chosen), "",
                    total(variant, year, dict.fromkeys(chosen, 1.0), method), "Mt CO2eq left")
        for other in OTHER_SECTORS:
            room = level[year] - other
            uniform = bisect(lambda x: total(variant, year, dict.fromkeys(GROUPS, x), method), room, 0.0, 1.0)
            add("uniform cut", variant, year, method, "all groups", other, 100 * uniform, "% beyond Combined")
            for limit in LIMITS:
                def limited(x):
                    return total(variant, year, {g: min(x, limit / 100) if g in LIMITED else x for g in GROUPS}, method)
                need = bisect(limited, room, 0.0, 1.0)
                item = f"industry and fugitive emissions cut by at most {limit}%"
                add("limited groups", variant, year, method, item, other,
                    "not reached" if need is None else 100 * need, "% beyond Combined in the other groups")
                if other == 0:
                    add("limited groups, others removed fully", variant, year, method, item, "", limited(1.0), "Mt CO2eq left")

# minimal sets of fully removed groups, 2050
minimal = {}
for variant in VARIANTS:
    for method in METHODS:
        left = {frozenset(c): total(variant, 2050, dict.fromkeys(c, 1.0), method)
                for size in range(9) for c in combinations(GROUPS, size)}
        for other in OTHER_SECTORS:
            enough = {c for c, value in left.items() if value <= level[2050] - other}
            sets = sorted((c for c in enough if not any(c - {g} in enough for g in c)),
                          key=lambda c: (len(c), left[c]))
            minimal[(variant, method, other)] = sets
            add("minimal sets", variant, 2050, method, "smallest number of groups", other, len(sets[0]), "groups")
            add("minimal sets", variant, 2050, method, "number of minimal sets", other, len(sets), "sets")
            for group in GROUPS:
                add("minimal sets", variant, 2050, method, f"sets that contain {group}", other,
                    sum(group in c for c in sets), "sets")
            for chosen in sets:
                add("minimal sets", variant, 2050, method, " + ".join(g for g in GROUPS if g in chosen), other,
                    left[chosen], "Mt CO2eq left")

# demand index under the measures of Combined (the index of the producing sectors and of all electricity)
for growth in (0.5, 0.75, 1.0, 1.25, 1.5):
    add("demand index", "", 2050, "", f"emissions of Combined at index {growth}", "",
        total("low demand", 2050, {}, METHODS[0], growth), "Mt CO2eq")
for other in OTHER_SECTORS:
    # emissions grow with the index, so the search runs over the reduction from index 1; 0.1 is the lower end
    found = bisect(lambda d: total("low demand", 2050, {}, METHODS[0], 1 - d), level[2050] - other, 0.0, 0.9)
    found = "none above 0.1" if found is None else 1 - found
    add("demand index", "", 2050, "", "index at which Combined equals the level (2024 = 1)", other, found, "index")
    for method in METHODS:
        add("demand index", "", 2050, method, "uniform cut at constant demand (index 1)", other,
            100 * bisect(lambda x: total("low demand", 2050, dict.fromkeys(GROUPS, x), method, 1.0), level[2050] - other, 0.0, 1.0),
            "% beyond Combined")

# cumulative removal in the order of the figure; with electricity first both methods must agree
steps = {}
for variant in VARIANTS:
    for count in range(len(SEQUENCE) + 1):
        cuts = dict.fromkeys(SEQUENCE[:count], 1.0)
        found = [total(variant, 2050, cuts, method) for method in METHODS]
        if abs(found[0] - found[1]) > 1e-6:
            raise SystemExit("The two methods differ although electricity is free of emissions")
        steps[(variant, count)] = found[0]
        add("cumulative removal", variant, 2050, "both", "Combined" if not count else "+ " + SEQUENCE[count - 1], "",
            found[0], "Mt CO2eq left")
for variant in VARIANTS:
    for method in METHODS:
        for chosen in ((), (ELECTRICITY,), (HEAT,), (ELECTRICITY, HEAT), (ELECTRICITY, HEAT, TRANSPORT, BUILDINGS), GROUPS):
            energy = with_cuts(variant, 2050, dict.fromkeys(chosen, 1.0), method)[1]
            add("electricity output", variant, 2050, method, " + ".join(chosen) if len(chosen) < 8 else "all groups", "",
                sum(tj for flow, branch, _, tj in energy if flow == "output" and branch == ELECTRICITY) / 3600, "TWh")

with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} records to {OUTPUT}")

# ---- figure ----------------------------------------------------------------------------
COLORS = {"low demand": "#f47230", "high demand": "#257de0"}
SHOWN = 7
LABELS = ["Combined", "+ electricity", "+ heat", "+ transport", "+ buildings\nand other", "+ industry", "+ energy ind.\nown use"]
LINES = {level[2050]: f"Strategy level, all sectors: {level[2050]:.1f}",
         level[2050] - 60: f"If other sectors take 60: {level[2050] - 60:.1f}"}
fig, ax = plt.subplots(figsize=(7.2, 4.3))
fig.patch.set_facecolor(summary.SURFACE)
summary.style_axes(ax)
for k, variant in enumerate(VARIANTS):
    for i in range(SHOWN):
        value, x = steps[(variant, i)], i + (k - 0.5) * 0.4
        ax.bar(x, value, width=0.37, color=COLORS[variant], label=variant.capitalize() if i == 0 else None)
        # Keep the label off a dashed line that passes just above the bar.
        label_y = next((line + 3 for line in LINES if value < line < value + 16), value + 3)
        ax.text(x, label_y, f"{value:.1f}", ha="center", va="bottom", fontsize=7.5, color=summary.INK, zorder=5,
                bbox={"facecolor": summary.SURFACE, "edgecolor": "none", "pad": 0.6})
for value, text in LINES.items():
    ax.axhline(value, color=summary.INK, linewidth=1, linestyle="--", zorder=3)
    ax.text(6.95, value + 4, text, ha="right", va="bottom", fontsize=8, color=summary.INK, zorder=6,
            bbox={"facecolor": summary.SURFACE, "edgecolor": "none", "pad": 0.6})
ax.set_xlim(-0.55, 7.0)
ax.set_ylim(0, 330)
ax.set_xticks(range(SHOWN), LABELS, fontsize=8)
ax.set_ylabel("Mt CO$_2$eq (AR5)", color=summary.INK2, fontsize=8.5)
ax.legend(facecolor=summary.SURFACE, edgecolor="none", fontsize=8, loc="upper right", labelcolor=summary.INK2)
fig.suptitle("Energy emissions left in 2050 when groups are removed fully, one after another", x=0.02, ha="left",
             fontsize=10, color=summary.INK)
fig.text(0.02, 0.02, "Back-calculation from Combined, not a scenario. Each step adds one group to those already removed; the order is illustrative.\n"
                     "Fugitive emissions remain in the last step. Strategy level: without land use.",
         fontsize=7.5, color=summary.INK2, ha="left", va="bottom", linespacing=1.4)
fig.tight_layout(rect=(0, 0.09, 1, 1.0))
fig.savefig(FIGURE, dpi=300, facecolor=summary.SURFACE)
plt.close(fig)
print(f"Wrote {FIGURE}")
