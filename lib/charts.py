"""The website's charts. Every chart has a plain title, axis labels, and units."""

import pandas as pd
import plotly.graph_objects as go

from lib.factors import BY_KEY, KEYS, fmt
from lib.theme import CREAM, HEAD_FONT, NAVY, ORANGE, PAPER

# Sequential scale for the fit score: one hue family, light to dark.
FIT_SCALE = [[0.0, "#F6E3B4"], [0.35, "#E8B04B"], [0.65, "#C8553D"], [1.0, "#5E1F2B"]]


def weights_chart(weights: dict, keys: list | None = None) -> go.Figure:
    keys = keys or KEYS
    labels = [BY_KEY[k]["label"] for k in keys]
    values = [weights[k] for k in keys]
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker=dict(color=[BY_KEY[k]["color"] for k in keys], cornerradius=4),
        text=[f"{v:.0f}%" for v in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:.1f}% of the fit score<extra></extra>",
    ))
    fig.update_layout(
        title="Weight of each factor in your fit score (%)",
        xaxis=dict(title="Weight (% of fit score)", range=[0, max(values) * 1.2 + 5], ticksuffix="%"),
        yaxis=dict(autorange="reversed", title=None),
        height=140 + 34 * len(keys), margin=dict(l=10, r=30, t=50, b=40), showlegend=False, bargap=0.35,
    )
    return fig


def contributions_chart(top: pd.DataFrame, weights: dict) -> go.Figure:
    """Stacked bars: how many fit-score points each factor adds for each county."""
    fig = go.Figure()
    for k in KEYS:
        if weights[k] <= 0:
            continue
        f = BY_KEY[k]
        fig.add_bar(
            name=f["label"], y=top.place, x=top[f"contrib_{k}"], orientation="h",
            marker=dict(color=f["color"], line=dict(color=CREAM, width=2)),
            customdata=top[[f"score_{k}", f["column"]]].values,
            hovertemplate=(f"<b>%{{y}}</b><br>{f['label']}: %{{x:.1f}} points"
                           f"<br>percentile score %{{customdata[0]:.0f}} of 100<extra></extra>"),
        )
    fig.add_scatter(  # total label at the end of each bar
        x=top.fit_score, y=top.place, mode="text", text=[f"{v:.1f}" for v in top.fit_score],
        textposition="middle right", textfont=dict(family=HEAD_FONT, color=NAVY),
        showlegend=False, hoverinfo="skip",
    )
    fig.update_layout(
        barmode="stack",
        title="How each factor builds the fit score, top destinations (points out of 100)",
        xaxis=dict(title="Fit score (0–100), split by factor", range=[0, 108]),
        yaxis=dict(autorange="reversed", title=None),
        legend=dict(orientation="h", y=-0.18, x=0),
        height=max(320, 36 * len(top) + 140), margin=dict(l=10, r=20, t=50, b=60),
    )
    return fig


def fit_synopsis(row: pd.Series, weights: dict, n_ranked: int) -> str:
    """Hover text for one county: its rank, fit score, and how it does on each weighted factor."""
    used = sorted([k for k in KEYS if weights[k] > 0], key=lambda k: -weights[k])
    top_share = row["rank"] / n_ranked * 100
    lines = [
        f"<b>{row.place}</b>",
        f"#{int(row['rank'])} of {n_ranked:,} · fit score <b>{row.fit_score:.1f}</b> / 100"
        f" (top {max(top_share, 0.1):.1f}%)",
        "<i>Factor (your weight): value → score out of 100</i>",
    ]
    for k in used:
        f = BY_KEY[k]
        lines.append(f"{f['label']} ({weights[k]:.0f}%): {fmt(k, row[f['column']])} → {row[f'score_{k}']:.0f}")
    if len(used) > 1:
        best = max(used, key=lambda k: row[f"score_{k}"])
        worst = min(used, key=lambda k: row[f"score_{k}"])
        lines.append(f"Best match: {BY_KEY[best]['label']} · Weakest: {BY_KEY[worst]['label']}")
    return "<br>".join(lines)


def _fit_layers(fig: go.Figure, ranked: pd.DataFrame, shapes: dict):
    """The two map layers both maps share: blank counties, then fit score by county."""
    all_ids = [f["id"] for f in shapes["features"]]
    # Base layer: every county, so unranked ones show as blank paper.
    fig.add_choropleth(
        geojson=shapes, locations=all_ids, z=[0] * len(all_ids),
        colorscale=[[0, "#E9DFC9"], [1, "#E9DFC9"]], showscale=False,
        marker_line=dict(color=PAPER, width=0.2), hoverinfo="skip",
    )
    fig.add_choropleth(
        geojson=shapes, locations=ranked.fips, z=ranked.fit_score,
        zmin=0, zmax=100, colorscale=FIT_SCALE,
        marker_line=dict(color=PAPER, width=0.3),
        colorbar=dict(title=dict(text="Fit score<br>(0–100)"), thickness=12, len=0.7),
        customdata=ranked[["place", "rank"]].values,
        hovertemplate="<b>%{customdata[0]}</b><br>Fit score %{z:.1f} · rank #%{customdata[1]}<extra></extra>",
    )


