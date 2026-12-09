"""The travel quiz. Every answer hands out points to the factors; a factor's
weight is its share of all the points handed out, in percent."""

from lib.factors import KEYS

QUESTIONS = [
    {
        "stop": "Stop 1 · Payday",
        "prompt": "Your first real paycheck lands. What do you do first?",
        "options": [
            ("Move most of it to savings, so I need cheap rent", {"rent": 3}),
            ("Sign up for a gym, a climbing wall, or a running club", {"fitness": 3}),
            ("Buy a sharp suit for the next round of interviews", {"jobs": 3}),
            ("Take friends to the new spot everyone is talking about", {"growth": 3}),
        ],
    },
    {
        "stop": "Stop 2 · Saturday",
        "prompt": "Pick your Saturday morning.",
        "options": [
            ("A trail run or a bike ride before the sun is up", {"fitness": 3}),
            ("Brunch in a neighborhood that did not exist five years ago", {"growth": 2, "fitness": 1}),
            ("Coffee with a mentor from work", {"jobs": 2, "growth": 1}),
            ("Sleeping in, in an apartment I can afford", {"rent": 3}),
        ],
    },
    {
        "stop": "Stop 3 · The offer",
        "prompt": "A recruiter has two offers for the same job. You take the one in...",
        "options": [
            ("the place where employers keep hiring", {"jobs": 3}),
            ("the town where rent is half what my friends pay", {"rent": 3}),
            ("the boomtown everyone seems to be moving to", {"growth": 3}),
            ("the place with lakes, parks, and trails ten minutes away", {"fitness": 3}),
        ],
    },
    {
        "stop": "Stop 4 · The skyline",
        "prompt": "Cranes on the skyline and new people every month. How does that sound?",
        "options": [
            ("Exciting: bring on the new restaurants", {"growth": 3}),
            ("Fine, as long as my rent does not climb with it", {"rent": 2, "growth": 1}),
            ("I care more that companies are adding jobs", {"jobs": 3}),
            ("I would trade it for green space and room to move", {"fitness": 3}),
        ],
    },
    {
        "stop": "Stop 5 · The budget",
        "prompt": "Which line of your monthly budget do you watch most closely?",
        "options": [
            ("Rent, the biggest number on the page", {"rent": 3}),
            ("Gym and race fees, worth every dollar", {"fitness": 3}),
            ("My 401(k): I want a paycheck that keeps growing", {"jobs": 3}),
            ("Going out: I want a lively place", {"growth": 3}),
        ],
    },
    {
        "stop": "Stop 6 · Five years out",
        "prompt": "Five years from now, you would most like to be...",
        "options": [
            ("promoted twice", {"jobs": 3}),
            ("buying a home with what I saved on rent", {"rent": 3}),
            ("in the best shape of my life", {"fitness": 3}),
            ("part of a city on the rise", {"growth": 3}),
        ],
    },
    {
        "stop": "Last stop · The deal-breaker",
        "prompt": "If a place gets only one thing right, it has to be...",
        "options": [
            ("Low rent", {"rent": 4}),
            ("Strong job growth", {"jobs": 4}),
            ("A growing population", {"growth": 4}),
            ("Easy access to parks and gyms", {"fitness": 4}),
        ],
    },
]


def points_from_answers(answers: list[int]) -> dict:
    """answers: the index of the chosen option for each question."""
    points = {k: 0 for k in KEYS}
    for q, choice in zip(QUESTIONS, answers):
        for k, p in q["options"][choice][1].items():
            points[k] += p
    return points


def weights_from_answers(answers: list[int]) -> dict:
    """Each factor's share of the points, in percent; they add to 100."""
    points = points_from_answers(answers)
    total = sum(points.values())
    return {k: points[k] / total * 100 for k in KEYS}


EQUAL_WEIGHTS = {k: 100 / len(KEYS) for k in KEYS}
