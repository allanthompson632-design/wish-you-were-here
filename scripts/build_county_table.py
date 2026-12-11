"""Rebuild data_clean/county_table.csv from the files in data_raw.

Spine: the Census Bureau 2025 county gazetteer (3,222 counties, Puerto Rico
included). Every other file is left-joined onto it by the five-character
county code, kept as text so that 05007 keeps its leading zero.

Joins, in the order of the Week 10 lab, then the capstone factors:
  1. Census population estimates, vintage 2024
  2. USDA ERS unemployment and median household income
  3. Zillow observed rent index (ZORI), September 2026
  4. FEMA disaster declarations, aggregated to one row per county
  5. Census CBSA delineation list, July 2023
  6. State population (many-to-one)
  7. County Health Rankings 2025: access to exercise opportunities, some
     college, and injury deaths  (new source)
  8. NOAA nClimDiv county monthly average temperature, 2015-2024  (new source)

Run from the project folder:  python scripts/build_county_table.py
"""

from pathlib import Path
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"
OUT = ROOT / "data_clean" / "county_table.csv"


def key(state, county) -> pd.Series:
    """Five-character text county code from a state part and a county part."""
    return state.astype(int).astype(str).str.zfill(2) + county.astype(int).astype(str).str.zfill(3)


def report_join(name, table, other, on="fips"):
    left_only = (~table[on].isin(other[on])).sum()
    right_only = other.loc[~other[on].isin(table[on])]
    print(f"\n[{name}] rows={len(table):,}  matched={len(table) - left_only:,}  "
          f"spine unmatched={left_only:,}  file unmatched={len(right_only):,}")
    return right_only


def benton(table, cols):
    print("  Benton County, AR:", table.loc[table.fips == "05007", cols].to_dict("records")[0])


# --- spine: the gazetteer -------------------------------------------------
with zipfile.ZipFile(RAW / "2025_Gaz_counties_national.zip") as zf:
    gaz = pd.read_csv(zf.open("2025_Gaz_counties_national.txt"), sep="|", dtype=str)
gaz.columns = gaz.columns.str.strip()
table = gaz.rename(columns={"GEOID": "fips"})[["fips", "USPS", "NAME", "ALAND_SQMI", "INTPTLAT", "INTPTLONG"]]
for c in ["ALAND_SQMI", "INTPTLAT", "INTPTLONG"]:
    table[c] = pd.to_numeric(table[c])
assert table.fips.is_unique and table.fips.str.len().eq(5).all()
print(f"Gazetteer spine: {len(table):,} counties")

# --- 1. population --------------------------------------------------------
pop = pd.read_csv(RAW / "co-est2024-alldata.csv", encoding="latin-1", dtype={"STATE": str, "COUNTY": str, "SUMLEV": str})
states = pop[pop.SUMLEV == "040"]
pop = pop[pop.SUMLEV == "050"].copy()
pop["fips"] = pop.STATE + pop.COUNTY
pop_cols = ["ESTIMATESBASE2020", "POPESTIMATE2024", "NPOPCHG2024", "BIRTHS2024", "DEATHS2024",
            "DOMESTICMIG2024", "INTERNATIONALMIG2024"]
report_join("population", table, pop)
table = table.merge(pop[["fips"] + pop_cols], on="fips", how="left")
# Capstone factor: population growth from the April 2020 base to July 2024, in percent.
table["pop_growth_2020_2024_pct"] = (table.POPESTIMATE2024 / table.ESTIMATESBASE2020 - 1) * 100
print(f"  sum POPESTIMATE2024 = {table.POPESTIMATE2024.sum():,.0f}  (expect 340,110,988)")
benton(table, ["POPESTIMATE2024", "DOMESTICMIG2024", "pop_growth_2020_2024_pct"])

# --- 2. USDA unemployment and income --------------------------------------
usda = pd.read_excel(RAW / "Unemployment2023.xlsx", sheet_name=0, header=4, dtype={"FIPS_Code": str})
usda = usda[~usda.FIPS_Code.str.endswith("000")].rename(columns={"FIPS_Code": "fips"})
usda_cols = ["Metro_2023", "Civilian_labor_force_2023", "Unemployment_rate_2023",
             "Median_Household_Income_2022", "Employed_2018", "Employed_2023"]
unmatched = report_join("USDA", table, usda)
print("  USDA rows without a county:", ", ".join(unmatched.Area_Name))
table = table.merge(usda[["fips"] + usda_cols], on="fips", how="left")
# Capstone factor: change in employed residents, 2018 to 2023, in percent.
table["job_growth_2018_2023_pct"] = (table.Employed_2023 / table.Employed_2018 - 1) * 100
benton(table, ["Unemployment_rate_2023", "Median_Household_Income_2022", "job_growth_2018_2023_pct"])

