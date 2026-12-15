# Methodology: Caffeine vs. alcohol

This page estimates what was spent on alcohol and coffee in New York City in 2022, shows when bars and coffee places are open, and estimates how many jobs depend on each. `build.py` collects everything and writes `data.json`, which the page reads.

## Alcohol sales, 2022

Source: the [2022 Economic Census](https://www.census.gov/programs-surveys/economic-census.html), through the Census Bureau's data service. Two tables are used:

- `ecnbasic`: total sales by type of business for the city's five counties.
- `ecnnapcsind`: what each type of business sold, by product. It is published for states and the nation, not for cities.

For each type of business:

    city alcohol estimate = city sales × (statewide alcohol sales ÷ statewide total sales)

Product lines counted as alcohol are 7000050000 (served for immediate consumption) and 5000300000 (sold to take home). Concession and food service contractors also use 7000055009 (alcohol under long-term contract), and caterers use 7000060015 (alcohol for catered events) and 7000055009.

| Group | Business types (industry code) | Estimate |
|---|---|---|
| Bars and restaurants | Bars and nightclubs (722410), full-service restaurants (722511), limited-service restaurants (722513), coffee and snack shops (722515) | $4.75 billion |
| Venues, hotels and events | Arts, entertainment and recreation (71), food service contractors, including concessions (722310), hotels (721110), caterers (722320), social and civic clubs (813410), movie theaters (512131) | $788 million |
| Stores | Liquor stores (445320), supermarkets and other grocers (445110), convenience stores and vending (44513), warehouse clubs and other general merchandise (455), gas stations with stores (457110), pharmacies (456110), specialty food shops (4452) | $2.93 billion |
| Sellers with no employees | See below | $107 million |
| All | | $8.58 billion |

**Figures the Census Bureau withholds.** The bureau leaves a county's figure blank when it could reveal an individual business's sales. Where a broader category is published, it is used instead:

- Hotels outside Manhattan use all lodging (721) in those boroughs, which is nearly all hotels.
- Convenience stores use convenience stores and vending together (44513), which is published for all five boroughs.
- Warehouse clubs, department stores and general stores outside Manhattan use all general merchandise (455). In Manhattan, department stores would distort that category, so only its other general stores (455219) are counted, and its warehouse clubs and department stores are missing.
- Movie theaters leave out the Bronx and Staten Island. Their alcohol share is national, because no state share is published.

**Sellers with no employees.** The Economic Census covers businesses with paid employees. [Nonemployer Statistics](https://www.census.gov/programs-surveys/nonemployer-statistics.html) for 2022 adds self-employed sellers, based on sales reported on tax returns. Their sales are multiplied by the same alcohol shares: bars (7224), full-service restaurants (722511), coffee and snack shops (722515), liquor stores (4453), and grocery and convenience stores (4451). Carts, trucks and caterers (7223) use the national share for mobile food. Sales that weren't reported aren't included.

Assumptions and limits:

- The method assumes city businesses sell the same mix as the same type of business statewide. City businesses make up a large part of each state total, but their mix could differ.
- The assumption is weakest for arts, entertainment and recreation, where Broadway, team offices, gyms and golf courses share one statewide alcohol percentage, and for food service contractors, which include company cafeterias and airline caterers.
- Cafeterias and a few other types with very small or unreliable alcohol figures are left out. So are brewery, winery and distillery taprooms, which have no published city sales, and alcohol shipped from outside the city.
- Product figures are estimated from a sample. Sampling error on the alcohol total is about $110 million (one standard error, treating each row as independent). Uncertainty from the same-mix assumption is larger and can't be measured with these tables.

As a check, the $2.12 billion estimated for liquor stores with employees in 2022 is close to the $2.05 billion and $1.98 billion in taxable sales New York State reports for the tax years that began in March 2021 and March 2022.

The city also has its own excise tax on beer and liquor. No published breakdown of the volume taxed in the city was found, so it isn't used as a check.

## Coffee sales, 2022

The Economic Census has no separate line for coffee. The low and high figures bracket it:

- **Low, $1.58 billion:** prepared drinks without alcohol at coffee and snack shops ($1.14 billion), plus coffee for home ($438 million).
- **High, $3.38 billion:** the low figure plus all prepared drinks without alcohol at bars, restaurants, carts and food trucks ($1.81 billion).

Prepared drinks without alcohol are product lines 7000025006, 7000025012, 7000025018, 7000025024 and 7000025033, with the same city-sales-times-share method. Both figures include sellers with no employees.

Coffee for home is the average U.S. household's spending on coffee in 2022 ($130, Bureau of Labor Statistics series `CXUCOFFEELB0101M`, the latest year available in that series) times the city's 3,373,039 households (2022 American Community Survey, table B11001). It assumes city households spend the national average.

The two figures are reasonable brackets, not firm limits. The low one includes tea, juice and soda sold at coffee shops, and both leave out cups of coffee from delis, groceries, convenience stores, hotels, arenas and caterers, because those sales are left blank or combined with food. Carts run by businesses with employees are also left out of the coffee figures; their sales are small in this census.

Bottled drinks without alcohol from stores (5000250000) are reported separately and not counted as coffee. They come to $2.07 billion, including water and juice.

## Opening hours

Source: the data file behind [Open Sign](https://joshgreenman1973.github.io/nyc-open-sign/), which comes from OpenStreetMap listings with posted hours. The file used here is dated Dec. 8, 2026.

Bars are listings tagged as bars. OpenStreetMap listings in the file don't separate coffee places from other food places, so coffee places were picked by words in their names (coffee, café, espresso, tea, matcha and several chains), leaving out names that include words such as bar, pub, restaurant or grill. The exact patterns are in `build.py`. Some coffee shops are missed and some cafés that are mainly restaurants are included.

Each curve is the share of listed places open at the start of each half-hour. Places without posted hours aren't included. Opening hours don't measure sales.

## Jobs tied to alcohol and coffee, 2025

Bars and coffee shops aren't the only places where jobs depend on these drinks, so jobs are divided the same way as sales:

    jobs tied to alcohol = city jobs in a business type × (statewide alcohol sales ÷ statewide total sales)

City jobs are 2025 annual averages from the [Quarterly Census of Employment and Wages](https://www.bls.gov/cew/), private employers. The shares are the 2022 ones used for sales, the latest available. The business types match the sales table, with two exceptions: hotels use all lodging (721) in every borough, and general stores in Manhattan use all general merchandise (455).

| | Jobs |
|---|---|
| Alcohol | 54,500 |
| Full-service restaurants, included above | 29,100 |
| Bars and nightclubs, included above | 12,300 |
| Coffee, low: drinks at coffee and snack shops, plus home coffee | 13,600 |
| Coffee, high: the low figure plus other prepared drinks without alcohol | 30,400 |

Jobs tied to home coffee are home coffee sales divided by supermarkets' sales, times supermarkets' jobs, or about 1,300.

Assumptions and limits:

- A dollar of drinks is assumed to take as much work to sell as a dollar of anything else the business sells. The true figure could be higher or lower. Serving a drink may take less labor than cooking a meal, but a restaurant that needs its alcohol sales to stay open depends on them for all its jobs.
- The 2022 sales shares may have changed by 2025, and the city mix may differ from the state's.
- Staten Island's figures are withheld for food service contractors, caterers and social clubs, and the Bronx's for movie theaters, so those rows are slightly low.
- Self-employed workers aren't counted. Neither are suppliers: beer, wine and liquor wholesalers (4248) had about 6,600 jobs outside Staten Island, where the figure is withheld, and some of that work serves customers outside the city. Coffee wholesalers are combined with other grocery wholesalers. Figures for breweries, distilleries and coffee roasters are withheld in several boroughs.
- Counting every job at bars, liquor stores and coffee shops, not just the share from drinks, gives 58,400 for alcohol and 33,900 to 50,700 for coffee.

## Jobs and pay at bars and coffee shops

Source: the [Quarterly Census of Employment and Wages](https://www.bls.gov/cew/), private employers, annual averages for the five counties added together. Average pay is total wages divided by average jobs. A job counts the same whether it's full- or part-time. Staten Island's coffee and snack shop figures were withheld for 2017 and 2019 through 2024, so those years are slightly low. The chart starts in 2015 because the Bronx figure for 2014 was withheld.

## Taxable sales

Source: [New York State taxable sales and purchases](https://data.ny.gov/d/ny73-2j3u), jurisdiction "NY CITY," industry groups 7224 (bars) and 4453 (liquor stores). Tax years run from March through February. Only years with all four quarters are shown. Figures aren't adjusted for inflation.

## Other figures

- Square's shares of bar transactions come from its [Sept. 3, 2026, release](https://squareup.com/us/en/press/summer-spritz). They cover only businesses that use Square.
- The household survey figure is $851 per household on alcohol across 7.02 million households in the New York metropolitan area in 2023–24, from the [Bureau of Labor Statistics](https://www.bls.gov/regions/midwest/data/consumerexpenditures_selectedareas_table.htm).

## Rebuilding

    CENSUS_API_KEY=your_key python3 build.py

The script stops with an error if a source is unreachable, an alcohol line is withheld or the total falls outside a plausible range. The page has no scheduled refresh. Several sentences on the page describe specific years and need a reread after any rebuild.
