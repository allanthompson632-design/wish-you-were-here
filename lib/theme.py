"""The retro travel-poster look: fonts, colors, and a Plotly template."""

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

NAVY = "#1D3557"
ORANGE = "#C8553D"
MUSTARD = "#D99A26"
TEAL = "#2A7F7A"
CREAM = "#F3E9D2"
PAPER = "#FBF5E6"
INK = "#2B2D42"
MUTED = "#6B6355"
GRID = "#E2D6BC"

HEAD_FONT = "Alfa Slab One, Georgia, serif"
BODY_FONT = "Josefin Sans, Helvetica, Arial, sans-serif"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Josefin+Sans:wght@400;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, p, li, label, input, button, textarea {{
    font-family: {BODY_FONT};
}}
h1, h2, h3, h4 {{
    font-family: {HEAD_FONT} !important;
    color: {NAVY} !important;
    letter-spacing: 0.02em;
    font-weight: 400 !important;
}}
.stApp {{
    background:
        radial-gradient(circle at 20% 10%, rgba(255,255,255,0.45), transparent 40%),
        repeating-linear-gradient(0deg, rgba(120,90,40,0.025) 0 2px, transparent 2px 4px),
        {CREAM};
}}
[data-testid="stSidebar"] {{
    background: {NAVY};
}}
[data-testid="stSidebar"] * {{
    color: {CREAM} !important;
}}

/* The poster banner at the top of each page */
.poster {{
    position: relative;
    overflow: hidden;
    border: 4px solid {NAVY};
    border-radius: 14px;
    padding: 2.2rem 2rem 1.6rem 2rem;
    margin-bottom: 1.5rem;
    background:
        linear-gradient(180deg, transparent 62%, {TEAL} 62%, {TEAL} 70%, {NAVY} 70%),
        radial-gradient(circle 120px at 50% 62%, {ORANGE} 98%, transparent 100%),
        repeating-conic-gradient(from 180deg at 50% 62%, {MUSTARD} 0deg 6deg, #E8B04B 6deg 12deg);
    box-shadow: 8px 8px 0 {ORANGE};
    animation: rise 0.9s ease-out;
}}
.poster .kicker {{
    position: relative;
    font-family: {BODY_FONT}; font-weight: 700; letter-spacing: 0.35em;
    color: {NAVY}; font-size: 0.85rem; text-transform: uppercase;
}}
.poster .title {{
    position: relative;
    font-family: {HEAD_FONT}; color: {PAPER};
    font-size: clamp(2.2rem, 6vw, 4.4rem); line-height: 1.0;
    text-shadow: 4px 4px 0 {NAVY};
    margin: 0.3rem 0 1.6rem 0;
}}
.poster .sub {{
    position: relative;
    font-family: {BODY_FONT}; font-weight: 600; color: {PAPER};
    font-size: 1.15rem;
}}
@keyframes rise {{ from {{ transform: translateY(12px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}

/* Input cards, styled as tickets */
.ticket {{
    background: {PAPER};
    border: 2px dashed {NAVY};
    border-radius: 10px;
    padding: 0.6rem 1rem 0.2rem 1rem;
    margin-top: 1.1rem;
    margin-bottom: 1.4rem;
}}
.ticket .stop {{
    font-family: {HEAD_FONT}; color: {ORANGE}; font-size: 0.95rem; letter-spacing: 0.06em;
}}
.ticket .blurb {{
    font-family: {BODY_FONT}; font-size: 0.98rem; color: {INK}; padding-bottom: 0.4rem;
}}
.ticket .prompt {{
    font-family: {BODY_FONT}; font-weight: 700; font-size: 1.15rem; color: {INK};
}}

/* Postcard for one county */
.postcard {{
    background: {PAPER};
    border: 3px solid {NAVY};
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 6px 6px 0 {MUSTARD};
    animation: rise 0.6s ease-out;
}}
.postcard .stamp {{
    float: right;
    border: 3px double {ORANGE};
    color: {ORANGE};
    font-family: {HEAD_FONT};
    padding: 0.3rem 0.6rem;
    transform: rotate(6deg);
    text-align: center;
    line-height: 1.1;
}}
.postcard h3 {{ margin: 0 0 0.3rem 0; }}

.stButton > button, .stFormSubmitButton > button {{
    font-family: {HEAD_FONT};
    background: {ORANGE}; color: {PAPER}; border: 2px solid {NAVY};
    border-radius: 999px; box-shadow: 3px 3px 0 {NAVY};
    letter-spacing: 0.04em;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{
    background: {NAVY}; color: {PAPER}; border-color: {ORANGE};
}}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
    template = go.layout.Template(pio.templates["plotly_white"])
    template.layout.update(
        font=dict(family=BODY_FONT, color=INK, size=14),
        title=dict(font=dict(family=HEAD_FONT, color=NAVY, size=18)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        hoverlabel=dict(font_family=BODY_FONT, bgcolor=PAPER, bordercolor=NAVY, font_color=INK),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    pio.templates["retro"] = template
    pio.templates.default = "retro"


def poster(kicker: str, title: str, sub: str):
    st.markdown(
        f'<div class="poster">'
        f'<div class="kicker">{kicker}</div>'
        f'<div class="title">{title}</div>'
        f'<div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )
