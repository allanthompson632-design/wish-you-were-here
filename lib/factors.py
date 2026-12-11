"""The nine factors the website ranks counties on: one place for every label,
unit, direction, source, and date, so the pages and the methodology agree."""

FACTORS = [
    {
        "key": "rent",
        "column": "rent_2026_09",
        "label": "Rent",
        "unit": "$ per month",
        "short_unit": "$ per month",
        "fmt": "${:,.0f}",
        "higher_is_better": False,
        "color": "#C8553D",
        "what": "The typical monthly rent for a home in the county, September 2026.",
        "source": "Zillow Observed Rent Index (ZORI), all homes, smoothed",
        "date": "September 2026 (Zillow file snapshot of 26 October 2026)",
    },
    {
        "key": "jobs",
        "column": "job_growth_2018_2023_pct",
        "label": "Job outlook",
        "unit": "% change in employed residents, 2018–2023",
        "short_unit": "% change, 2018–23",
        "fmt": "{:+.1f}%",
        "higher_is_better": True,
        "color": "#1D3557",
        "what": "The percent change in the number of employed residents from 2018 to 2023.",
        "source": "USDA Economic Research Service, county unemployment and income file "
                  "(from the BLS Local Area Unemployment Statistics)",
        "date": "Annual averages 2018 and 2023; file dated 31 January 2025",
    },
    {
        "key": "income",
        "column": "Median_Household_Income_2022",
        "label": "Median income",
        "unit": "$ median household income, 2022",
        "short_unit": "$ per household",
        "fmt": "${:,.0f}",
        "higher_is_better": True,
        "color": "#6A994E",
        "what": "The median household income in the county in 2022: half of households earn more, "
                "half earn less.",
        "source": "USDA Economic Research Service, county unemployment and income file "
                  "(from the Census Bureau's Small Area Income and Poverty Estimates)",
        "date": "2022; file dated 31 January 2025",
    },
    {
        "key": "growth",
        "column": "pop_growth_2020_2024_pct",
        "label": "Population growth",
        "unit": "% change in residents, April 2020–July 2024",
        "short_unit": "% change, 2020–24",
        "fmt": "{:+.1f}%",
        "higher_is_better": True,
        "color": "#D99A26",
        "what": "The percent change in the number of residents from the April 2020 "
                "estimates base to 1 July 2024.",
        "source": "US Census Bureau, county population estimates, Vintage 2024 (co-est2024-alldata)",
        "date": "1 April 2020 to 1 July 2024",
    },
    {
        "key": "fitness",
        "column": "exercise_access_pct",
        "label": "Fitness access",
        "unit": "% of residents near a park or recreation facility",
        "short_unit": "% of residents",
        "fmt": "{:.0f}%",
        "higher_is_better": True,
        "color": "#2A7F7A",
        "what": "The share of residents who live reasonably close to a park or a "
                "recreational facility such as a gym, pool, or YMCA "
                "(County Health Rankings measure 'Access to Exercise Opportunities').",
        "source": "County Health Rankings & Roadmaps, University of Wisconsin Population "
                  "Health Institute (analytic data file, version 3)",
        "date": "2025 release",
    },
    {
        "key": "education",
        "column": "some_college_pct",
        "label": "Education",
        "unit": "% of adults aged 25–44 with some college",
        "short_unit": "% of adults 25–44",
        "fmt": "{:.0f}%",
        "higher_is_better": True,
        "color": "#7B4B94",
        "what": "The share of adults aged 25 to 44 with some education after high school, "
                "such as college courses, a two-year degree, or a four-year degree "
                "(County Health Rankings measure 'Some College').",
        "source": "County Health Rankings & Roadmaps, University of Wisconsin Population "
                  "Health Institute (analytic data file, version 3), from the Census Bureau's "
                  "American Community Survey",
        "date": "2025 release",
    },
    {
        "key": "weather",
        "column": "comfortable_months",
        "label": "Comfortable weather",
        "unit": "months a year in your comfortable temperature range",
        "short_unit": "months in your range",
        "fmt": "{:.0f} months",
        "higher_is_better": True,
        "color": "#5DA9C9",
        "what": "The number of months (0 to 12) whose average temperature from 2015 to 2024 falls "
                "inside the comfortable range you choose, for example 55°F to 80°F.",
        "source": "NOAA National Centers for Environmental Information, nClimDiv county "
                  "monthly average temperature (climdiv-tmpccy, file of 7 December 2026)",
        "date": "Monthly averages over 2015–2024",
    },
    {
        "key": "safety",
        "column": "injury_deaths_per_100k",
        "label": "Safety",
        "unit": "injury deaths per 100,000 residents",
        "short_unit": "deaths per 100,000",
        "fmt": "{:.0f} per 100k",
        "higher_is_better": False,
        "color": "#B5446E",
        "what": "Deaths from injuries per 100,000 residents: homicides, suicides, traffic crashes, "
                "drug overdoses, falls, and other injuries (County Health Rankings measure "
                "'Injury Deaths'). Fewer is safer. CHR's 2025 file no longer includes a violent "
                "crime rate, so this is the broadest county-level safety measure available.",
        "source": "County Health Rankings & Roadmaps, University of Wisconsin Population "
                  "Health Institute (analytic data file, version 3), from CDC death records",
        "date": "2025 release",
    },
    {
        "key": "disasters",
        "column": "disasters_since_2015",
        "label": "Disaster risk",
        "unit": "federal disasters declared since 2015",
        "short_unit": "disasters since 2015",
        "fmt": "{:.0f} disasters",
        "higher_is_better": False,
        "color": "#8D6346",
        "what": "The number of separate federal disaster or emergency declarations covering the "
                "county, such as hurricanes, floods, wildfires, severe storms, and winter storms. "
                "COVID-19 ('Biological') declarations are left out because they covered nearly "
                "every county. Fewer is better.",
        "source": "FEMA OpenFEMA Disaster Declarations Summaries (course snapshot of 26 October 2026)",
        "date": "Declarations from 7 January 2015 to 17 October 2026",
    },
]

BY_KEY = {f["key"]: f for f in FACTORS}
KEYS = [f["key"] for f in FACTORS]


# For captions: "lower rent, safety deaths, and disasters; higher for the others".
LOWER_IS_BETTER = [f["key"] for f in FACTORS if not f["higher_is_better"]]
DIRECTION_NOTE = ("lower is better for rent, injury deaths (safety), and disasters; "
                  "higher is better for the others")


def fmt(key, value):
    """Format one factor value with its unit, or a dash when blank."""
    if value is None or value != value:  # NaN check
        return "–"
    return BY_KEY[key]["fmt"].format(value)