# --- 3. Zillow rent -------------------------------------------------------
zil = pd.read_csv(RAW / "zillow_zori_county.csv").copy()
zil["fips"] = key(zil.StateCodeFIPS, zil.MunicipalCodeFIPS)
assert zil.fips.is_unique
zil = zil.rename(columns={"2026-09-30": "rent_2026_09"})[["fips", "rent_2026_09"]]
unmatched = report_join("Zillow rent", table, zil)
table = table.merge(zil, on="fips", how="left")
print(f"  counties with a rent: {table.rent_2026_09.notna().sum():,}  median ${table.rent_2026_09.median():,.0f}")
benton(table, ["rent_2026_09"])

# --- 4. FEMA declarations, aggregated -------------------------------------
fema = pd.read_csv(RAW / "fema_disaster_declarations.csv")
fema = fema[fema.fipsCountyCode != 0].copy()
fema["fips"] = key(fema.fipsStateCode, fema.fipsCountyCode)
fema_agg = fema.groupby("fips").agg(
    fema_declaration_rows=("disasterNumber", "size"),
    fema_distinct_disasters=("disasterNumber", "nunique"),
    fema_latest_declaration=("declarationDate", "max"),
).reset_index()
fema_agg["fema_latest_declaration"] = fema_agg.fema_latest_declaration.str[:10]
# Capstone factor: distinct federal disasters declared for the county, leaving out
# "Biological" declarations (COVID-19 put nearly every county on that list).
# FEMA still files some declarations under county codes that have since changed;
# move those onto today's codes (a split county counts for each new piece).
OLD_TO_NEW = {
    "46113": ["46102"],           # Shannon County, SD -> Oglala Lakota County (2015)
    "02261": ["02063", "02066"],  # Valdez-Cordova, AK -> Chugach + Copper River (2019)
    "02270": ["02158"],           # Wade Hampton, AK -> Kusilvak Census Area (2015)
    "02280": ["02195", "02275"],  # Wrangell-Petersburg, AK -> Petersburg + Wrangell
    "02201": ["02198"],           # Prince of Wales-Outer Ketchikan, AK -> Prince of Wales-Hyder
    "51515": ["51019"],           # Bedford city, VA -> Bedford County (2013)
}
natural = fema[fema.incidentType != "Biological"].copy()
natural["fips"] = natural.fips.map(lambda f: OLD_TO_NEW.get(f, [f]))
natural = natural.explode("fips")
fema_agg = fema_agg.merge(
    natural.groupby("fips").disasterNumber.nunique().rename("disasters_since_2015").reset_index(),
    on="fips", how="outer")
print(f"  FEMA declaration dates: {fema.declarationDate.min()[:10]} to {fema.declarationDate.max()[:10]}")
report_join("FEMA", table, fema_agg)
table = table.merge(fema_agg, on="fips", how="left")
# A county with no declaration row had no declared disaster: count 0. Puerto Rico's
# municipios are in the FEMA file too, so they get real counts.
for c in ["fema_declaration_rows", "fema_distinct_disasters", "disasters_since_2015"]:
    table[c] = table[c].fillna(0).astype(int)
# Connecticut: FEMA uses the eight old counties, the gazetteer the nine planning
# regions, and the two do not line up, so the disaster count is left blank there.
table["disasters_since_2015"] = table.disasters_since_2015.astype("Float64")
table.loc[table.fips.str.startswith("09"), "disasters_since_2015"] = pd.NA
print(f"  disasters_since_2015: median {table.disasters_since_2015.median():.0f}, max {table.disasters_since_2015.max()}")
benton(table, ["fema_declaration_rows", "fema_distinct_disasters", "disasters_since_2015"])

# --- 5. metro area (CBSA) -------------------------------------------------
cbsa = pd.read_excel(RAW / "list1_2023.xlsx", header=2, dtype=str)
cbsa = cbsa[cbsa["FIPS County Code"].notna() & cbsa["FIPS State Code"].str.fullmatch(r"\d+", na=False)].copy()
cbsa["fips"] = cbsa["FIPS State Code"].str.zfill(2) + cbsa["FIPS County Code"].str.zfill(3)
cbsa = cbsa[["fips", "CBSA Title", "Metropolitan/Micropolitan Statistical Area", "Central/Outlying County"]]
report_join("CBSA", table, cbsa)
table = table.merge(cbsa, on="fips", how="left")
benton(table, ["CBSA Title"])

# --- 6. state population (many-to-one) ------------------------------------
st = states[["STATE", "POPESTIMATE2024"]].rename(columns={"STATE": "state_fips", "POPESTIMATE2024": "state_population"})
table["state_fips"] = table.fips.str[:2]
table = table.merge(st, on="state_fips", how="left").drop(columns="state_fips")
table["county_share_of_state"] = table.POPESTIMATE2024 / table.state_population * 100
benton(table, ["county_share_of_state"])

