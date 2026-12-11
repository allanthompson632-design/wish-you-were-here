"""Page 1: the packing quiz, the sliders, then the ranking, the map, and the charts."""

import streamlit as st

from lib.charts import contributions_chart, fit_map, weights_chart
from lib.data import load_shapes, load_table
from lib.factors import BY_KEY, KEYS, fmt
from lib.quiz import QUIZ
from lib.scoring import rank_counties
from lib.theme import poster
from lib.weather import DEFAULT_RANGE, TEMP_MAX, TEMP_MIN, with_weather
from lib.weights import SLIDER_MAX, SLIDER_MIN, SLIDER_PROMPTS, weights_from_sliders

poster("Est. for the class of 2027 · Over 1,300 destinations",
       "WISH YOU WERE HERE",
       "Where should a finance graduate live? Pack your bags, set the dials, and we will plan your route.")


def reset_trip():
    """Forget the quiz and the sliders, so the visitor starts over."""
    for k in ["trip", "saved_sliders", "weights", "picked", "temp_range_w"] + [f"slider_{k}" for k in KEYS]:
        st.session_state.pop(k, None)


# ---------------------------------------------------------------- step 1: the quiz
if "trip" not in st.session_state:
    st.markdown("## Step 1 · Pack your bags")
    st.write("Six quick questions decide which factors come on your trip. Anything you answer "
             "\"does not matter\" stays home and does not count. Your answers also set where each "
             "slider starts in step 2, where you can fine-tune them.")
    with st.form("quiz"):
        answers = {}
        for k in KEYS:
            q = QUIZ[k]
            st.markdown(f'<div class="ticket" style="border-color:{BY_KEY[k]["color"]};">'
                        f'<div class="stop" style="color:{BY_KEY[k]["color"]};">{q["stop"]}</div>'
                        f'<div class="prompt">{q["prompt"]}</div></div>', unsafe_allow_html=True)
            labels = [label for label, _ in q["options"]]
            pick = st.radio(q["prompt"], labels, index=None, key=f"quiz_{k}", label_visibility="collapsed")
            answers[k] = None if pick is None else labels.index(pick)
            if k == "weather":
                temp_range = st.slider("If weather matters: which average monthly temperature feels "
                                       "comfortable to you (°F)?", TEMP_MIN, TEMP_MAX, DEFAULT_RANGE,
                                       step=1, format="%d°F")
        submitted = st.form_submit_button("Stamp my passport ✈")
    if submitted:
        missing = [BY_KEY[k]["label"] for k in KEYS if answers[k] is None]
        seeds = {k: QUIZ[k]["options"][answers[k]][1] for k in KEYS if answers[k] is not None}
        chosen = [k for k in KEYS if seeds.get(k) is not None]
        if missing:
            st.error(f"Answer every stop first. Still open: {', '.join(missing)}.")
        elif not chosen:
            st.error("Everything stayed home. Pack at least one factor so there is something to rank.")
        else:
            st.session_state.trip = {"chosen": chosen, "temp_range": tuple(temp_range)}
            st.session_state.saved_sliders = {k: seeds[k] for k in chosen}
            for k in chosen:
                st.session_state[f"slider_{k}"] = seeds[k]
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
st.write(f"Your trip packs **{len(chosen)} factor{'s' if len(chosen) > 1 else ''}**"
         + (f"; staying home: {', '.join(left_home)}." if left_home else ".")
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
st.button("Retake the quiz", on_click=reset_trip)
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
        st.caption(f"Staying home (weight 0%): {', '.join(left_home)}.")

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

# ---------------------------------------------------------------- map + postcard
picked = st.session_state.get("picked")
if picked not in set(shown.fips):
    picked = shown.fips.iloc[0]

m1, m2 = st.columns([3, 1.3])
with m1:
    event = st.plotly_chart(fit_map(shown, load_shapes(), picked), width="stretch",
                            on_select="rerun", selection_mode="points", key="map",
                            config={"scrollZoom": False, "displayModeBar": False})
    st.caption("Click a county to send yourself its postcard.")
    pts = (event or {}).get("selection", {}).get("points", []) if event else []
    clicked = next((p.get("location") for p in pts if p.get("location") in set(shown.fips)), None)
    if clicked and clicked != st.session_state.get("picked"):
        st.session_state.picked = clicked
        st.rerun()

with m2:
    row = ranked[ranked.fips == picked].iloc[0]
    lines = "".join(
        f"<div><b>{BY_KEY[k]['label']}</b>: {fmt(k, row[BY_KEY[k]['column']])}"
        + (f" · score {row[f'score_{k}']:.0f}/100" if weights[k] > 0 else "")
        + "</div>"
        for k in KEYS
    )
    st.markdown(
        f'<div class="postcard"><div class="stamp">#{int(row["rank"])}<br><small>of {len(ranked):,}</small></div>'
        f'<div style="font-size:0.8rem;letter-spacing:0.2em;">GREETINGS FROM</div>'
        f'<h3>{row.place}</h3>'
        f'<div style="font-size:2rem;font-family:Alfa Slab One;color:#C8553D;">{row.fit_score:.1f}'
        f'<span style="font-size:0.9rem;color:#2B2D42;"> fit score / 100</span></div>'
        f'<div style="margin:0.3rem 0 0.6rem 0;color:#6B6355;">'
        f'{"" if row.POPESTIMATE2024 != row.POPESTIMATE2024 else f"{row.POPESTIMATE2024:,.0f} residents · "}'
        f'{row["CBSA Title"] if isinstance(row["CBSA Title"], str) else "outside any metro area"}</div>'
        f'{lines}</div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------- ranking table
st.markdown("### Top 25 destinations")
cols = ["rank", "place", "fit_score"] + [BY_KEY[k]["column"] for k in chosen] + ["POPESTIMATE2024"]
st.dataframe(
    shown[cols].head(25), hide_index=True, width="stretch",
    column_config={
        "rank": st.column_config.NumberColumn("National rank", format="#%d"),
        "place": "County",
        "fit_score": st.column_config.ProgressColumn("Fit score (0–100)", min_value=0, max_value=100, format="%.1f"),
        "rent_2026_09": st.column_config.NumberColumn("Rent ($/month, Sep 2026)", format="$%,.0f"),
        "job_growth_2018_2023_pct": st.column_config.NumberColumn("Job outlook (% change in employed, 2018–23)", format="%+.1f%%"),
        "pop_growth_2020_2024_pct": st.column_config.NumberColumn("Population growth (% change, 2020–24)", format="%+.1f%%"),
        "exercise_access_pct": st.column_config.NumberColumn("Fitness access (% near a park or gym)", format="%.0f%%"),
        "some_college_pct": st.column_config.NumberColumn("Education (% of adults 25–44 with some college)", format="%.0f%%"),
        "comfortable_months": st.column_config.NumberColumn(f"Comfortable weather (months at {temp_range[0]}–{temp_range[1]}°F)", format="%d"),
        "POPESTIMATE2024": st.column_config.NumberColumn("Residents (2024)", format="%,.0f"),
    },
)

st.plotly_chart(contributions_chart(shown.head(10), weights), width="stretch")
st.page_link("views/compare.py", label="Compare two destinations side by side →", icon="⚖️")
