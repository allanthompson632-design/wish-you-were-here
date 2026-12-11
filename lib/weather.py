"""Comfortable weather: how many months of the year fall in the visitor's range.

For each county the table holds the average temperature of each calendar month
over 2015-2024 (tavg_01 ... tavg_12, degrees F, from NOAA nClimDiv). A month is
comfortable when that average lies inside the visitor's range, ends included.
"""

import pandas as pd

MONTHS = [f"tavg_{m:02d}" for m in range(1, 13)]
TEMP_MIN, TEMP_MAX = 20, 100
DEFAULT_RANGE = (55, 80)


def with_weather(table: pd.DataFrame, temp_range: tuple) -> pd.DataFrame:
    """Return a copy of the table with a comfortable_months column (0-12, blank without data)."""
    lo, hi = temp_range
    out = table.copy()
    temps = out[MONTHS]
    months = ((temps >= lo) & (temps <= hi)).sum(axis=1).astype(float)
    out["comfortable_months"] = months.where(temps.notna().all(axis=1))
    return out
