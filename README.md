# Wish You Were Here: where should a finance graduate live?

A Streamlit website that ranks US counties for a new finance graduate. A short packing
quiz picks which of six factors matter to the visitor, sliders set how much each one counts,
and every county gets a fit score from 0 to 100. Visitors can explore the results on a county
map, read a ranking table, and compare any two counties side by side.

Built for FINN 43203, Financial Data Analytics I, Sam M. Walton College of Business,
University of Arkansas.

## Factors

| Factor | Measure | Better when | Source | Date |
|---|---|---|---|---|
| Rent | Typical monthly rent, $ | lower | Zillow Observed Rent Index (ZORI) | September 2026 |
| Job outlook | % change in employed residents | higher | USDA ERS county unemployment file (BLS LAUS) | 2018 to 2023 |
| Population growth | % change in residents | higher | US Census Bureau population estimates, Vintage 2024 | April 2020 to July 2024 |
| Fitness access | % of residents near a park or recreation facility | higher | County Health Rankings & Roadmaps | 2025 release |
| Education | % of adults aged 25–44 with some college | higher | County Health Rankings & Roadmaps | 2025 release |
| Comfortable weather | months whose average temperature is in the visitor's range | more months | NOAA nClimDiv county temperatures | 2015–2024 monthly averages |

The website's *How this works* page explains the quiz, the slider weights, the fit score, and the caveats.

## Files

- `app.py`: the entry point (`streamlit run app.py`)
- `views/`: the three pages (quiz, sliders and ranking; comparison; methodology)
- `lib/`: factor definitions, quiz, slider weights, weather, scoring, charts, theme, data loading
- `data_clean/county_table.csv`: one row per county (3,222), keyed by the 5-digit FIPS code as text
- `data_clean/counties_20m.geojson`: county outlines for the map (Census cartographic boundaries, 2024)
- `scripts/`: the scripts that rebuild both data files from the raw downloads (raw files are not in the repository)
