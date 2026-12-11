"""Page 1: choose the factors, set the sliders, then the ranking, the map, and the charts."""

import streamlit as st

from lib.cards import empty_card_html, factor_wins, postcard_html
from lib.charts import contributions_chart, fit_map, weights_chart
from lib.data import load_shapes, load_table
from lib.factors import BY_KEY, DIRECTION_NOTE, KEYS
from lib.scoring import rank_counties
from lib.theme import NAVY, ORANGE, poster
from lib.weather import DEFAULT_RANGE, TEMP_MAX, TEMP_MIN, with_weather
from lib.weights import (CHECK_LABELS, CHOICE_BLURBS, SLIDER_DEFAULT, SLIDER_MAX, SLIDER_MIN, SLIDER_PROMPTS,
                         weights_from_sliders)

poster("Est. for the class of 2027 · Over 1,300 destinations",
       "WISH YOU WERE HERE",
       "Where should a finance graduate live? Pick what matters, set the dials, and we will plan your route.")


def change_factors():
    """Go back to step 1, remembering the visitor's choices and dials as the starting point."""
    if "trip" in st.session_state:
        st.session_state.last_choice = {
            "chosen": st.session_state.trip["chosen"],
            "sliders": dict(st.session_state.saved_sliders),
            "temp_range": st.session_state.trip["temp_range"],
        }
    for k in ["trip", "saved_sliders", "weights", "picked", "map_last", "temp_range_w"] + [f"slider_{k}" for k in KEYS]:
        st.session_state.pop(k, None)


# ---------------------------------------------------------------- step 1: choose the factors
if "trip" not in st.session_state:
    last = st.session_state.get("last_choice", {"chosen": [], "sliders": {}, "temp_range": DEFAULT_RANGE})
    st.markdown("## Step 1 · What matters to you?")
    st.write("Tick every factor you want in your ranking. Factors you leave unticked do not count. "
             "In step 2 you will set how much each ticked factor matters.")
    with st.form("choose"):
        grid = st.columns(3, gap="medium")
        for i, k in enumerate(KEYS):
            f = BY_KEY[k]
            with grid[i % 3]:
                st.markdown(f'<div class="ticket" style="border-color:{f["color"]};">'
                            f'<div class="stop" style="color:{f["color"]};">{f["label"]}</div>'
                            f'<div class="blurb">{CHOICE_BLURBS[k]}</div></div>', unsafe_allow_html=True)
                st.checkbox(f"Include {CHECK_LABELS[k]}", value=k in last["chosen"], key=f"pick_{k}")
        submitted = st.form_submit_button("Next: set my dials →")
    if submitted:
        chosen = [k for k in KEYS if st.session_state[f"pick_{k}"]]
        if not chosen:
            st.error("Tick at least one factor so there is something to rank.")
        else:
            st.session_state.trip = {"chosen": chosen, "temp_range": tuple(last["temp_range"])}
            st.session_state.saved_sliders = {k: last["sliders"].get(k, SLIDER_DEFAULT) for k in chosen}
            for k in chosen:
                st.session_state[f"slider_{k}"] = st.session_state.saved_sliders[k]
            st.rerun()
    st.stop()


# ---------------------------------------------------------------- step 2: the sliders
trip = st.session_state.trip
chosen = trip["chosen"]
# Widget state is dropped when the visitor opens another page, so the values
# are also kept in "saved_sliders" and "trip" and restored when they come back.
saved = st.session_state.saved_sliders
for k in chosen:
    if f"slider_{k}" not in st.session_state:
        st.session_state[f"slider_{k}"] = saved[k]
if "temp_range_w" not in st.session_state:
    st.session_state.temp_range_w = trip["temp_range"]

st.markdown("## Step 2 · Set your dials")
left_home = [BY_KEY[k]["label"] for k in KEYS if k not in chosen]
st.write(f"You chose **{len(chosen)} factor{'s' if len(chosen) > 1 else ''}**"
         + (f"; not used: {', '.join(left_home)}." if left_home else ".")
         + f" Slide each dial from **{SLIDER_MIN}** (does not matter) to **{SLIDER_MAX}** (matters most). "
           "Each factor's weight is its dial divided by the total of your dials. The ranking below "
           "updates as you slide.")