def fit_map(ranked: pd.DataFrame, shapes: dict, selected: str | None, weights: dict,
            n_ranked: int | None = None) -> go.Figure:
    fig = go.Figure()
    _fit_layers(fig, ranked, shapes)
    if selected is not None and selected in set(ranked.fips):
        fig.add_choropleth(
            geojson=shapes, locations=[selected], z=[1], showscale=False,
            colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
            marker_line=dict(color=NAVY, width=3), hoverinfo="skip",
        )
    # Your top 10: a gold star for the best fit, black dots for ranks 2 to 10.
    # Hovering a marker shows how that county fits your sliders.
    n_ranked = n_ranked or len(ranked)
    top = ranked.head(10)
    for rows, marker in [
        (top.iloc[1:], dict(size=10, color="#111111", line=dict(color=PAPER, width=1.5), symbol="circle")),
        (top.iloc[:1], dict(size=24, color="#F2C14E", line=dict(color=NAVY, width=2), symbol="star")),
    ]:
        if rows.empty:
            continue
        fig.add_scattergeo(
            lat=rows.INTPTLAT, lon=rows.INTPTLONG, mode="markers", marker=marker,
            text=[fit_synopsis(r, weights, n_ranked) for _, r in rows.iterrows()],
            customdata=rows[["fips"]].values,
            hovertemplate="%{text}<extra></extra>", hoverlabel=dict(align="left"),
            showlegend=False,
        )
    fig.update_geos(scope="usa", projection_type="albers usa", bgcolor="rgba(0,0,0,0)",
                    showlakes=False, showland=False, showframe=False)
    fig.update_layout(
        title="Fit score by county (0–100)",
        height=520, margin=dict(l=0, r=0, t=50, b=0), dragmode=False, clickmode="event+select",
    )
    return fig


def compare_map(ranked: pd.DataFrame, shapes: dict, a: pd.Series, b: pd.Series, weights: dict) -> go.Figure:
    """The fit-score map with the two compared counties outlined and starred."""
    fig = go.Figure()
    _fit_layers(fig, ranked, shapes)
    n_ranked = len(ranked)
    for row, color, tag in [(a, NAVY, "A"), (b, ORANGE, "B")]:
        fig.add_choropleth(
            geojson=shapes, locations=[row.fips], z=[1], showscale=False,
            colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
            marker_line=dict(color=color, width=3), hoverinfo="skip",
        )
        fig.add_scattergeo(
            lat=[row.INTPTLAT], lon=[row.INTPTLONG], mode="markers+text",
            marker=dict(size=28, color=color, symbol="star", line=dict(color=PAPER, width=3)),
            text=[tag], textposition="top center",
            textfont=dict(family=HEAD_FONT, size=17, color=NAVY,
                          shadow=f"0 0 3px {PAPER}, 0 0 3px {PAPER}, 0 0 3px {PAPER}"),
            hovertext=[f"<b>Stop {tag}</b><br>" + fit_synopsis(row, weights, n_ranked)],
            hovertemplate="%{hovertext}<extra></extra>", hoverlabel=dict(align="left"), showlegend=False,
        )
    fig.update_geos(scope="usa", projection_type="albers usa", bgcolor="rgba(0,0,0,0)",
                    showlakes=False, showland=False, showframe=False)
    fig.update_layout(title="Fit score by county (0–100)", height=460,
                      margin=dict(l=0, r=0, t=50, b=0), dragmode=False)
    return fig


def compare_scores_chart(a: pd.Series, b: pd.Series, weights: dict) -> go.Figure:
    keys = [k for k in KEYS if weights[k] > 0]
    labels = [BY_KEY[k]["label"] for k in keys]
    fig = go.Figure()
    for row, color in [(a, NAVY), (b, ORANGE)]:
        fig.add_bar(
            name=row.place, y=labels, x=[row[f"score_{k}"] for k in keys], orientation="h",
            marker=dict(color=color, cornerradius=4),
            text=[f"{row[f'score_{k}']:.0f}" for k in keys], textposition="outside", cliponaxis=False,
            hovertemplate=f"<b>{row.place}</b><br>%{{y}}: %{{x:.0f}} of 100<extra></extra>",
        )
    fig.update_layout(
        barmode="group", title="Percentile score on each factor (0 = worst county, 100 = best)",
        xaxis=dict(title="Percentile score (0–100)", range=[0, 112]),
        yaxis=dict(autorange="reversed", title=None),
        legend=dict(orientation="h", y=-0.25, x=0),
        height=360, margin=dict(l=10, r=20, t=50, b=70), bargap=0.3, bargroupgap=0.08,
    )
    return fig


def compare_values_chart(a: pd.Series, b: pd.Series, key: str, table: pd.DataFrame) -> go.Figure:
    """One factor's raw values for the two counties, against the national median."""
    f = BY_KEY[key]
    median = table[f["column"]].median()
    names = [a.place, b.place, "Median US county"]
    values = [a[f["column"]], b[f["column"]], median]
    fig = go.Figure(go.Bar(
        x=names, y=values, marker=dict(color=[NAVY, ORANGE, "#B8AD95"], cornerradius=4),
        text=[fmt(key, v) for v in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{x}: %{text}<extra></extra>",
    ))
    better = "lower is better" if not f["higher_is_better"] else "higher is better"
    fig.update_layout(
        title=dict(text=f"{f['label']}<br><sup>{better}</sup>", font=dict(size=15)),
        yaxis=dict(title=f["short_unit"], title_font=dict(size=12), rangemode="tozero" if min(values) >= 0 else None),
        xaxis=dict(title=None, tickfont=dict(size=11)),
        height=320, margin=dict(l=10, r=10, t=60, b=10), showlegend=False,
    )
    return fig