# --- 7. County Health Rankings: exercise access (new source) --------------
# Row 1 holds long names, row 2 the variable codes; read with the codes as headers.
chr_ = pd.read_csv(RAW / "chr_analytic_data2025_v3.csv", skiprows=[0], dtype={"fipscode": str}, low_memory=False)
chr_ = chr_[~chr_.fipscode.str.endswith("000")].rename(columns={"fipscode": "fips"}).copy()
chr_["exercise_access_pct"] = pd.to_numeric(chr_.v132_rawvalue, errors="coerce") * 100
# Some college: share of adults aged 25-44 with some education after high school.
chr_["some_college_pct"] = pd.to_numeric(chr_.v069_rawvalue, errors="coerce") * 100
# Injury deaths: deaths from injuries (homicide, suicide, crashes, overdoses, falls)
# per 100,000 residents. CHR 2025 no longer publishes a violent crime rate.
chr_["injury_deaths_per_100k"] = pd.to_numeric(chr_.v135_rawvalue, errors="coerce")
chr_ = chr_[["fips", "exercise_access_pct", "some_college_pct", "injury_deaths_per_100k"]]
unmatched = report_join("County Health Rankings", table, chr_)
if len(unmatched):
    print("  CHR rows without a county:", ", ".join(unmatched.fips))
table = table.merge(chr_, on="fips", how="left")
print(f"  counties with exercise access: {table.exercise_access_pct.notna().sum():,}")
print(f"  counties with some college: {table.some_college_pct.notna().sum():,}")
print(f"  counties with injury deaths: {table.injury_deaths_per_100k.notna().sum():,}")
benton(table, ["exercise_access_pct", "some_college_pct", "injury_deaths_per_100k"])

# --- 8. NOAA county temperatures (new source) -----------------------------
# NOAA numbers the states alphabetically (its own order, Arkansas = 03), not
# with Census FIPS codes (Arkansas = 05). Translate before building the key.
NOAA_TO_FIPS = {
    "01": "01", "02": "04", "03": "05", "04": "06", "05": "08", "06": "09", "07": "10", "08": "12",
    "09": "13", "10": "16", "11": "17", "12": "18", "13": "19", "14": "20", "15": "21", "16": "22",
    "17": "23", "18": "24", "19": "25", "20": "26", "21": "27", "22": "28", "23": "29", "24": "30",
    "25": "31", "26": "32", "27": "33", "28": "34", "29": "35", "30": "36", "31": "37", "32": "38",
    "33": "39", "34": "40", "35": "41", "36": "42", "37": "44", "38": "45", "39": "46", "40": "47",
    "41": "48", "42": "49", "43": "50", "44": "51", "45": "53", "46": "54", "47": "55", "48": "56",
    "49": "15", "50": "02",
}
MONTHS = [f"tavg_{m:02d}" for m in range(1, 13)]
noaa_file = next(RAW.glob("climdiv-tmpccy-*.txt"))
noaa = pd.read_fwf(noaa_file, widths=[2, 3, 2, 4] + [7] * 12,
                   names=["noaa_state", "county", "element", "year"] + MONTHS,
                   dtype={"noaa_state": str, "county": str, "element": str})
noaa = noaa[noaa.year.between(2015, 2024)]
assert (noaa[MONTHS] > -99).all().all(), "missing values inside 2015-2024"
noaa["fips"] = noaa.noaa_state.map(NOAA_TO_FIPS) + noaa.county
assert noaa.fips.notna().all()
normals = noaa.groupby("fips")[MONTHS].mean().round(1).reset_index()
print(f"\n  NOAA: {noaa_file.name}, {noaa.fips.nunique():,} counties x {noaa.year.nunique()} years (2015-2024)")
unmatched = report_join("NOAA temperature", table, normals)
if len(unmatched):
    print("  NOAA rows without a county:", ", ".join(unmatched.fips))
table = table.merge(normals, on="fips", how="left")
print("  spine counties without temperature, by state:",
      table.loc[table.tavg_01.isna(), "USPS"].value_counts().to_dict())
benton(table, ["tavg_01", "tavg_07"])

# --- save -----------------------------------------------------------------
assert len(table) == 3222 and table.fips.is_unique
OUT.parent.mkdir(exist_ok=True)
table.to_csv(OUT, index=False)
print(f"\nSaved {OUT.relative_to(ROOT)}: {len(table):,} rows, {table.shape[1]} columns")
blanks = table.isna().sum()
print("Blank cells per column:\n" + blanks[blanks > 0].to_string())