grid = st.columns(3, gap="medium")
for i, k in enumerate(chosen):
    f = BY_KEY[k]
    with grid[i % 3]:
        st.markdown(f'<div class="ticket" style="border-color:{f["color"]};">'
                    f'<div class="stop" style="color:{f["color"]};">{f["label"]}</div>'
                    f'<div class="prompt">{SLIDER_PROMPTS[k]}</div></div>', unsafe_allow_html=True)
        st.slider(f"{f['label']} importance (0 = does not matter, 10 = matters most)",
                  SLIDER_MIN, SLIDER_MAX, step=1, key=f"slider_{k}", label_visibility="collapsed")
        saved[k] = st.session_state[f"slider_{k}"]
        if k == "weather":
            st.slider("Comfortable average monthly temperature (°F)", TEMP_MIN, TEMP_MAX,
                      step=1, format="%d°F", key="temp_range_w")
            trip["temp_range"] = tuple(st.session_state.temp_range_w)
st.button("← Change my factors", on_click=change_factors)
c1, c2 = st.columns([3, 2], gap="large")

temp_range = trip["temp_range"]
table = with_weather(load_table(), temp_range)
weights = weights_from_sliders(saved)
if weights is None:
    st.session_state.pop("weights", None)
    st.warning("Every dial is at 0. Turn at least one up to rank the counties.")
    st.stop()
st.session_state.weights = weights
ranked = rank_counties(table, weights)

with c1:
    st.plotly_chart(weights_chart(weights, chosen), width="stretch")
with c2:
    total = sum(saved[k] for k in chosen)
    st.write(f"Your dials add up to **{total}**. Each factor's weight is its dial divided by {total}:")
    for k in chosen:
        st.markdown(f"- **{BY_KEY[k]['label']}**: {saved[k]} ÷ {total} = **{weights[k]:.1f}%**")
    if left_home:
        st.caption(f"Not used (weight 0%): {', '.join(left_home)}.")

zeroed = [BY_KEY[k]["label"] for k in KEYS if weights[k] == 0]
note = (f" Factors with weight 0 ({', '.join(zeroed)}) do not count, so counties missing them can still be ranked."
        if zeroed else "")
weather_note = (f" Comfortable weather counts months with an average from {temp_range[0]}°F to {temp_range[1]}°F."
                if weights["weather"] > 0 else "")
st.caption(f"{len(ranked):,} of {len(table):,} counties have data for every factor you weighted, so they are "
           f"ranked.{note}{weather_note} See *How this works* for the details.")

# ---------------------------------------------------------------- filters
st.markdown("## Your destinations")
f1, f2 = st.columns(2)
with f1:
    states = st.multiselect("Only show these states (optional)", sorted(ranked.USPS.unique()))
with f2:
    min_pop = st.select_slider("Smallest county population to show",
                               options=[0, 10_000, 25_000, 50_000, 100_000, 250_000, 500_000],
                               value=0, format_func=lambda v: f"{v:,} residents")
shown = ranked[ranked.POPESTIMATE2024.fillna(0) >= min_pop]
if states:
    shown = shown[shown.USPS.isin(states)]
st.caption("The filters hide counties from the table, map, and charts; they do not change any county's "
           "fit score or national rank.")

if shown.empty:
    st.warning("No county passes those filters. Try a lower population or more states.")
    st.stop()

# ---------------------------------------------------------------- map, table, postcards
# Your winner is the best fit among the counties shown. Clicking a county on the map or a
# row in the table sets "your pick", whose postcard sits next to the winner's.
winner = shown.iloc[0]
top25 = shown.head(25)


# A click on the map or in the table sets "your pick". A map click also clears the table's
# tick (by giving the table a new key). The map keeps its key, so clicking an already-selected
# dot deselects it; that counts as picking that county again.
st.session_state.setdefault("table_ver", 0)
table_key = f"top25_{st.session_state.table_ver}"


def on_map_click():
    pts = st.session_state["map"].get("selection", {}).get("points", [])
    ids = [p.get("location") or (p.get("customdata") or [None])[0] for p in pts]
    clicked = next((i for i in ids if i in set(st.session_state.clickable_fips)), None)
    if clicked is None and not pts:
        clicked = st.session_state.get("map_last")  # the selected dot was clicked again
    if clicked:
        st.session_state.picked = st.session_state.map_last = clicked
        st.session_state.table_ver += 1


def on_table_click():
    # A click on a county name (or any cell in its row) reports (row position, column name).
    cells = st.session_state[table_key].get("selection", {}).get("cells", [])
    fips_listed = st.session_state.table_fips
    row = cells[0][0] if cells else None
    st.session_state.picked = fips_listed[row] if row is not None and row < len(fips_listed) else None


