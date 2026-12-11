"""Check data_clean/county_table.csv against independent copies of the same data.

Each check gets the numbers a second way, from the agency itself, and compares
them with the website's table:

  1. Median income        Census SAIPE 2022 file (est22all.xls), every county, joined by code
  2. Population, growth   Census co-est2024-pop.xlsx, every county, joined by NAME (not by code),
                          so it also tests that the code joins attached the right county
  3. Job outlook          BLS LAUS API, a sample of 25 counties (current BLS figures)
  4. Comfortable weather  NOAA Climate at a Glance API, the same 25 counties, every month;
                          NOAA looks counties up by state letters, so this also tests the
                          NOAA-to-Census state code translation
  5. Disaster risk        OpenFEMA API, the same 25 counties
  6. Every code join      the county name each source file gives for a code must be the
                          county the gazetteer gives for that code (Zillow, CHR, USDA)

Files 1 and 2 go in data_raw/verify/ (see data_raw/SOURCES.md); the APIs need no key.
Run from the project folder:  python scripts/check_against_other_sources.py
"""

import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data_raw"
t = pd.read_csv(ROOT / "data_clean" / "county_table.csv", dtype={"fips": str})
site = t.set_index("fips")
SAMPLE = ["05007", "06037", "17031", "48201", "04013", "51107", "51685", "54047", "46102", "02158",
          "15003", "12086", "27137", "32003", "48007", "37129", "39041", "48301", "02020", "05143",
          "51036", "21207", "06013", "12029", "13085"]


def norm(x):
    """County name without accents, 'County'/'Parish'/... words, or punctuation."""
    x = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"\(.*?\)|/town", "", x)
    x = re.sub(r"\bsaint\b", "st", x)
    x = re.sub(r"\b(county|parish|borough|city and borough|census area|municipality|planning region|city)\b", "", x)
    return re.sub(r"[^a-z]", "", x)


