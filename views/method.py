"""Page 3: How this works."""

import pandas as pd
import streamlit as st

from lib.data import load_table
from lib.factors import BY_KEY, FACTORS, KEYS
from lib.scoring import rank_counties
from lib.theme import poster
from lib.weather import DEFAULT_RANGE, MONTHS, with_weather
from lib.weights import EQUAL_WEIGHTS, SLIDER_DEFAULT, SLIDER_MAX, SLIDER_MIN

trip = st.session_state.get("trip")
temp_range = trip["temp_range"] if trip else DEFAULT_RANGE
table = with_weather(load_table(), temp_range)
poster("The fine print", "HOW THIS WORKS", "The data, your choices, the dials, the math, and the caveats.")

n_all = len(table)
n_rent = table.rent_2026_09.notna().sum()
n_full = table[[f["column"] for f in FACTORS]].notna().all(axis=1).sum()
NUM_WORD = {6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}.get(len(FACTORS), str(len(FACTORS)))
lower = [BY_KEY[k]["label"].lower() for k in KEYS if not BY_KEY[k]["higher_is_better"]]
LOWER_TEXT = ", ".join(lower[:-1]) + ", and " + lower[-1] if len(lower) > 1 else lower[0]

# ------------------------------------------------------------------ data
st.markdown("## 1. The data")
st.write(
    f"The website starts from the US Census Bureau's 2025 county gazetteer, the official list of "
    f"{n_all:,} counties and county equivalents (Puerto Rico's 78 municipios included). Every other "
    "source is joined onto that list by the five-digit county code (FIPS), stored as text so that a "
    "code such as 05007 keeps its leading zero. The same table also carries unemployment and "
    "metro areas, which the site keeps for context but does not score."
)
st.markdown(f"### The {NUM_WORD} factors")
cols = st.columns(2)
for i, f in enumerate(FACTORS):
    n_have = table[MONTHS[0]].notna().sum() if f["key"] == "weather" else table[f["column"]].notna().sum()
    with cols[i % 2]:
        st.markdown(
            f'<div class="postcard" style="margin-bottom:1rem;">'
            f'<h3>{f["label"]}</h3>'
            f'<div>{f["what"]}</div>'
            f'<div style="margin-top:0.5rem;"><b>Unit:</b> {f["unit"]}</div>'
            f'<div><b>Better when:</b> {"higher" if f["higher_is_better"] else "lower"}</div>'
            f'<div><b>Source:</b> {f["source"]}</div>'
            f'<div><b>Date:</b> {f["date"]}</div>'
            f'<div><b>Counties with a value:</b> {n_have:,} of {n_all:,}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
st.markdown(
    f"""
Rent, job outlook, median income, population growth, and disaster risk come from the class county
table. Four factors come from sources downloaded on top of it, each joined by the five-digit county
code:

- **Fitness access**, **Education**, and **Safety** come from the County Health Rankings 2025
  analytic file ({table.exercise_access_pct.notna().sum():,}, {table.some_college_pct.notna().sum():,},
  and {table.injury_deaths_per_100k.notna().sum():,} counties matched). CHR's 2025 file no longer
  publishes a violent crime rate (the FBI's switch to a new crime reporting system left too many
  county gaps), so Safety uses its injury death rate instead.
- **Comfortable weather** comes from NOAA's nClimDiv county temperature file
  ({table[MONTHS[0]].notna().sum():,} counties matched). NOAA numbers the states in its own
  alphabetical order (Arkansas is 03) rather than by Census code (Arkansas is 05), so each NOAA state
  number is translated to the Census code before the join. For every county the site keeps the
  average temperature of each calendar month over 2015–2024. A month counts as comfortable when that
  average falls inside your range ({temp_range[0]}°F to {temp_range[1]}°F right now, ends included).

**Disaster risk** counts FEMA declarations from the class file. FEMA still files some declarations
under county codes that have since changed (for example Shannon County, South Dakota, now Oglala
Lakota County), so those are moved onto today's codes before counting.
"""
)

# ------------------------------------------------------------------ weights
st.markdown("## 2. From your choices to the weights")
st.markdown(
    f"""
**Step 1 picks the factors.** The *Plan your trip* page asks "What matters to you?" and lists all {NUM_WORD}
factors with a tick box each. Only ticked factors count; an unticked factor gets a weight of 0.

**Step 2, the sliders, set the weights.** Each ticked factor gets a slider from {SLIDER_MIN}
(does not matter) to {SLIDER_MAX} (matters most), starting at {SLIDER_DEFAULT}. A factor's **weight**
is its slider value divided by the sum of all the slider values, times 100, so the weights always add
to 100%. A factor at 0 does not count. The comfortable-weather card also has a temperature range,
starting at {DEFAULT_RANGE[0]}°F to {DEFAULT_RANGE[1]}°F. The page shows each slider value, the total,
and the resulting weight.
"""
)

saved = st.session_state.get("saved_sliders")
if trip and saved and sum(saved.values()) > 0:
    total = sum(saved.values())
    st.write("With your current choices and sliders:")
    st.dataframe(pd.DataFrame([{
        "Factor": BY_KEY[k]["label"],
        "Slider (0–10)": str(saved.get(k, 0)) if k in trip["chosen"] else "not used",
        "Weight (%)": round(saved.get(k, 0) / total * 100, 1),
    } for k in KEYS]), hide_index=True)

# ------------------------------------------------------------------ score
st.markdown("## 3. The fit score")
st.markdown(
    f"""
1. **Which counties are ranked.** A county is ranked if it has a value for every factor with a weight
   above 0. A factor with weight 0 is left out, along with its blanks.
2. **Percentile score per factor.** Among the ranked counties, each factor is turned into a score from
   0 to 100: the best county scores 100 and the worst 0, following the factor's direction (the lowest
   value is best for {LOWER_TEXT}; the highest is best for the others). With *n* ranked counties, a
   county whose rank from worst to best is *r* scores (*r* − 1) / (*n* − 1) × 100. Counties tied on a
   value share the average rank, which matters most for comfortable weather, a whole number of months.
3. **Fit score.** The weighted average of the percentile scores:
   fit = Σ (weight of factor ÷ 100) × percentile score of factor. It runs from 0 to 100.
"""
)
weights = st.session_state.get("weights", EQUAL_WEIGHTS)
ranked = rank_counties(table, weights)
top = ranked.iloc[0]
label = ("your weights" if "weights" in st.session_state
         else f"equal weights ({100 / len(KEYS):.1f}% each) and a {temp_range[0]}–{temp_range[1]}°F range")
parts = " + ".join(f"{weights[k] / 100:.3f} × {top[f'score_{k}']:.1f}" for k in KEYS if weights[k] > 0)
st.write(f"**A worked example** with {label}: the top county, {top.place}, scores")
st.code(f"{parts} = {top.fit_score:.1f}", language=None)

# ------------------------------------------------------------------ caveats
st.markdown("## 4. Caveats")
blank_fit = table[table.exercise_access_pct.isna() & ~table.USPS.isin(["PR", "CT"])]
no_temp = table[table[MONTHS[0]].isna() & ~table.USPS.isin(["PR", "CT"])]
no_safety = table[table.injury_deaths_per_100k.isna() & ~table.USPS.isin(["PR", "CT"])]
st.markdown(
    f"""
- **Rent covers {n_rent:,} of {n_all:,} counties.** Zillow publishes rent only where it has enough
  listings, so most small rural counties have none. When rent carries any weight, only those
  counties can be ranked; with all {NUM_WORD} factors weighted, {n_full:,} counties are ranked. The
  counties left out are mostly small: the website cannot recommend a place it has no rent for.
- **Puerto Rico** (78 municipios) has no Census population estimate in this file, no Zillow rent,
  no USDA income, no County Health Rankings values, and no NOAA temperatures, so it is ranked only
  when job outlook and disaster risk are the only factors with weight.
- **Connecticut** replaced its 8 counties with 9 planning regions in 2022. The Census Bureau and
  County Health Rankings use the regions; Zillow, the USDA employment counts, NOAA, and FEMA still use the old
  counties, which do not match, and CHR gives no injury death rate for the regions. Connecticut
  therefore has no rent, job outlook, weather, safety, or disaster value and is not ranked when any
  of those factors counts.
- **{len(blank_fit)} other counties**, none with more than {blank_fit.POPESTIMATE2024.max():,.0f}
  residents, have no fitness-access value in the County Health Rankings file, and Loving County, Texas
  (48 residents), has no education value.
- **{len(no_safety)} other counties**, none with more than {no_safety.POPESTIMATE2024.max():,.0f}
  residents, have no injury death rate (CHR leaves out counties with too few deaths to give a
  reliable rate).
- **Weather is missing for {" and ".join(no_temp.NAME + " (" + no_temp.USPS + ")")}**, which NOAA does not
  list separately.
- **Comfortable weather uses monthly averages** of day and night temperatures. A month averaging 75°F
  can still have 95°F afternoons, and the measure ignores humidity, rain, and snow.
- **Education** counts adults aged 25 to 44 with any education after high school, finished or not. It
  says nothing about the quality of local schools or colleges.
- **Safety is not a crime rate.** Injury deaths include homicides, but most are drug overdoses,
  traffic crashes, falls, and suicides. A county can have little crime and still score low because of
  overdoses or dangerous roads.
- **Disaster risk counts declarations, not damage.** One declaration can be a minor storm or a major
  hurricane, and large counties are more likely to be named. Declarations also depend on whether a
  state asked for federal help.
- **Median income is not adjusted for prices.** A high income in a county with high rent buys less;
  weighting both income and rent lets the two balance.
- **Job outlook uses the January 2025 USDA file.** The Bureau of Labor Statistics revises county
  employment every year, so its current figures differ from this file: by about 1.5 percentage
  points of growth for a typical county, and far more for a few tiny ones (Loving County, Texas).
- **Safety uses the 2025 County Health Rankings data file.** CHR's website has since posted updated
  injury death rates (marked "data updated 11/04/2025") that are not in any downloadable file, so a
  county's rate on that website can differ from the one here (Benton County: 65 there, 62 here).
- **Job outlook** in very small counties can swing widely (from −50% to +509%) because a few hundred
  workers make a large percentage. Percentile scores limit how much one extreme value can matter.
- **Percentile scores are relative.** A score of 90 means better than about 90% of the ranked
  counties, not "90% good". Changing which factors count changes who is ranked and so every score.
- **Filters** on the ranking page (state, population) only hide counties; they do not change scores
  or ranks.
- **Rent is one month** (September 2026) and is a typical rent for all home types, not a quote for
  a one-bedroom apartment.
- The website is a starting point for research, not financial advice.
"""
)
# ------------------------------------------------------------------ checks
st.markdown("## 5. Checking the numbers against other sources")
st.markdown(
    """
On 11 December 2026 the table was checked against independent copies of the same data, pulled from
each agency (the script is `scripts/check_against_other_sources.py` in the GitHub repository):

| Check | Compared with | Result |
|---|---|---|
| Median income | Census SAIPE 2022 file, every county | 3,143 of 3,143 identical |
| Population and growth | Census population table, every county, matched by **name** rather than code | 3,144 of 3,144 identical |
| Comfortable weather | NOAA Climate at a Glance, 25 counties × 12 months | all within 0.1°F (rounding); NOAA names the same county each time |
| Disaster risk | FEMA's live declarations database, 25 counties | 25 of 25 identical |
| Job outlook | the BLS employment database, 25 counties | matches the cited USDA file exactly; differs from today's revised BLS figures (see caveats) |
| Every join by county code | the county name each source file gives for that code | Zillow 1,358, County Health Rankings 3,144, USDA 3,221: every one names the same county |

The 25 sample counties mix very large and very small counties, Alaska and Hawaii, Virginia's
independent cities, renamed counties (Oglala Lakota, South Dakota; Kusilvak, Alaska), and top-ranked
destinations.
"""
)

st.caption("Built for FINN 43203, Financial Data Analytics I, University of Arkansas. "
           "The data build scripts are in the GitHub repository (scripts/).")