# What the callbacks need on the next run: the counties on the map and the table's row order.
st.session_state.clickable_fips = shown.fips.tolist()
st.session_state.table_fips = top25.fips.tolist()

picked = st.session_state.get("picked")
if picked not in set(shown.fips):
    picked = None

# The map, full width.
st.plotly_chart(fit_map(shown, load_shapes(), picked or winner.fips, weights, len(ranked)),
                width="stretch", on_select=on_map_click,
                selection_mode="points", key="map",
                config={"scrollZoom": False, "displayModeBar": False})
st.caption("★ your best fit · ● the rest of your top 10 · pale counties lack data for a factor you chose. "
           "Hover a star or dot to see how it fits your dials. Click any county, here or in the table "
           "below, to set its postcard next to your winner's.")

# ---------------------------------------------------------------- ranking table
st.markdown("### Top 25 destinations")
cols = ["rank", "place", "fit_score"] + [BY_KEY[k]["column"] for k in chosen] + ["POPESTIMATE2024"]
st.dataframe(
    top25[cols], hide_index=True, width="stretch", key=table_key,
    on_select=on_table_click, selection_mode="single-cell",
    column_config={
        "rank": st.column_config.NumberColumn("National rank", format="#%d"),
        "place": st.column_config.TextColumn("County (click to compare)"),
        "fit_score": st.column_config.ProgressColumn("Fit score (0–100)", min_value=0, max_value=100, format="%.1f"),
        "rent_2026_09": st.column_config.NumberColumn("Rent ($/month, Sep 2026)", format="$%,.0f"),
        "job_growth_2018_2023_pct": st.column_config.NumberColumn("Job outlook (% change in employed, 2018–23)", format="%+.1f%%"),
        "pop_growth_2020_2024_pct": st.column_config.NumberColumn("Population growth (% change, 2020–24)", format="%+.1f%%"),
        "exercise_access_pct": st.column_config.NumberColumn("Fitness access (% near a park or gym)", format="%.0f%%"),
        "some_college_pct": st.column_config.NumberColumn("Education (% of adults 25–44 with some college)", format="%.0f%%"),
        "comfortable_months": st.column_config.NumberColumn(f"Comfortable weather (months at {temp_range[0]}–{temp_range[1]}°F)", format="%d"),
        "Median_Household_Income_2022": st.column_config.NumberColumn("Median income ($, 2022)", format="$%,.0f"),
        "injury_deaths_per_100k": st.column_config.NumberColumn("Safety (injury deaths per 100k)", format="%.0f"),
        "disasters_since_2015": st.column_config.NumberColumn("Disasters (declared since 2015)", format="%d"),
        "POPESTIMATE2024": st.column_config.NumberColumn("Residents (2024)", format="%,.0f"),
    },
)
st.caption("Click a county's name to set its postcard next to your winner's.")

# ---------------------------------------------------------------- postcards
st.markdown("### Your winner vs. your pick")
p1, p2 = st.columns(2, gap="large")
if picked is None or picked == winner.fips:
    with p1:
        st.markdown(postcard_html(winner, weights, len(ranked), accent=NAVY, tag="Your winner"),
                    unsafe_allow_html=True)
    with p2:
        st.markdown(empty_card_html(
            "Click a county in the table above or on the map, and its postcard lands here so you "
            "can compare it with your winner.", ORANGE), unsafe_allow_html=True)
else:
    pick = ranked[ranked.fips == picked].iloc[0]
    w_wins, p_wins = factor_wins(winner, pick)
    with p1:
        st.markdown(postcard_html(winner, weights, len(ranked), accent=NAVY, wins=w_wins, tag="Your winner"),
                    unsafe_allow_html=True)
    with p2:
        st.markdown(postcard_html(pick, weights, len(ranked), accent=ORANGE, wins=p_wins, tag="Your pick"),
                    unsafe_allow_html=True)
    gap = winner.fit_score - pick.fit_score
    pick_better = len(p_wins & set(chosen))
    st.caption(f"✓ better marks the county with the better value on each factor ({DIRECTION_NOTE}). "
               f"Your winner's fit score is {gap:.1f} points higher; your pick does better "
               f"on {pick_better} of the {len(chosen)} factor{'s' if len(chosen) != 1 else ''} you chose.")

st.plotly_chart(contributions_chart(shown.head(10), weights), width="stretch")
st.page_link("views/compare.py", label="Compare two destinations side by side →", icon="⚖️")
