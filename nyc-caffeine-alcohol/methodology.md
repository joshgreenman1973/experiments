# Methodology: Caffeine vs. alcohol

This page estimates what was spent on alcohol and coffee in New York City in 2022, shows when bars and coffee places are open, and compares their jobs. `build.py` collects everything and writes `data.json`, which the page reads.

## Alcohol sales, 2022

Source: the [2022 Economic Census](https://www.census.gov/programs-surveys/economic-census.html), through the Census Bureau's data service. Two tables are used:

- `ecnbasic`: total sales by type of business for the city's five counties.
- `ecnnapcsind`: what each type of business sold, by product. It is published for states and the nation, not for cities.

For each type of business:

    city alcohol estimate = city sales × (statewide alcohol sales ÷ statewide total sales)

| Group | Business types (industry code) | Product lines counted as alcohol |
|---|---|---|
| Bars and restaurants | Bars and nightclubs (722410), full-service restaurants (722511), limited-service restaurants (722513), coffee and snack shops (722515) | 7000050000, alcohol served for immediate consumption |
| Venues, hotels and events | Arts, entertainment and recreation (71), hotels (721110) | 7000050000 |
| | Food service contractors, including concessions (722310) | 7000055009, alcohol under long-term contract |
| | Caterers (722320) | 7000060015, 7000055009 and 7000050000 |
| Stores | Liquor stores (445320), supermarkets and other grocers (445110), convenience stores (445131), gas stations with stores (457110), pharmacies (456110), warehouse clubs (455211) | 5000300000, retail alcohol |

Assumptions and limits:

- The method assumes city businesses sell the same mix as the same type of business statewide. City businesses make up a large part of each state total, but their mix could differ.
- The assumption is weakest for arts, entertainment and recreation, where Broadway, team offices, gyms and golf courses share one statewide alcohol percentage, and for food service contractors, which include company cafeterias and airline caterers.
- The Census Bureau withholds some county figures to protect individual businesses. Hotels cover Manhattan only. Convenience stores leave out the Bronx and Staten Island. Warehouse clubs cover Queens only. Nothing was filled in, so those rows are too low.
- Drinks served at liquor stores, groceries and convenience stores are left out. So is alcohol sold at department stores, specialty food shops, cafeterias and other small categories.
- The census covers businesses with paid employees.
- Product figures are estimated from a sample. Sampling error on the alcohol total is about $110 million (one standard error, treating each row as independent). Uncertainty from the same-mix assumption is larger and can't be measured with these tables.

As a check, liquor stores' estimated $2.11 billion for 2022 is close to the $2.05 billion and $1.98 billion in taxable sales New York State reports for the tax years that began in March 2021 and March 2022.

## Coffee sales, 2022

The Economic Census has no separate line for coffee. The low and high figures bracket it:

- **Low, $1.57 billion:** drinks without alcohol at coffee and snack shops ($1.13 billion), plus coffee for home ($438 million).
- **High, $3.34 billion:** the low figure plus all drinks without alcohol at bars, full-service restaurants and limited-service restaurants ($1.77 billion).

Drinks without alcohol are product lines 7000025006, 7000025012, 7000025018, 7000025024 and 7000025033, with the same city-sales-times-state-share method.

Coffee for home is the average U.S. household's spending on coffee in 2022 ($130, Bureau of Labor Statistics series `CXUCOFFEELB0101M`, the latest year available in that series) times the city's 3,373,039 households (2022 American Community Survey, table B11001). It assumes city households spend the national average.

The two figures are reasonable brackets, not firm limits. The low one includes tea, juice and soda sold at coffee shops, and both leave out coffee from street carts, groceries' prepared counters, convenience stores, hotels, arenas and caterers, because those sales are withheld or combined with food.

## Opening hours

Source: the data file behind [Open Sign](https://joshgreenman1973.github.io/nyc-open-sign/), which comes from OpenStreetMap listings with posted hours. The file used here is dated Dec. 8, 2026.

Bars are listings tagged as bars. OpenStreetMap listings in the file don't separate coffee places from other food places, so coffee places were picked by words in their names (coffee, café, espresso, tea, matcha and several chains), leaving out names that include words such as bar, pub, restaurant or grill. The exact patterns are in `build.py`. Some coffee shops are missed and some cafés that are mainly restaurants are included.

Each curve is the share of listed places open at the start of each half-hour. Places without posted hours aren't included. Opening hours don't measure sales.

## Jobs and pay

Source: the [Quarterly Census of Employment and Wages](https://www.bls.gov/cew/), private employers, annual averages for the five counties added together. Average pay is total wages divided by average jobs. A job counts the same whether it's full- or part-time. Staten Island's coffee and snack shop figures were withheld for 2017 and 2019 through 2024, so those years are slightly low. The chart starts in 2015 because the Bronx figure for 2014 was withheld.

## Taxable sales

Source: [New York State taxable sales and purchases](https://data.ny.gov/d/ny73-2j3u), jurisdiction "NY CITY," industry groups 7224 (bars) and 4453 (liquor stores). Tax years run from March through February. Only years with all four quarters are shown. Figures aren't adjusted for inflation.

## Other figures

- Square's shares of bar transactions come from its [Sept. 3, 2026, release](https://squareup.com/us/en/press/summer-spritz). They cover only businesses that use Square.
- The household survey figure is $851 per household on alcohol across 7.02 million households in the New York metropolitan area in 2023–24, from the [Bureau of Labor Statistics](https://www.bls.gov/regions/midwest/data/consumerexpenditures_selectedareas_table.htm).

## Rebuilding

    CENSUS_API_KEY=your_key python3 build.py

The script stops with an error if a source is unreachable, an alcohol line is withheld or the total falls outside a plausible range. The page has no scheduled refresh. Several sentences on the page describe specific years and need a reread after any rebuild.
