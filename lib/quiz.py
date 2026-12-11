"""The packing quiz: one question per factor decides which factors come on the
trip and where each factor's slider starts.

An answer with a starting value puts the factor on the trip with its slider at
that value; an answer with None leaves the factor out (weight 0). The visitor
can then move the sliders freely.
"""

QUIZ = {
    "rent": {
        "stop": "Stop 1 · The apartment hunt",
        "prompt": "You are signing your first lease. How much does the monthly rent decide it?",
        "options": [("It decides almost everything", 8),
                    ("It matters, but it is not everything", 5),
                    ("I am not worried about rent", None)],
    },
    "jobs": {
        "stop": "Stop 2 · The job market",
        "prompt": "If you switch jobs in a year or two, how much do you want local employers hiring?",
        "options": [("A lot: I want options nearby", 8),
                    ("Some: it would be nice to have", 5),
                    ("Not much: I work remotely or plan to stay put", None)],
    },
    "growth": {
        "stop": "Stop 3 · The skyline",
        "prompt": "Cranes on the skyline and new neighbors every month. How does that sound?",
        "options": [("Exciting: I want a place on the rise", 8),
                    ("Fine either way", 5),
                    ("It does not matter to me", None)],
    },
    "fitness": {
        "stop": "Stop 4 · The weekend",
        "prompt": "How often do you want to hit a trail, a park, or a gym?",
        "options": [("Most days", 8),
                    ("A few times a month", 5),
                    ("Rarely: it does not matter where I live", None)],
    },
    "education": {
        "stop": "Stop 5 · The neighbors",
        "prompt": "How much does it matter that the adults around you went on to college or training?",
        "options": [("A lot: I want a well-educated community", 8),
                    ("Somewhat", 5),
                    ("Not at all", None)],
    },
    "weather": {
        "stop": "Stop 6 · The forecast",
        "prompt": "How much does the weather affect your mood?",
        "options": [("A lot: I want comfortable weather most of the year", 8),
                    ("Somewhat", 5),
                    ("Not at all: I will dress for it", None)],
    },
}
