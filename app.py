"""Wish You Were Here: where should a finance graduate live?

Run locally:  streamlit run app.py
"""

import streamlit as st

from lib.theme import apply_theme

st.set_page_config(page_title="Wish You Were Here · Where should a finance grad live?",
                   page_icon="🧳", layout="wide")
apply_theme()

page = st.navigation([
    st.Page("views/trip.py", title="Plan your trip", icon="🧭", default=True),
    st.Page("views/compare.py", title="Compare two stops", icon="⚖️"),
    st.Page("views/method.py", title="How this works", icon="📜"),
])
page.run()
