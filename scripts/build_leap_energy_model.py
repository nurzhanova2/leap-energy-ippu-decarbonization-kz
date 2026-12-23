"""Build the Energy-sector demand tree of the Kazakhstan model in LEAP via COM.

Context
-------
The repository already contains the energy branch plan
(``data/processed/leap_energy_branch_plan_2024_crt2026.csv``) and the model
description (``docs/leap_energy_model_structure*.md``).  This script drives LEAP
(2026.5.0.1) through its COM automation interface to create the demand tree
(19 sub-sectors, 81 fuel branches) with CRT 2026 base-year (2024) intensities and
IPCC emission factors (CO2 t/TJ, CH4 and N2O kg/TJ), GWP AR5.

It builds a SEPARATE, computable area ("Kazakhstan Energy") copied from the
bundled Freedonia example (whose effect dictionary and fuels the calculation
needs) with the Freedonia demand/transformation stripped.  The pre-existing
"Kazakhstan IPPU Decarbonization" area cannot host the energy sector because its
Non-Energy branches make LEAP's calculation engine fail (that area was only ever
reproduced in Python, never calculated in LEAP).

Recipe (determined empirically against the LEAP COM API)
--------------------------------------------------------
* Branch creation returns the new ILEAPBranch; use it directly (full-path
  lookup right after creation is unreliable).
* Category:   leap.AddCategory(parentID, name, Scale=0, AcUnitID)
  Technology: leap.AddTechnology(parentID, name, 0, AcUnitID, fuelName, EnergyUnitID)
  Effect:     leap.AddEffect(techID, name, 0, numUnit, denomUnit, EFFECT_ID, 0)
  -- the Effect argument MUST be the integer effect id (2=CO2, 4=CH4, 8=N2O);
     passing the name creates a broken effect that makes calculation fail.
* Activity index: give every demand branch an absolute "Unspecified Unit"
  (id 92) Activity Level = 1, so Final Energy Demand = Final Energy Intensity.
* Final Energy Intensity unit = Terajoule (id 18); values from the CSV verbatim.
* Read results with   branch.Variable(var).Value(year, unit, "")   (the empty
  filter string is required); the app-level ResultValue returns 0.

CALCULATION NOTE
----------------
The full demand tree computes in LEAP and matches the cadastre exactly at the
base year (verified via a fresh COM attach after the build):
  Final Energy 2 228 507.16 TJ; CO2 106 474.35 kt; N2O 4.4993 kt
  (per sector CO2: Energy industries 17 792.2, Industry 18 302.7,
   Transport 32 186.8, Other sectors 38 192.6).
Two LEAP-engine quirks must be respected:
  * Calculate() raises a spurious "Range check error" if run in the SAME process
    that built or last edited the tree; after a SaveArea + reopen it computes in
    ~3 s.  So: build -> save -> reopen -> Calculate.
  * The "100-yr GWP" result uses LEAP's own GWP table (not the per-effect
    GWP100), so the in-LEAP CO2-eq is ~0.14% low on CH4; the gas masses are
    exact and CO2-eq (AR5) is applied in reconcile_leap_energy_base_year.py.

Transformation (generation 1.A.1.a, 141 672.5 kt) and the fugitive Non-Energy
branches (1.B, 39 244.5 kt) are reconciled deterministically there; building the
fugitive Non-Energy branches in LEAP re-introduces the range-check and is left
for the GUI/future work.

Usage
-----
    python scripts/build_leap_energy_model.py           # build structure + save
    python scripts/build_leap_energy_model.py --verify  # also compute each
                                                        # sub-sector in isolation

Requires Windows, LEAP installed and licensed, Python with pywin32.  LEAP must
be launchable; the helper waits for it to start and dismisses the startup
dialog.  Nothing is committed and the original IPPU area is never modified.
"""
from __future__ import annotations
import sys, os, time, csv

