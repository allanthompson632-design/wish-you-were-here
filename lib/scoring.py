"""The fit score.

1. A county is ranked if it has a value for every factor whose weight is above 0.
2. Each factor becomes a percentile score from 0 to 100 among the ranked counties:
   the best county scores 100, the worst 0, ties share the average score.
   "Best" follows the factor's direction (lowest rent, highest job growth, ...).
3. The fit score is the weighted average of the percentile scores, using the
   weights from the visitor's sliders (which add to 100%).
"""

import pandas as pd

from lib.factors import BY_KEY, KEYS


def percentile_score(values: pd.Series, higher_is_better: bool) -> pd.Series:
    """0 for the worst county, 100 for the best; ties get the average rank."""
    ranks = (values if higher_is_better else -values).rank(method="average")
    n = len(values)
    if n < 2:
        return pd.Series(100.0, index=values.index)
    return (ranks - 1) / (n - 1) * 100


def rank_counties(table: pd.DataFrame, weights: dict) -> pd.DataFrame:
    """Return the ranked counties, best first, with one score column per factor,
    one contribution column per factor (weight x score), and the fit score.

    weights: {factor key: percent}, adding to 100.
    """
    active = [k for k in KEYS if weights.get(k, 0) > 0]
    cols = [BY_KEY[k]["column"] for k in active]
    ranked = table.dropna(subset=cols).copy()

    ranked["fit_score"] = 0.0
    for k in KEYS:
        f = BY_KEY[k]
        if k in active:
            ranked[f"score_{k}"] = percentile_score(ranked[f["column"]], f["higher_is_better"])
        else:
            ranked[f"score_{k}"] = float("nan")
        ranked[f"contrib_{k}"] = ranked[f"score_{k}"].fillna(0) * weights.get(k, 0) / 100
        ranked["fit_score"] += ranked[f"contrib_{k}"]

    ranked = ranked.sort_values(["fit_score", "POPESTIMATE2024"], ascending=[False, False])
    ranked["rank"] = range(1, len(ranked) + 1)
    return ranked.reset_index(drop=True)
