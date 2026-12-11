"""Page 2: two counties side by side."""

import pandas as pd
import streamlit as st

from lib.cards import postcard_html
from lib.charts import compare_map, compare_scores_chart, compare_values_chart
from lib.data import load_shapes, load_table
from lib.factors import BY_KEY, KEYS
from lib.weights import EQUAL_WEIGHTS
from lib.scoring import rank_counties
from lib.theme import NAVY, ORANGE, poster
from lib.weather import DEFAULT_RANGE, with_weather

temp_range = st.session_state.get("trip", {}).get("temp_range", DEFAULT_RANGE)
table = with_weather(load_table(), temp_range)
poster("Two tickets · One decision", "COMPARE TWO STOPS",
       "Pick any two ranked counties and see every factor side by side.")

weights = st.session_state.get("weights")
if weights is None:
    weights = EQUAL_WEIGHTS
    st.info(f"You have not chosen your factors yet (or every dial is at 0), so all {len(KEYS)} factors count "
            f"equally here ({100 / len(KEYS):.1f}% each) and comfortable weather means {temp_range[0]}–"
            f"{temp_range[1]}°F. Choose them on *Plan your trip* to use your own weights.")
else:
    st.caption("Using your slider weights: " + ", ".join(
        f"{BY_KEY[k]['label']} {weights[k]:.0f}%" for k in KEYS if weights[k] > 0)
        + (f"; comfortable weather means {temp_range[0]}–{temp_range[1]}°F" if weights["weather"] > 0 else ""))

ranked = rank_counties(table, weights)
places = ranked.place.tolist()

c1, c2 = st.columns(2)
with c1:
    a_name = st.selectbox("Stop A", places, index=0, key="cmp_a")
with c2:
    default_b = places.index("Benton County, AR") if "Benton County, AR" in places else 1
    b_name = st.selectbox("Stop B", places, index=default_b if places[default_b] != a_name else 1, key="cmp_b")

a = ranked[ranked.place == a_name].iloc[0]
b = ranked[ranked.place == b_name].iloc[0]


def winner(k):
    """Which county does better on factor k: "a", "b", or None for a tie or a blank."""
    f = BY_KEY[k]
    va, vb = a[f["column"]], b[f["column"]]
    if pd.isna(va) or pd.isna(vb) or va == vb:
        return None
    return "a" if (va > vb) == f["higher_is_better"] else "b"


wins = {"a": {k for k in KEYS if winner(k) == "a"}, "b": {k for k in KEYS if winner(k) == "b"}}
better_fit = None if a.fit_score == b.fit_score else ("a" if a.fit_score > b.fit_score else "b")

# Two postcards side by side; a check marks each factor where that county does better.
p1, p2 = st.columns(2, gap="large")
for col, row, side, color in [(p1, a, "a", NAVY), (p2, b, "b", ORANGE)]:
    tag = f"Stop {side.upper()}" + (" · the better fit" if better_fit == side else "")
    with col:
        st.markdown(postcard_html(row, weights, len(ranked), accent=color, wins=wins[side], tag=tag),
                    unsafe_allow_html=True)
st.caption("✓ better marks the county with the better value on that factor (lower rent; higher for the "
           "other five). Scores are percentiles among the ranked counties, 0 = worst and 100 = best.")

st.plotly_chart(compare_map(ranked, load_shapes(), a, b, weights), width="stretch",
                config={"scrollZoom": False, "displayModeBar": False})
st.caption("Navy star: Stop A · orange star: Stop B. Hover a star to see how that county fits your dials.")

st.plotly_chart(compare_scores_chart(a, b, weights), width="stretch")

st.markdown("### The raw numbers, against the median US county")
cols = st.columns(3)
for i, k in enumerate(KEYS):
    with cols[i % 3]:
        st.plotly_chart(compare_values_chart(a, b, k, table), width="stretch")
st.caption("Median US county: the median over every county with a value for that factor "
           f"(rent: {table.rent_2026_09.notna().sum():,} counties; the others: 3,097 to 3,210). "
           "A dash means the county has no value for that factor.")