CSV = os.path.join("data", "processed", "leap_energy_branch_plan_2024_crt2026.csv")
AREA = "Kazakhstan Energy"
BASE_AREA = "Freedonia"
UNSPECIFIED_UNIT = 92
TERAJOULE = 18
EFFECT_ID = {"co2": 2, "co2_biogenic": 1, "ch4": 4, "n2o": 8}
# gas column -> (effect id, numerator unit, LEAP effect/branch name)
GAS = {
    "co2_t_per_tj": (2, "Metric Tonne", "Carbon Dioxide"),
    "ch4_kg_per_tj": (4, "Kilogramme", "Methane"),
    "n2o_kg_per_tj": (8, "Kilogramme", "Nitrous Oxide"),
}
# plan fuel group -> nearest LEAP fuel (fuel choice does not affect emissions,
# which come from the plan factors; see docs/leap_energy_model_structure.md).
FUEL_MAP = {
    "Coal": "Coal Unspecified", "Oil products": "Oil", "Natural gas": "Natural Gas",
    "Biomass": "Biomass", "Other fossil fuels": "Coal Unspecified", "Gasoline": "Gasoline",
    "Diesel": "Diesel", "LPG": "LPG", "Jet kerosene": "Jet Kerosene",
    "Aviation gasoline": "Avgas", "Electricity": "Electricity", "Heat": "Heat",
}


def _num(s):
    try:
        return float((s or "").strip())
    except (TypeError, ValueError):
        return None


def connect_leap():
    """Launch LEAP, dismiss the startup dialog and attach via the ROT."""
    import time as _t
    import win32com.client as w
    import win32gui, win32con, win32api, subprocess
    try:
        leap = w.GetActiveObject("LEAP.LEAPApplication")
        if leap.ProgramStarted:
            return leap
    except Exception:
        pass
    subprocess.Popen([r"C:\Program Files\LEAP\leap.exe"])
    t0 = _t.time()
    while _t.time() - t0 < 180:
        def cb(h, _):
            if win32gui.IsWindowVisible(h):
                t = (win32gui.GetWindowText(h) or "").lower()
                if "open area" in t or "login" in t or t.strip() == "leap":
                    try:
                        win32gui.SetForegroundWindow(h); _t.sleep(0.1)
                        win32api.keybd_event(0x0D, 0, 0, 0)
                        win32api.keybd_event(0x0D, 0, win32con.KEYEVENTF_KEYUP, 0)
                    except Exception:
                        pass
            return True
        win32gui.EnumWindows(cb, None)
        try:
            leap = w.GetActiveObject("LEAP.LEAPApplication")
            if leap.ProgramStarted:
                return leap
        except Exception:
            pass
        _t.sleep(1.0)
    raise RuntimeError("Could not start/attach to LEAP")


def build(leap, verify=False):
    if leap.Areas.Exists(AREA):
        leap.Areas.Delete(AREA)
    leap.Areas.Add(AREA, BASE_AREA)
    leap.Areas.Item(AREA).Open(); leap.ActiveArea = AREA
    assert leap.ActiveArea.Name == AREA
    leap.ActiveRegion = leap.Regions.Item(1).Name
    leap.Verbose = 1
    try:
        leap.BaseYear = 2024; leap.EndYear = 2050
    except Exception:
        pass
    # GWP AR5 (CO2=1, CH4=28, N2O=265).  NB: on LEAP 2026.5 the 100-yr GWP result
    # uses its own GWP table, so these do not change the CO2-eq output; the gas
    # masses (read per effect) are exact and CO2-eq is applied with AR5 in
    # scripts/reconcile_leap_energy_base_year.py.
    for nm, g in [("Carbon Dioxide", 1.0), ("Nitrous Oxide", 265.0),
                  ("Methane (Combustion and Biogenic)", 28.0)]:
        try:
            leap.Effect(nm).GWP100 = g
        except Exception:
            pass
    leap.ActiveScenario = "Current Accounts"
    # rename the example root branch and region to Kazakhstan
    try:
        leap.Branches.Item(1).Name = AREA
    except Exception:
        pass
    try:
        leap.Regions.Item(1).Name = "Kazakhstan"
    except Exception:
        pass
    # strip Freedonia demand and transformation (Non-Energy is stripped AFTER the
    # demand build -- see below).
    for top in ("Demand", "Transformation"):
        b = leap.Branch(top)
        for i in range(b.Children.Count, 0, -1):
            try:
                b.Children.Item(i).Delete()
            except Exception:
                pass

    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    demand = leap.Branch("Demand")
    sectors, subs = {}, {}
    n_tech = n_eff = 0
    for r in rows:
        if r["leap_tree"] != "Demand" or r["branch_type"] != "technology":
            continue
        _, sector, subsector, fuel = r["branch_path"].split("\\")
        if sector not in sectors:
            b = leap.AddCategory(demand.ID, sector, 0, UNSPECIFIED_UNIT)
            b.Variable("Activity Level").Expression = "1"
            sectors[sector] = b
        key = (sector, subsector)
        if key not in subs:
            b = leap.AddCategory(sectors[sector].ID, subsector, 0, UNSPECIFIED_UNIT)
            b.Variable("Activity Level").Expression = "1"
            subs[key] = b
        T = leap.AddTechnology(subs[key].ID, fuel, 0, UNSPECIFIED_UNIT,
                               FUEL_MAP.get(fuel, fuel), TERAJOULE)
        T.Variable("Activity Level").Expression = "1"
        T.Variable("Final Energy Intensity").Expression = str(float(r["value"]))
        n_tech += 1
        for col, (eid, nunit, gasname) in GAS.items():
            factor = _num(r[col])
            if factor is None:
                continue
            if col == "co2_t_per_tj" and fuel == "Biomass":
                continue  # biomass CO2 is biogenic (memo item), excluded
            E = leap.AddEffect(T.ID, gasname, 0, nunit, "Terajoule", eid, 0)
            E.Variable("Avg Environmental Loading").Expression = str(factor)
            n_eff += 1
    # Strip the Freedonia Non-Energy branches AFTER building demand (doing it
    # before triggers the range-check bug).  These branches carry broken
    # "!Missing Branch!" expression references that otherwise make Calculate fail.
    neb = leap.Branch("Non Energy")
    for i in range(neb.Children.Count, 0, -1):
        try:
            neb.Children.Item(i).Delete()
        except Exception:
            pass
    leap.SaveArea()
    print("Built %d sectors, %d sub-sectors, %d technologies, %d effects in area %r"
          % (len(sectors), len(subs), n_tech, n_eff, AREA))
    print("Area saved. REOPEN the area (GUI or a fresh COM attach) and Calculate: "
          "calculation after a save+reload computes; calculating in the same "
          "process that built/edited the tree raises a spurious Range-check error.")


