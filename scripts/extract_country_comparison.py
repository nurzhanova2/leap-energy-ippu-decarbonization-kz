"""Extract cross-country comparison indicators into a long-form CSV.

Reads the unmodified downloads kept under data/raw/comparison/:
  owid_co2/owid-co2-data.csv        Our World in Data, CO2 and GHG dataset
  owid_energy/owid-energy-data.csv  Our World in Data, Energy dataset
  ember/release_generation_yearly_global.csv  Ember, yearly electricity data

and writes the rows of Kazakhstan, the comparison countries and World for
1990 onwards. Values, definitions and units are those of the datasets; units
of the OWID columns are read from the codebooks that sit next to the data.
The same quantity can appear in more than one dataset (for example the coal
share of electricity in OWID Energy and in Ember); both are kept, and the
column "source_dataset" tells them apart. Nothing is harmonised or filled:
an empty cell in a dataset produces no record.

The only computed records are simple shares of two columns of the same
dataset in the same year. Their "source_dataset" ends in "(derived)" and
"source_column" gives the formula.

The iso3 code "WLD" for World is set here; the datasets leave it empty.
"""

import csv
from pathlib import Path


SOURCE_DIR = Path("data/raw/comparison")
OUTPUT = Path("data/processed/country_comparison_indicators.csv")
FIRST_YEAR = 1990

COUNTRIES = {
    "Kazakhstan": "KAZ",
    "Poland": "POL",
    "South Africa": "ZAF",
    "Russia": "RUS",
    "Azerbaijan": "AZE",
    "Uzbekistan": "UZB",
    "Kyrgyzstan": "KGZ",
    "World": "WLD",
}

OWID_CO2 = ("OWID CO2 and GHG", "owid_co2/owid-co2-data.csv", "owid_co2/owid-co2-codebook.csv")
OWID_CO2_COLUMNS = [
    "population", "gdp",
    "co2", "co2_per_capita", "co2_per_gdp", "co2_per_unit_energy", "consumption_co2",
    "coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2",
    "total_ghg", "total_ghg_excluding_lucf", "ghg_per_capita", "ghg_excluding_lucf_per_capita",
    "methane", "methane_per_capita", "nitrous_oxide",
    "primary_energy_consumption", "energy_per_capita", "energy_per_gdp",
]

OWID_ENERGY = ("OWID Energy", "owid_energy/owid-energy-data.csv", "owid_energy/owid-energy-codebook.csv")
FUELS = ["coal", "oil", "gas", "nuclear", "hydro", "wind", "solar", "renewables", "fossil", "low_carbon"]
OWID_ENERGY_COLUMNS = (
    ["population", "gdp", "primary_energy_consumption", "energy_per_capita", "energy_per_gdp"]
    + [f"{fuel}_consumption" for fuel in FUELS if fuel != "fossil"] + ["fossil_fuel_consumption"]
    + [f"{fuel}_share_energy" for fuel in FUELS]
    + ["electricity_generation", "electricity_demand", "per_capita_electricity", "net_elec_imports"]
    + [f"{fuel}_electricity" for fuel in FUELS]
    + [f"{fuel}_share_elec" for fuel in FUELS]
    + ["carbon_intensity_elec", "greenhouse_gas_emissions"]
)

EMBER = ("Ember yearly electricity", "ember/release_generation_yearly_global.csv")
EMBER_MEASURES = {
    "Generation (TWh)": ("electricity_generation", "TWh"),
    "Share of generation (%)": ("share_of_generation", "%"),
    "Capacity (GW)": ("capacity", "GW"),
    "Emissions (MtCO2e)": ("power_emissions", "MtCO2e"),
    "Emissions intensity (gCO2e/kWh)": ("emissions_intensity", "gCO2e/kWh"),
}

# (indicator, numerator column, denominator column) within one dataset
DERIVED = [
    (OWID_CO2, "coal_share_of_co2", "coal_co2", "co2"),
    (OWID_CO2, "methane_share_of_total_ghg", "methane", "total_ghg"),
]


def number(cell):
    return float(cell) if cell not in (None, "") else None


def read_csv(relative):
    with (SOURCE_DIR / relative).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def record(country, indicator, unit, year, value, dataset, column, relative):
    return {
        "country": country,
        "iso3": COUNTRIES[country],
        "indicator": indicator,
        "unit": unit,
        "year": year,
        "value": value,
        "source_dataset": dataset,
        "source_column": column,
        "source_file": relative,
    }


def owid_records(source, columns):
    dataset, data_file, codebook_file = source
    units = {row["column"]: row["unit"] for row in read_csv(codebook_file)}
    records = []
    for row in read_csv(data_file):
        country, year = row["country"], int(row["year"])
        if country not in COUNTRIES or year < FIRST_YEAR:
            continue
        for column in columns:
            value = number(row[column])
            if value is not None:
                records.append(record(country, column, units[column], year, value, dataset, column, data_file))
        for derived_source, indicator, top, bottom in DERIVED:
            if derived_source is source and number(row[top]) is not None and number(row[bottom]):
                share = round(100 * number(row[top]) / number(row[bottom]), 3)
                records.append(record(country, indicator, "%", year, share, f"{dataset} (derived)",
                                      f"100 * {top} / {bottom}", data_file))
    return records


def ember_records():
    dataset, data_file = EMBER
    records = []
    for row in read_csv(data_file):
        country, year = row["Area"], int(row["Year"])
        if country not in COUNTRIES or year < FIRST_YEAR:
            continue
        source_name = row["Electricity source"].lower().replace(",", "").replace(" ", "_")
        for column, (measure, unit) in EMBER_MEASURES.items():
            value = number(row[column])
            if value is not None:
                records.append(record(country, f"{measure}_{source_name}", unit, year, value, dataset,
                                      f"{column} | Electricity source = {row['Electricity source']}", data_file))
    return records


records = owid_records(OWID_CO2, OWID_CO2_COLUMNS) + owid_records(OWID_ENERGY, OWID_ENERGY_COLUMNS) + ember_records()
order = list(COUNTRIES)
records.sort(key=lambda r: (r["source_dataset"], r["indicator"], order.index(r["country"]), r["year"]))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

years = [r["year"] for r in records]
indicators = {(r["source_dataset"], r["indicator"]) for r in records}
print(f"Wrote {len(records)} records, {len(indicators)} indicators, {len(COUNTRIES)} areas, "
      f"{min(years)}-{max(years)} to {OUTPUT}")
