# Methodology: Where you can sit down (`nyc-where-to-sit`)

Version 3, Dec. 15, 2026. Rebuild with `python3 build_data.py` (add `--fetch` to re-download the sources).

## Sources (fetched Dec. 15, 2026; NYC Open Data unless noted)

| Dataset | ID | Used |
|---|---|---|
| Department of Transportation seating locations (CityBench benches and leaning bars) | [`esmy-s8q5`](https://data.cityofnewyork.us/Transportation/Seating-Locations/esmy-s8q5) | 5,909 records |
| Privately owned public spaces (Department of City Planning) | [`rvih-nhyn`](https://data.cityofnewyork.us/d/rvih-nhyn) | 217 of 392 with required seating |
| Pedestrian plazas (Department of Transportation) | [`5dck-9m6g`](https://data.cityofnewyork.us/d/5dck-9m6g) | 90 plaza points |
| Bus stop shelters (Department of Transportation) | [`t4f2-8md7`](https://data.cityofnewyork.us/d/t4f2-8md7) | 3,312 |
| Parks properties | [`enfh-gkve`](https://data.cityofnewyork.us/d/enfh-gkve) | 1,433 polygons |
| Benches tagged `amenity=bench` on [OpenStreetMap](https://www.openstreetmap.org/), via the Overpass API | © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | 19,161 |
| 2020 Neighborhood Tabulation Areas with 2020 census population, clipped to the shoreline | `raw/nta2020_clipped.geojson` | 197 residential neighborhoods |

## Credit for the park benches

NYC Parks publishes its properties, but no inventory of the benches in them. The park benches here were mapped by OpenStreetMap contributors, including the volunteers and fellows of [BetaNYC](https://www.beta.nyc/)'s [Mapping for Equity](https://www.beta.nyc/mapping-for-equity/) program, which began in 2023 to fill that gap. BetaNYC reports 2,203 benches mapped across 91 open spaces (its own total, undated). The download does not identify which benches came through the program. Anyone reusing `osm_benches.csv` or the OpenStreetMap part of `seats.json` must credit OpenStreetMap contributors and follow the Open Database License. Thanks to Noel Hidalgo of BetaNYC for pointing us to Mapping for Equity.

**OpenStreetMap benches.** The query covers a box around the city and returned 21,749 objects. Dropped: 2,442 outside the city, 18 marked private, no access or customers only, and 128 indoors. Of the 19,161 kept, 12,803 are in or within about 10 meters of a Parks property; 14,107 are recorded as having a back, 1,895 as having none and 3,159 have no back recorded. One object may be one bench, one section of a continuous run or a whole row. In the full download of 21,749, 305 (1.4 percent) are within 1 meter of another object and could be double entries. Spot check, Dec. 15, 2026: the 104 objects at Maria Hernandez Park in Bushwick, laid over the city's 2024 aerial photos, follow the plaza edge, paths and playground where benches would be. Of the 6,358 outside parks, 452 are within 15 meters of a DOT bench or 12 meters of a bus shelter and may be duplicates; they are kept, and duplicates do not affect walking times.

**Coverage.** 462 of the 1,433 parks of bench-likely types have at least one mapped bench: 106 of 275 in Manhattan, 40 of 270 in the Bronx, 153 of 421 in Brooklyn, 128 of 381 in Queens and 35 of 86 on Staten Island. The other 971 are in `data/parks_without_mapped_benches.csv`. One mapped bench does not make a park complete, and none mapped does not mean a park has no benches.

**DOT bench types** (`subtype` field): backed 2,173 (Backed 1.0: 1,194; Backed 2.0: 951; World's Fair: 28, assumed backed), backless 2,209 (Backless 2.0: 1,685; Backless 1.0: 524), leaning bar 634, unknown bench 21, blank 872. The installation year is the year in the site ID (`SEAT.YYYY…`). DOT's own seating page describes "over 2,600 benches and leaning bars," well under the 5,909 records in the dataset; the dataset is used as published.

**Parks** count as seating only for types where benches are close to certain: neighborhood parks, playgrounds, jointly operated playgrounds, community parks, flagship parks, triangles and plazas, malls, waterfront facilities, historic house parks and recreational fields and courts. Gardens, nature areas, strips, parkways, undeveloped land, cemeteries, lots and operations sites are left out.

## The four measures

- **Street seat:** a DOT bench (any type except leaning bar), a privately owned public space with required seating, or a DOT plaza.
- **Backed bench:** a DOT bench recorded as backed, or an OpenStreetMap bench tagged `backrest=yes`.
- **Any seat:** a street seat, a bus shelter, an OpenStreetMap bench, or the edge of an eligible park (sampled every 25 meters; anywhere inside the park counts as zero minutes).
- **Any seat, without guessing about parks:** the same, except that a park counts only where a bench has been mapped.

## Bench density by community district

Run `python3 build_density.py` after `build_data.py`. Output: `data/bench_density_by_community_district.csv` and `data/districts.geojson`.

- **Districts:** the 59 [Community District Tabulation Areas](https://data.cityofnewyork.us/d/xn3r-zk6y) the Department of City Planning drew from whole census tracts to approximate the community districts. Their populations are exact 2020 census counts and their land areas come with the file. The edges differ slightly from the official district lines. Twelve more areas (large parks, airports, Jamaica Bay) belong to no district and are not ranked; they hold 1,457 benches.
- **Benches:** 5,275 DOT benches (no leaning bars) plus 18,731 OpenStreetMap benches, 24,006 in all. 430 OpenStreetMap benches outside parks and within 15 meters of a DOT bench are dropped as probable duplicates.
- **Measures:** benches divided by land square miles, and benches per 10,000 residents.
- **Check:** counts, areas and rates were recomputed from the raw downloads with separate code. Bench totals and population (8,804,190) matched; areas matched within 0.4 percent; district counts differed only by benches on piers and one on a boundary. Against the official community district lines, 56 of the 59 districts kept their rank by square mile within three places. Longwood-Hunts Point and Fordham-Bedford Park-Norwood rank higher there and South Ozone Park-Howard Beach lower.
- **Limit:** the all-benches count measures mapping effort as well as benches. The DOT-only count does not depend on volunteers, but it leaves out parks.

## Walking time

The city is divided into 60-meter cells. Each cell gets the straight-line distance to the nearest seat of each kind, multiplied by 1.25 for the street grid and converted at 3 mph (25 minutes per straight-line mile). The page offers 2 mph as an alternative. For reference, the federal traffic-signal manual times crossings at 3.5 feet per second, about 2.4 mph, and the U.K. Department for Transport's Inclusive Mobility guidance recommends seats every 50 meters on pedestrian routes.

"Lived-in land" is any cell in a residential neighborhood (Neighborhood Tabulation Area type 0) outside a park. Shares are shares of that land, not of people.

## Results

| | Median minutes | Beyond 5 minutes | Beyond 10 minutes |
|---|---|---|---|
| Any seat | 2.2 | 15.1% | 2.5% |
| Any seat, without guessing about parks | 2.7 | 22.1% | 3.8% |
| Street seat | 4.1 | 41.6% | 17.4% |
| Backed bench | 4.8 | 48.2% | 15.1% |

Staten Island has the most lived-in land beyond 5 minutes: 37.4 percent for any seat, 46.9 percent without guessing about parks, 75.7 percent for a street seat and 67.0 percent for a backed bench. Manhattan has 0.1 percent beyond 5 minutes for any seat.

**The shift from backed benches.** Of DOT installs from 2012 to 2016 with a recorded type, 68.9 percent were backed (1,116 of 1,620). From 2023 to 2026 it was 23.2 percent (612 of 2,635). Another 872 installs from 2023 to 2026 have no type recorded (187 in 2023, 49 in 2024, 261 in 2025 and 375 in 2026); if every one were backed, the backed share would still be 42.3 percent.

## Changes from version 1

Version 1 left out bus shelters and parks; said 877 recent benches were missing both a type and a date when about 600 more had a type but no date; listed the wrong breakdown of the 877 by year; counted 177 residential neighborhoods instead of 197; offered a "zero backed benches" filter that matched no neighborhood; gave the wrong mix of seats for Midtown–Times Square; described plazas as polygons when they are points; called leaning bars "angled" with no source; and used three different citywide totals.

## Limits

Locations are as published and are not ground-truthed. Straight-line distance times a detour factor is an approximation of a walking route. Privately owned public spaces can close or restrict hours. Bus shelter benches are assumed, not recorded.

## Files

`raw/nta2020_clipped.geojson` is kept in the repository because the build needs it; the other raw downloads are re-created by `--fetch`.