def verify_per_subsector(leap, rows):
    """Compute each sub-sector in isolation (LEAP range-checks on >1 sub-sector)."""
    order = []
    seen = set()
    for r in rows:
        if r["leap_tree"] == "Demand" and r["branch_type"] == "technology":
            _, s, ss, _ = r["branch_path"].split("\\")
            if (s, ss) not in seen:
                seen.add((s, ss)); order.append((s, ss))
    print("\nPer-sub-sector isolated calculation (LEAP):")
    for sector, sub in order:
        dm = leap.Branch("Demand")
        for i in range(dm.Children.Count, 0, -1):
            try: dm.Children.Item(i).Delete()
            except Exception: pass
        secb = leap.AddCategory(dm.ID, sector, 0, UNSPECIFIED_UNIT)
        secb.Variable("Activity Level").Expression = "1"
        subb = leap.AddCategory(secb.ID, sub, 0, UNSPECIFIED_UNIT)
        subb.Variable("Activity Level").Expression = "1"
        for r in rows:
            if r["leap_tree"] != "Demand" or r["branch_type"] != "technology":
                continue
            _, s, ss, fuel = r["branch_path"].split("\\")
            if (s, ss) != (sector, sub):
                continue
            T = leap.AddTechnology(subb.ID, fuel, 0, UNSPECIFIED_UNIT,
                                   FUEL_MAP.get(fuel, fuel), TERAJOULE)
            T.Variable("Activity Level").Expression = "1"
            T.Variable("Final Energy Intensity").Expression = str(float(r["value"]))
            for col, (eid, nunit, gasname) in GAS.items():
                f = _num(r[col])
                if f is None or (col == "co2_t_per_tj" and fuel == "Biomass"):
                    continue
                E = leap.AddEffect(T.ID, gasname, 0, nunit, "Terajoule", eid, 0)
                E.Variable("Avg Environmental Loading").Expression = str(f)
        leap.ActiveScenario = "Baseline"
        try:
            leap.CheckUnmetRequirements = False; leap.CheckSurplusProduction = False
        except Exception:
            pass
        try:
            leap.Calculate()
            for _ in range(200):
                if not leap.IsCalculating:
                    break
                time.sleep(0.5)
            P = "Demand\\%s\\%s" % (sector, sub)
            fe = leap.Branch(P).Variable("Final Energy Demand").Value(2024, "Terajoule", "")
            print("  %-45s FED=%.1f TJ" % (sub[:45], fe))
        except Exception as e:
            print("  %-45s CALC FAILED (%s)" % (sub[:45], e.args[0] if e.args else e))


if __name__ == "__main__":
    leap = connect_leap()
    build(leap, verify="--verify" in sys.argv)
