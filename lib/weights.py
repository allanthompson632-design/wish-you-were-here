"""From the visitor's sliders to the weights.

Each factor on the visitor's trip has a slider from 0 (does not matter) to
10 (matters most); a factor left off the trip counts as 0. A factor's weight
is its slider value divided by the sum of the slider values, in percent, so
the weights always add to 100%.
"""

from lib.factors import KEYS

SLIDER_MIN, SLIDER_MAX, SLIDER_DEFAULT = 0, 10, 5

SLIDER_PROMPTS = {
    "rent": "How much does low rent matter to you?",
    "jobs": "How much do you want a place where employers keep hiring?",
    "growth": "How much do you want a fast-growing place?",
    "fitness": "How much do parks, trails, and gyms nearby matter?",
    "education": "How much does a well-educated community matter?",
    "weather": "How much does comfortable weather matter?",
}


def weights_from_sliders(sliders: dict) -> dict | None:
    """{factor: slider value} -> {factor: weight in percent}; None if every slider is 0."""
    total = sum(sliders.get(k, 0) for k in KEYS)
    if total == 0:
        return None
    return {k: sliders.get(k, 0) / total * 100 for k in KEYS}


EQUAL_WEIGHTS = {k: 100 / len(KEYS) for k in KEYS}
