"""Loading the data the website reads. Paths are relative to the project folder,
so the same code runs on a laptop and on Streamlit Community Cloud."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "data_clean" / "county_table.csv"
SHAPES = ROOT / "data_clean" / "counties_20m.geojson"


@st.cache_data
def _read_table(modified: float) -> pd.DataFrame:
    t = pd.read_csv(TABLE, dtype={"fips": str})
    t["place"] = t.NAME + ", " + t.USPS
    return t


def load_table() -> pd.DataFrame:
    """The county table, cached until the file on disk changes."""
    return _read_table(TABLE.stat().st_mtime)


@st.cache_data
def _read_shapes(modified: float) -> dict:
    return json.loads(SHAPES.read_text())


def load_shapes() -> dict:
    """The county outlines, cached until the file on disk changes."""
    return _read_shapes(SHAPES.stat().st_mtime)
