# Brief: New York City against the 10 largest U.S. cities

Today is Thursday, December 10, 2026. The site is New York City Explainer (https://joshgreenman1973.github.io/experiments/nyc-explainer/), an experiment in translating Matt Moog's chicagoexplainer.com to New York City. Chicago Explainer has a benchmarks page comparing Chicago with the nation's 10 largest cities on about 15 measures (https://chicagoexplainer.com/data/benchmarks/us-cities). We are building the New York City version from primary data, pulled and computed by a script so anyone can rerun it. **Do not copy figures from Chicago Explainer.** You may read its method notes to see which sources it used.

## Deliverables

1. `build/fetch_benchmarks.py`: a script that downloads each primary source, computes every value and writes `data/benchmarks.json`. It must be rerunnable. Cache downloads in `build/cache/bench/` (gitignored). Standard library plus PyMuPDF (`import fitz`) only.
2. `data/benchmarks.json` in this format:

```json
{
  "as_of": "December 2026",
  "cities": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "Fort Worth"],
  "groups": [
    {"name": "People and place", "measures": ["population", "land_area", "density", "foreign_born"]}
  ],
  "measures": [
    {
      "id": "population",
      "label": "Population",
      "unit": "residents",
      "year": "July 1, 2025",
      "better": null,
      "per_resident": false,
      "format": "int",
      "values": {"New York": 8478072, "Los Angeles": 3820914},
      "source_name": "U.S. Census Bureau, Vintage 2025 city and town population estimates",
      "source_url": "https://www2.census.gov/...csv",
      "method": "Exactly how the value was computed, including table, column and any division.",
      "note": "What a reader must know to compare fairly."
    }
  ],
  "facts": []
}
```

`better` is "high", "low" or null (null where better is not obvious, like population or rent). `format` is one of int, dec1, dec2, pct1, usd. Put a value of null for a city where the source has no figure, and say why in `note`.

`facts` may hold a few fact records (same format as issue facts: id, claim, value, as_of, publisher, title, url, quote, notes) for figures that come from text documents rather than data files, such as a homicide count in a police department's year-end release. Each needs a verbatim quote that is on the fetched page.

## The ten cities

Confirm from the Census Bureau's Vintage 2025 city population estimates which ten incorporated places were largest on July 1, 2025, and use that list in that order. Use city limits throughout (Census "place"), and say where a source uses a different geography (metro area, county, police jurisdiction, transit agency service area).

## Measures (do as many as you can source cleanly; 12 or more is the target)

People and place
- Population, July 1, 2025 (Census Vintage 2025 SUB-EST2025 file)
- Land area in square miles (2020 Census Gazetteer, places)
- Residents per square mile (population ÷ land area)
- Foreign-born share (American Community Survey 2024 1-year, B05002)

Economy
- Median household income, 2024 (ACS 1-year B19013)
- Adults 25+ with a bachelor's degree or higher, 2024 (ACS 1-year B15003)
- Poverty rate, 2024 (ACS 1-year B17001 or S1701)
- Unemployment rate, 2025 annual average, city if available (BLS Local Area Unemployment Statistics has city series for large cities; else metro, and label it)

Housing
- Median gross rent, 2024 (ACS 1-year B25064)
- Renter households paying 30% or more of income on rent, 2024 (ACS 1-year B25070)
- Homeownership rate, 2024 (ACS 1-year B25003)
- New housing units authorized per 1,000 residents, 2025 (Census Building Permits Survey, annual place file)

Getting around
- Share of workers who commute by public transit, 2024 (ACS 1-year B08301)
- Transit trips per resident (Federal Transit Administration National Transit Database, unlinked passenger trips for the main transit agency, most recent full year; label which agency, and note riders come from the whole region)

Public safety
- Homicides per 100,000 residents, 2025. Sources: the Major Cities Chiefs Association year-end 2025 violent crime report if it exists, the FBI Crime Data Explorer, or each police department's official year-end count. Use one source for all ten if you can; say which in `method`. Rate uses the 2025 population.

Government
- City budget per resident, if you can find each city's adopted all-funds budget for its fiscal 2026 cleanly. Note that New York City's budget covers schools, county functions and more that other cities do not. Skip this measure if you cannot source all ten.

## Census API key

`api.census.gov` now requires a key. Read it at run time with `subprocess.run(["security", "find-generic-password", "-s", "CENSUS_API_KEY", "-w"])` or from the `CENSUS_API_KEY` environment variable. Never write the key into any file, URL saved to disk, `source_url`, `method` or output. In `source_url`, give the API call without the key parameter, or the table's data.census.gov page.

## Checks

- Print a table of every value when the script runs and eyeball it for implausible numbers (New York City's population near 8.5 million; its median household income near $80,000; Fort Worth's density far below New York's).
- Cross-check two or three values by hand against the source.
- Run `python3 build/verify.py benchmarks` if you added facts; fix anything it lists.

Reply in under 200 words: the ten cities, the measures you built (with years), any you skipped and why, and any value that needed judgment.
