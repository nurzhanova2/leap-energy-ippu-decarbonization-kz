"""Deterministic base-year (2024) reconciliation of the LEAP energy model.

Because LEAP 2026.5.0.1 raises an internal range-check error when its engine is
driven through COM on a multi-sub-sector demand tree (see
``scripts/build_leap_energy_model.py``), the aggregate base-year emissions are
reconciled here from the same branch plan the LEAP model is built from
(``data/processed/leap_energy_branch_plan_2024_crt2026.csv``) and compared with
the CRT 2026 cadastre (``data/processed/unfccc_energy_emissions_1990_2024_crt2026.csv``).

The arithmetic is identical to what LEAP computes per branch (verified: single
sub-sectors calculated in LEAP match these numbers exactly, e.g. Rail Diesel
62 619.912 TJ / N2O 1 790.9295 t, Residential CO2 26 212.9 kt).  GWP AR5
(CO2 1, CH4 28, N2O 265).
"""
from __future__ import annotations
import csv, os

PLAN = os.path.join("data", "processed", "leap_energy_branch_plan_2024_crt2026.csv")
CAD = os.path.join("data", "processed", "unfccc_energy_emissions_1990_2024_crt2026.csv")
GWP = {"co2": 1.0, "ch4": 28.0, "n2o": 265.0}


def _num(s):
    try:
        return float((s or "").strip())
    except (TypeError, ValueError):
        return None


def main():
    rows = list(csv.DictReader(open(PLAN, encoding="utf-8")))
    # demand combustion (IPCC 1.A excl. 1.A.1.a public electricity/heat)
    demand = 0.0
    for r in rows:
        if r["leap_tree"] == "Demand" and r["branch_type"] == "technology":
            v = float(r["value"]); fuel = r["branch_path"].split("\\")[-1]
            co2, ch4, n2o = (_num(r["co2_t_per_tj"]), _num(r["ch4_kg_per_tj"]),
                             _num(r["n2o_kg_per_tj"]))
            if co2 and fuel != "Biomass":
                demand += v * co2 / 1e3 * GWP["co2"]      # t/TJ * TJ -> t -> kt
            if ch4:
                demand += v * ch4 / 1e6 * GWP["ch4"]      # kg/TJ * TJ -> kg -> kt
            if n2o:
                demand += v * n2o / 1e6 * GWP["n2o"]
    # fugitive (IPCC 1.B) from Non Energy effect loadings
    fug = 0.0
    for r in rows:
        if r["leap_tree"] == "Non Energy":
            val = float(r["value"]); gas = r["branch_path"].split("\\")[-1]
            if r["unit"] == "Metric Tonne":
                fug += val / 1e3 * GWP["co2"]
            elif r["unit"] == "Kilogramme":
                g = GWP["ch4"] if "Methane" in gas else GWP["n2o"] if "Nitrous" in gas else GWP["co2"]
                fug += val / 1e6 * g

    cad = {r["category_code"]: r for r in csv.DictReader(open(CAD, encoding="utf-8"))
           if r["inventory_year"] == "2024"}
    gen = float(cad["1.A.1.a"]["co2_ch4_n2o_kt_co2eq_ar5"])   # modelled in Transformation
    comb_cad = float(cad["1.A"]["co2_ch4_n2o_kt_co2eq_ar5"])
    fug_cad = float(cad["1.B"]["co2_ch4_n2o_kt_co2eq_ar5"])

    print("Base year 2024 reconciliation (kt CO2-eq, AR5)")
    print("-" * 64)
    print("  Demand combustion (1.A excl 1.A.1.a) : %10.1f" % demand)
    print("  Generation 1.A.1.a (Transformation)  : %10.1f  (cadastre)" % gen)
    print("  = Fuel combustion total 1.A          : %10.1f  vs cadastre %.1f" %
          (demand + gen, comb_cad))
    print("  Fugitive 1.B                         : %10.1f  vs cadastre %.1f" %
          (fug, fug_cad))
    print("-" * 64)
    print("  Energy sector total                  : %10.1f  vs cadastre %.1f" %
          (demand + gen + fug, float(cad["1"]["co2_ch4_n2o_kt_co2eq_ar5"])))


if __name__ == "__main__":
    main()
