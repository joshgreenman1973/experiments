# Hate crimes in New York City: methodology

## Source

- **NYPD Hate Crimes**, NYC Open Data, dataset `bqiq-cu78`.
  Page: https://data.cityofnewyork.us/Public-Safety/NYPD-Hate-Crimes/bqiq-cu78/about_data
  API: `https://data.cityofnewyork.us/resource/bqiq-cu78.json`
  The dataset holds hate crime incidents the NYPD has confirmed. The department updates it quarterly.
- **Police Precincts**, NYC Open Data, dataset `y76i-bdw7`, for the map boundaries.

The page asks the API for the full table every time it loads:

```
https://data.cityofnewyork.us/resource/bqiq-cu78.json?$limit=50000&$order=full_complaint_id&$select=full_complaint_id,record_create_date,complaint_year_number,month_number,complaint_precinct_code,county,law_code_category_description,offense_description,pd_code_description,bias_motive_description,offense_category,arrest_id,arrest_date
```

If that request fails or times out after 12 seconds, it uses `data/hate_crimes.json`, a saved copy made by `scripts/build_snapshot.py`. The page footer says which one it is showing.

## Counting

**One hate crime = one complaint ID.** The published file has one row per complaint and arrest. A complaint with three arrests appears three times. On Dec. 1, 2026, the file had 4,575 rows and 4,217 distinct complaint IDs; 262 complaints appeared more than once. Every count on the page is of distinct `full_complaint_id` values. When rows for one complaint repeat, the page keeps the first row's fields (the duplicates differ only in arrest ID and arrest date).

**Dates are report dates.** Each complaint is placed in the month of `record_create_date`, the date the report was filed, not `complaint_year_number`/`month_number`, the date the incident happened. This matches how the NYPD reports its own crime statistics. On Dec. 1, 2026, 47 complaints were filed in a later year than the incident; a few concern incidents from 2015, 2016 and 2018.

**The headline comparison.** The finding compares the latest year's count through the latest month in the file against the average for the same months of the three years before. On Dec. 1, 2026: 480 complaints from January to September 2026 against an average of 453 for January to September of 2023, 2024 and 2025 (412, 535 and 411). (480 − 452.7) ÷ 452.7 = 6 percent. The page recomputes this from whatever data it loads.

**Same months each year.** The "Who was targeted" table cuts every year to January through the latest month in the file by default, so a partial year is not set beside full ones. A button switches to full calendar years.

**Kinds of bias** are the NYPD's `offense_category` field. Age (5 complaints) and disability (2) are combined as "Age or disability." Specific motives are `bias_motive_description`, renamed into plain words (for example, `ANTI-MALE HOMOSEXUAL (GAY)` becomes "Anti-gay (male)"). The NYPD files anti-Asian bias under race or color.

**Offense groups** are built from the NYPD's `pd_code_description` and `offense_description`:

| Group | Rule |
|---|---|
| Aggravated harassment, 1st degree | PD code starts "AGGRAVATED HARASSMENT 1" |
| Aggravated harassment, 2nd degree | PD code starts "AGGRAVATED HARASSMENT 2" |
| Criminal mischief and graffiti | offense starts "CRIMINAL MISCHIEF" |
| Felony assault | offense is "FELONY ASSAULT" |
| Assault, 3rd degree | PD code "ASSAULT 3" or "OBSTR BREATH/CIRCUL" |
| Menacing and threats | PD code contains MENACING, TERRORISTIC or TERR |
| Robbery | offense "ROBBERY" |
| Larceny | offense contains LARCENY |
| Harassment | offense "HARRASSMENT 2" |
| Everything else | anything not matched above |

Rules are applied in that order. Felony, misdemeanor and violation come from `law_code_category_description`.

**Arrests.** A complaint counts as having an arrest if any of its rows has an `arrest_id`. Arrest share = complaints with an arrest ÷ all complaints in the group. Arrests can follow a report by months, so shares for recent periods will rise as cases close. On the "By motive" list, motives with fewer than 20 complaints under the current filters are left out.

**Boroughs** come from the `county` field (New York = Manhattan, Kings = Brooklyn, Richmond = Staten Island). On the map, a precinct's borough comes from its number (1 to 34 Manhattan, 40 to 52 the Bronx, 60 to 94 Brooklyn, 100 to 115 Queens, 120 to 123 Staten Island).

## Map

The file gives a precinct, not an address or coordinates, so the precinct is the finest geography available. Counts are raw, not adjusted for population: precincts in Midtown and other busy districts draw far more people by day than live there, and no population figure handles that well. Shading uses five classes cut at the 20th, 40th, 60th and 80th percentiles of precincts with at least one complaint under the current filters; precincts with none are shown in the background gray.

Precinct boundaries were simplified with `scripts/build_precincts.py` (Douglas-Peucker, tolerance 0.00025 degrees, about 25 meters, coordinates rounded to four decimals).

## Limits

- Only confirmed hate crimes are in the file. Incidents the NYPD investigated and did not confirm as bias-motivated are not.
- No victim or suspect details, no addresses, no case outcomes beyond whether an arrest was made.
- The NYPD can reclassify complaints after the fact, so counts for past months can change between updates.
- The file starts with reports filed in January 2019.

## Reproducing

```
python3 scripts/build_snapshot.py data/hate_crimes.json
curl -L "https://data.cityofnewyork.us/api/geospatial/y76i-bdw7?method=export&format=GeoJSON" -o precincts_raw.geojson
python3 scripts/build_precincts.py precincts_raw.geojson data/precincts.geojson
```

Both scripts use only the Python standard library.
