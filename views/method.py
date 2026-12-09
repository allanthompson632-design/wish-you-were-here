"""Page 3: How this works."""

import pandas as pd
import streamlit as st

from lib.data import load_table
from lib.factors import BY_KEY, FACTORS, KEYS
from lib.quiz import EQUAL_WEIGHTS, QUESTIONS
from lib.scoring import rank_counties
from lib.theme import poster

table = load_table()
poster("The fine print", "HOW THIS WORKS", "The data, the quiz, the math, and the caveats.")

n_all = len(table)
n_rent = table.rent_2026_09.notna().sum()
n_full = table[[f["column"] for f in FACTORS]].notna().all(axis=1).sum()

# ------------------------------------------------------------------ data
st.markdown("## 1. The data")
st.write(
    f"The website starts from the US Census Bureau's 2025 county gazetteer, the official list of "
    f"{n_all:,} counties and county equivalents (Puerto Rico's 78 municipios included). Every other "
    "source is joined onto that list by the five-digit county code (FIPS), stored as text so that a "
    "code such as 05007 keeps its leading zero. The same table also carries median income, "
    "unemployment, FEMA disaster declarations, and metro areas, which the site shows for context "
    "but does not score."
)
st.markdown("### The four factors")
cols = st.columns(2)
for i, f in enumerate(FACTORS):
    with cols[i % 2]:
        st.markdown(
            f'<div class="postcard" style="margin-bottom:1rem;">'
            f'<h3 style="color:{f["color"]} !important;">{f["label"]}</h3>'
            f'<div>{f["what"]}</div>'
            f'<div style="margin-top:0.5rem;"><b>Unit:</b> {f["unit"]}</div>'
            f'<div><b>Better when:</b> {"higher" if f["higher_is_better"] else "lower"}</div>'
            f'<div><b>Source:</b> {f["source"]}</div>'
            f'<div><b>Date:</b> {f["date"]}</div>'
            f'<div><b>Counties with a value:</b> {table[f["column"]].notna().sum():,} of {n_all:,}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
st.write(
    "Fitness access is the factor from a new source: the County Health Rankings 2025 analytic file, "
    "downloaded separately and joined to the county table by its 5-digit FIPS code "
    f"({table.exercise_access_pct.notna().sum():,} counties matched)."
)

# ------------------------------------------------------------------ weights
st.markdown("## 2. From your answers to the weights")
st.write(
    f"The quiz has {len(QUESTIONS)} questions. Each answer adds points to one or two factors: 3 points "
    "on the first six questions and 4 on the deal-breaker. A factor's **weight** is its share of all the "
    "points you handed out, so the four weights always add to 100%. The *Plan your trip* page shows "
    "your points and weights. Every answer and its points:"
)
st.dataframe(pd.DataFrame([{
    "Question": q["stop"],
    "Answer": label,
    **{BY_KEY[k]["label"]: pts.get(k, 0) for k in KEYS},
} for q in QUESTIONS for label, pts in q["options"]]), hide_index=True, width="stretch", height=420)

# ------------------------------------------------------------------ score
st.markdown("## 3. The fit score")
st.markdown(
    """
1. **Which counties are ranked.** A county is ranked if it has a value for every factor that got a
   weight above 0. A factor with 0 points is left out, along with its blanks.
2. **Percentile score per factor.** Among the ranked counties, each factor is turned into a score from
   0 to 100: the best county scores 100 and the worst 0, following the factor's direction (the
   lowest rent is best; the highest job growth, population growth, and fitness access are best).
   With *n* ranked counties, a county whose rank from worst to best is *r* scores
   (*r* − 1) / (*n* − 1) × 100. Counties tied on a value share the average rank.
3. **Fit score.** The weighted average of the four percentile scores:
   fit = Σ (weight of factor ÷ 100) × percentile score of factor. It runs from 0 to 100.
"""
)
weights = st.session_state.get("weights", EQUAL_WEIGHTS)
ranked = rank_counties(table, weights)
top = ranked.iloc[0]
label = "your quiz weights" if "weights" in st.session_state else "equal weights (25% each)"
parts = " + ".join(f"{weights[k] / 100:.3f} × {top[f'score_{k}']:.1f}" for k in KEYS if weights[k] > 0)
st.write(f"**A worked example** with {label}: the top county, {top.place}, scores")
st.code(f"{parts} = {top.fit_score:.1f}", language=None)

# ------------------------------------------------------------------ caveats
st.markdown("## 4. Caveats")
blank_fit = table[table.exercise_access_pct.isna() & ~table.USPS.isin(["PR", "CT"])]
st.markdown(
    f"""
- **Rent covers {n_rent:,} of {n_all:,} counties.** Zillow publishes rent only where it has enough
  listings, so most small rural counties have none. When rent carries any weight, only those
  counties can be ranked; with all four factors weighted, {n_full:,} counties are ranked. The
  counties left out are mostly small: the website cannot recommend a place it has no rent for.
- **Puerto Rico** (78 municipios) has no Census population estimate in this file, no Zillow rent,
  and no County Health Rankings value, so it is ranked only when job outlook is the sole factor
  with points.
- **Connecticut** replaced its 8 counties with 9 planning regions in 2022. The Census Bureau and
  County Health Rankings use the regions; Zillow and the USDA employment counts still use the old
  counties, which do not match. Connecticut therefore has no rent or job outlook value and is not
  ranked when either factor counts.
- **{len(blank_fit)} other counties**, none with more than {blank_fit.POPESTIMATE2024.max():,.0f}
  residents, have no fitness-access value in the County Health Rankings file.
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
st.caption("Built for FINN 43203, Financial Data Analytics I, University of Arkansas. "
           "The data build scripts are in the GitHub repository (scripts/).")
