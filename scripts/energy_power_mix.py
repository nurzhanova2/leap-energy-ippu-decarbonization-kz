"""Rules of the electricity mix of Official plans, Low-carbon power and Combined.

Some limits of these scenarios are physical: nuclear capacity in GW and hydro
output in TWh. Their share of generation therefore depends on demand, and it has
to be found again whenever demand changes. The functions here do that; they have
no side effects and are shared by

    build_leap_energy_scenario_parameters.py  (main calculation; the resulting
                                               shares are written year by year)
    analyze_energy_scenario_sensitivity.py, analyze_energy_gap_to_strategy.py,
    analyze_energy_supporting_checks.py, analyze_policy_coverage.py (checks).

Official plans
    gas        the official share, constant after 2029;
    hydro      the official share, constant after 2035;
    nuclear    official capacity x capacity factor, from the first year on;
    wind, sun  15% in 2030, then a straight line to what nuclear and hydro leave
               of the 50% of alternative sources in 2050, not below zero;
    coal and the small fuels take the rest.
Low-carbon power and Combined
    all shares follow the source table, except that
    nuclear    starts in the first year and does not exceed the official capacity;
    hydro      does not exceed the output of the official projection;
    hydrogen   is zero up to the first year and is back on the source path in 2040;
    the output that is missing is taken by coal before the first year and by gas
    from that year on.
"""

BASE, LAST = 2024, 2050
ALL_YEARS = range(BASE, LAST + 1)
TWH = 3600.0                                 # TJ per TWh
HOURS = 8.76                                 # thousand hours per year
MODULE = "Electricity generation"


def interpolate(series, year, default=None):
    """Straight lines between the given years; the default is the base-year value; flat after the last."""
    if year in series:
        return series[year]
    known = dict(series)
    if default is not None:
        known.setdefault(BASE, default)
    years = sorted(known)
    if year >= years[-1]:
        return known[years[-1]]
    if year <= years[0]:
        return known[years[0]]
    later = next(y for y in years if y > year)
    earlier = max(y for y in years if y <= year)
    return known[earlier] + (year - earlier) / (later - earlier) * (known[later] - known[earlier])


def generation_twh(given, ratios, demand, losses, net_imports, years=ALL_YEARS):
    """Electricity output of the plants, TWh: demand / (1 - losses) - net imports.

    given    (parameter, target, from_fuel, to_fuel) -> {year: value}, as in the scenario model;
    ratios   key of a fuel shift -> units of the new fuel per unit replaced;
    demand   (subsector path, fuel) -> TJ in the base year;
    losses   percent of supply; net_imports in TJ.
    """
    shifts = [key for key in given if key[0] == "fuel_shift"]
    needed = {key for key in demand if key[1] == "Electricity"}
    needed |= {(key[1], key[2]) for key in shifts if (key[1], key[2]) in demand}

    def value(key, year, default):
        return interpolate(given[key], year, default) if key in given else default

    result = {}
    for year in years:
        use = {}
        for path, fuel in needed:
            whole = value(("intensity_factor", path, "", ""), year, 1.0)
            use[path, fuel] = (demand[path, fuel] * value(("activity_index", path, "", ""), year, 1.0)
                               * value(("intensity_factor", f"{path}\\{fuel}", "", ""), year, whole))
        for key in shifts:
            _, path, from_fuel, to_fuel = key
            moved = use.get((path, from_fuel), 0.0) * value(key, year, 0.0)
            use[path, from_fuel] = use.get((path, from_fuel), 0.0) - moved
            use[path, to_fuel] = use.get((path, to_fuel), 0.0) + moved * ratios.get(key, 1.0)
        required = sum(tj for (_, fuel), tj in use.items() if fuel == "Electricity")
        loss = value(("losses", "Electricity", "", ""), year, losses)
        result[year] = (required / (1 - loss / 100) - net_imports) / TWH
    return result


def nuclear_limit(year, rules):
    """Output of the official nuclear capacity, TWh."""
    if year < rules["first_year"]:
        return 0.0
    if rules["nuclear_gw"] is None:          # check: no capacity limit, the source share is used
        return float("inf")
    return interpolate(rules["nuclear_gw"], year) * rules["capacity_factor"] * HOURS


def official_mix(generation, base_share, rules):
    """Shares of generation, %, of the processes that official documents set."""
    first, hydro = rules["first_year"], rules["official_hydro"]
    nuclear = {y: 100 * nuclear_limit(y, rules) / generation[y] for y in ALL_YEARS}
    variable = base_share["Wind"] + base_share["Solar"]
    rest_2050 = max(0.0, rules["official_alternative"] - hydro - nuclear[LAST])
    path = {BASE: variable, 2030: rules["official_res_2030"], LAST: rest_2050}
    mix = {"Natural gas": {y: interpolate({BASE: base_share["Natural gas"], 2029: rules["official_gas"]}, y) for y in ALL_YEARS},
           "Hydro": {y: interpolate({BASE: base_share["Hydro"], first: hydro}, y) for y in ALL_YEARS},
           "Nuclear": nuclear}
    for name in ("Wind", "Solar"):
        mix[name] = {y: interpolate(path, y) * base_share[name] / variable for y in ALL_YEARS}
    return mix


def low_carbon_mix(generation, base_share, source, rules):
    """Shares of generation, %, on the source path with the physical limits.

    source   process -> {2030, 2040, 2050: share}, %.
    The years are those of generation. Returns the shares and the missing output by process (TWh).
    """
    def on_path(name, year):
        return interpolate({BASE: base_share.get(name, 0.0), **source[name]}, year)

    first = rules["first_year"]
    mix = {name: {} for name in source}
    missing = {name: {} for name in ("Nuclear", "Hydro", "Hydrogen")}
    for y in generation:
        path = {name: on_path(name, y) for name in source}
        percent = 100 / generation[y]
        actual = dict(path)
        actual["Nuclear"] = min(path["Nuclear"], nuclear_limit(y, rules) * percent)
        if rules["hydro_twh"] is not None:
            actual["Hydro"] = min(path["Hydro"], interpolate(rules["hydro_twh"], y) * percent)
        if rules["hydrogen_full_from"] is not None and y < rules["hydrogen_full_from"]:
            end = rules["hydrogen_full_from"]
            actual["Hydrogen"] = (0.0 if y <= first else
                                  min(path["Hydrogen"], on_path("Hydrogen", end) * (y - first) / (end - first)))
        lost = {name: path[name] - actual[name] for name in missing}
        gas = rules["gas_fill_before"] if y < first else rules["gas_fill_after"]
        actual["Natural gas"] += gas * sum(lost.values())
        actual["Coal"] += (1 - gas) * sum(lost.values())
        for name in source:
            mix[name][y] = actual[name]
        for name in missing:
            missing[name][y] = lost[name] / percent
    return mix, missing
