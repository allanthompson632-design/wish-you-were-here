"""Page 2: two counties side by side."""

import pandas as pd
import streamlit as st

from lib.charts import compare_scores_chart, compare_values_chart
from lib.data import load_table
from lib.factors import BY_KEY, KEYS, fmt
from lib.weights import EQUAL_WEIGHTS
from lib.scoring import rank_counties
from lib.theme import poster

table = load_table()
poster("Two tickets · One decision", "COMPARE TWO STOPS",
       "Pick any two ranked counties and see every factor side by side.")

weights = st.session_state.get("weights")
if weights is None:
    weights = EQUAL_WEIGHTS
    st.info("Your sliders are not set yet (or are all at 0), so every factor counts equally here (25% each). "
            "Set them on *Plan your trip* to use your own weights.")
else:
    st.caption("Using your slider weights: " + ", ".join(
        f"{BY_KEY[k]['label']} {weights[k]:.0f}%" for k in KEYS))

ranked = rank_counties(table, weights)
places = ranked.place.tolist()

c1, c2 = st.columns(2)
with c1:
    a_name = st.selectbox("First county", places, index=0, key="cmp_a")
with c2:
    default_b = places.index("Benton County, AR") if "Benton County, AR" in places else 1
    b_name = st.selectbox("Second county", places, index=default_b if places[default_b] != a_name else 1, key="cmp_b")

a = ranked[ranked.place == a_name].iloc[0]
b = ranked[ranked.place == b_name].iloc[0]


def better(k):
    f = BY_KEY[k]
    va, vb = a[f["column"]], b[f["column"]]
    if va == vb:
        return "Tie"
    a_wins = (va > vb) == f["higher_is_better"]
    return a.place if a_wins else b.place


rows = [{
    "Factor": "Fit score (0–100)",
    a.place: f"{a.fit_score:.1f} (rank #{int(a['rank'])})",
    b.place: f"{b.fit_score:.1f} (rank #{int(b['rank'])})",
    "Better fit": a.place if a.fit_score > b.fit_score else b.place,
}]
for k in KEYS:
    f = BY_KEY[k]
    rows.append({
        "Factor": f"{f['label']} ({f['unit']})",
        a.place: fmt(k, a[f["column"]]),
        b.place: fmt(k, b[f["column"]]),
        "Better fit": better(k),
    })
rows.append({
    "Factor": "Residents (2024)",
    a.place: f"{a.POPESTIMATE2024:,.0f}", b.place: f"{b.POPESTIMATE2024:,.0f}", "Better fit": "–",
})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.plotly_chart(compare_scores_chart(a, b, weights), width="stretch")

st.markdown("### The raw numbers, against the median US county")
cols = st.columns(len(KEYS))
for col, k in zip(cols, KEYS):
    with col:
        st.plotly_chart(compare_values_chart(a, b, k, table), width="stretch")
st.caption("Median US county: the median over every county with a value for that factor "
           f"(rent: {table.rent_2026_09.notna().sum():,} counties; others: about 3,100).")