def get_json(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"Content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))


# --- 1. median income vs SAIPE --------------------------------------------
s = pd.read_excel(RAW / "verify" / "est22all.xls", header=3, dtype=str)
state_names = s[s["County FIPS Code"] == "000"].set_index("Postal Code")["Name"].to_dict()
s = s[s["County FIPS Code"] != "000"]
saipe = pd.Series(pd.to_numeric(s["Median Household Income"], errors="coerce").values,
                  index=s["State FIPS Code"] + s["County FIPS Code"])
both = site.Median_Household_Income_2022.dropna().index.intersection(saipe.dropna().index)
diff = (site.loc[both, "Median_Household_Income_2022"] != saipe[both]).sum()
print(f"1. Median income: {len(both):,} counties compared with SAIPE, {len(both) - diff:,} identical, {diff} different")

# --- 2. population by name ------------------------------------------------
p = pd.read_excel(RAW / "verify" / "co-est2024-pop.xlsx", header=None, skiprows=5, dtype=str)
p = p[p[0].fillna("").str.startswith(".")]


def full(name):
    """The full name, accents removed, so that 'Baltimore city' and 'Baltimore County' stay apart."""
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().strip()


pop = pd.DataFrame({"key": p[0].str[1:].map(full), "base": pd.to_numeric(p[1]).values,
                    "pop24": pd.to_numeric(p[6]).values})
assert pop.key.is_unique
us = t[t.USPS != "PR"].assign(key=lambda d: (d.NAME + ", " + d.USPS.map(state_names)).map(full))
m = us.merge(pop, on="key", how="left")
same = ((m.POPESTIMATE2024 == m.pop24) & (m.ESTIMATESBASE2020 == m.base)).sum()
growth_gap = ((m.pop24 / m.base - 1) * 100 - m.pop_growth_2020_2024_pct).abs().max()
print(f"2. Population: {m.pop24.notna().sum():,} of {len(us):,} counties matched by name, "
      f"{same:,} identical (2020 base and 2024); largest growth gap {growth_gap:.6f} points")

# --- 3. employment vs BLS (current figures) -------------------------------
r = get_json("https://api.bls.gov/publicAPI/v1/timeseries/data/", json.dumps(
    {"seriesid": [f"LAUCN{f}0000000005" for f in SAMPLE], "startyear": "2018", "endyear": "2023"}).encode())
rows = []
for series in r["Results"]["series"]:
    d = pd.DataFrame(series["data"])
    d = d[d.period.str.match(r"M(0[1-9]|1[0-2])")].assign(value=lambda x: pd.to_numeric(x.value))
    e18, e23 = d[d.year == "2018"].value.mean(), d[d.year == "2023"].value.mean()
    f = series["seriesID"][5:10]
    rows.append((f, site.loc[f, "job_growth_2018_2023_pct"], (e23 / e18 - 1) * 100))
jobs = pd.DataFrame(rows, columns=["fips", "site", "bls_now"])
gap = (jobs.site - jobs.bls_now).abs()
print(f"3. Job outlook vs current BLS: median gap {gap.median():.1f} points, largest {gap.max():.1f} "
      f"({site.loc[jobs.fips[gap.idxmax()], 'NAME']}). BLS revises county estimates every year, so "
      "today's figures differ from the January 2025 USDA file the site cites.")

# --- 4. weather vs NOAA Climate at a Glance -------------------------------
worst = 0.0
for f in SAMPLE:
    row = site.loc[f]
    url = ("https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/county/time-series/"
           f"{row.USPS}-{f[2:]}/tavg/1/0/2015-2024/data.json")
    data = get_json(url)
    assert norm(data["description"]["title"].split(",")[0]) == norm(row.NAME), (f, data["description"]["title"])
    vals = pd.Series({k: v["value"] for k, v in data["data"].items()}, dtype=float)
    for mth in range(1, 13):
        noaa = vals[[f"{y}{mth:02d}" for y in range(2015, 2025)]].mean()
        worst = max(worst, abs(noaa - row[f"tavg_{mth:02d}"]))
    time.sleep(0.2)
print(f"4. Weather: {len(SAMPLE)} counties x 12 months, NOAA names the same county every time; "
      f"largest gap {worst:.2f} °F (rounding)")

# --- 5. disasters vs OpenFEMA ---------------------------------------------
OLD = {"46102": ["46113"], "02158": ["02270"]}
ok = 0
for f in SAMPLE:
    nums = set()
    for code in [f] + OLD.get(f, []):
        flt = (f"fipsStateCode eq '{code[:2]}' and fipsCountyCode eq '{code[2:]}' and incidentType ne 'Biological' "
               "and declarationDate ge '2015-01-01T00:00:00.000Z' and declarationDate le '2026-10-26T00:00:00.000Z'")
        url = ("https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries?"
               + urllib.parse.urlencode({"$filter": flt, "$select": "disasterNumber", "$top": "1000"}))
        nums |= {d["disasterNumber"] for d in get_json(url)["DisasterDeclarationsSummaries"]}
    ok += site.loc[f, "disasters_since_2015"] == len(nums)
print(f"5. Disasters: {ok} of {len(SAMPLE)} counties match FEMA's live database (to the course snapshot date)")

# --- 6. county names behind every code join -------------------------------
z = pd.read_csv(RAW / "zillow_zori_county.csv")
z["fips"] = z.StateCodeFIPS.astype(int).astype(str).str.zfill(2) + z.MunicipalCodeFIPS.astype(int).astype(str).str.zfill(3)
c = pd.read_csv(RAW / "chr_analytic_data2025_v3.csv", skiprows=[0], dtype=str, low_memory=False)
c = c[c.countycode != "000"].rename(columns={"fipscode": "fips", "county": "name", "state": "st"})
u = pd.read_excel(RAW / "Unemployment2023.xlsx", sheet_name=0, header=4, dtype={"FIPS_Code": str})
u = u[~u.FIPS_Code.str.endswith("000")].rename(columns={"FIPS_Code": "fips", "State": "st"})
u["name"] = u.Area_Name.str.replace(r",\s*[A-Z]{2}$", "", regex=True)
for label, df, name, st_col in [("Zillow", z, "RegionName", "State"), ("CHR", c, "name", "st"), ("USDA", u, "name", "st")]:
    df = df[df.fips.isin(site.index)]
    bad = (df[name].map(norm) != df.fips.map(site.NAME).map(norm)) | (df[st_col] != df.fips.map(site.USPS))
    print(f"6. {label}: {len(df):,} joined rows, {len(df) - bad.sum():,} name the same county, {bad.sum()} do not")
