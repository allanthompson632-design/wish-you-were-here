"""From the visitor's sliders to the weights.

Each factor the visitor chooses has a slider from 0 (does not matter) to
10 (matters most); a factor not chosen counts as 0. A factor's weight
is its slider value divided by the sum of the slider values, in percent, so
the weights always add to 100%.
"""

from lib.factors import KEYS

SLIDER_MIN, SLIDER_MAX, SLIDER_DEFAULT = 0, 10, 5

SLIDER_PROMPTS = {
    "rent": "How much does low rent matter to you?",
    "jobs": "How much do you want a place where employers keep hiring?",
    "income": "How much do high local incomes matter to you?",
    "growth": "How much do you want a fast-growing place?",
    "fitness": "How much do parks, trails, and gyms nearby matter?",
    "education": "How much does a well-educated community matter?",
    "weather": "How much does comfortable weather matter?",
    "safety": "How much does a safe place matter to you?",
    "disasters": "How much do you want to avoid hurricanes, floods, and fires?",
}


# Tick-box labels and short descriptions on the "What matters to you?" step.
CHECK_LABELS = {"rent": "rent", "jobs": "jobs", "income": "income", "growth": "growth",
                "fitness": "fitness", "education": "education", "weather": "weather",
                "safety": "safety", "disasters": "disasters"}
CHOICE_BLURBS = {
    "rent": "Low typical monthly rent (Zillow, September 2026).",
    "jobs": "Growth in the number of employed residents, 2018 to 2023.",
    "income": "High median household income (2022).",
    "growth": "Growth in the number of residents, 2020 to 2024.",
    "fitness": "Share of residents living near a park, trail, or gym.",
    "education": "Share of adults aged 25 to 44 with some college.",
    "weather": "Months a year at a temperature you find comfortable.",
    "safety": "Fewer deaths from injuries such as car crashes, overdoses, falls, and violence.",
    "disasters": "Few federal disaster declarations since 2015.",
}


def weights_from_sliders(sliders: dict) -> dict | None:
    """{factor: slider value} -> {factor: weight in percent}; None if every slider is 0."""
    total = sum(sliders.get(k, 0) for k in KEYS)
    if total == 0:
        return None
    return {k: sliders.get(k, 0) / total * 100 for k in KEYS}


EQUAL_WEIGHTS = {k: 100 / len(KEYS) for k in KEYS}
