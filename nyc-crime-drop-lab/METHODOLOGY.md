# New York City crime drop lab: methodology

An experiment. It has not been peer reviewed. Live page: https://joshgreenman1973.github.io/experiments/nyc-crime-drop-lab/

This file lists every source, assumption, calculation and exclusion behind the page, and the commands that rebuild it.

## Question

How far did New York City's homicide, robbery and violent crime rates fall below those of comparable big cities after 1990? The method measures the size and timing of the divergence. It cannot divide the divergence among causes.

## Sources

| Data | Source | File in this folder |
|---|---|---|
| Police-reported homicide, robbery and violent crime, and population, by city, 1975 to 2015 | FBI Uniform Crime Reports, compiled by The Marshall Project: https://github.com/themarshallproject/city-crime | `data/ucr_crime_1975_2015.csv` |
| Deaths by cause and city of residence, 1979 to 2001 | National Center for Health Statistics multiple-cause-of-death files, CSV copies posted by the National Bureau of Economic Research: https://data.nber.org/mortality/ | `data/cdc/agg_YYYY.csv` (tallies only), `data/cdc/city_homicides_1979_2001.csv` |
| Place and county codes | Census Bureau 2000 gazetteer: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/places2k.zip | downloaded at build time |
| New York City sworn officers, 1990 and fiscal year 2000 | Vital City: https://www.vitalcitynyc.org/articles/what-new-yorkers-should-know-about-nypd-staffing | none; figures are typed into the page |
| Sworn officers and population served, cities of 250,000 or more, 1990 and 2000 | Bureau of Justice Statistics, Police Departments in Large Cities, 1990-2000: https://bjs.ojp.gov/content/pub/ascii/pdlc00.txt | none; figures are typed into the page |
| Police elasticities | Chalfin and McCrary, https://www.nber.org/papers/w18815 ; Evans and Owens, https://doi.org/10.1016/j.jpubeco.2006.05.014 | none |

## Panel

- City-years 1975 to 2005. Rates per 100,000 residents. In log mode each series is the natural log of its rate.
- Excluded: county police departments, the national total, and Louisville (its department merged with the county's in 2003). That leaves 58 cities; 54 had 250,000 or more residents in 1990.
- City-years with fewer than 12 months of reports are filled by straight-line interpolation in the chosen scale. The page lists them under "Data notes."
- Population smoothing (on by default): the FBI's 1991 to 1999 populations are replaced with a straight line between the 1990 and 2000 counts, because the estimates carried forward from the 1990 census ran low for fast-growing cities. New York City: 7,429,263 estimated for 1999; 8,008,278 counted in 2000.
- Main settings: cities of 250,000 or more, 1975 to 2001, logs, smoothed populations, comparison starting in 1991 or in 1994. The page's headline uses the 1994 start. The 1991 start begins the year after New York City's crime peaked and depends more on which cities make up the twin (see the two checks below).

## Estimators

- Synthetic control (Abadie, Diamond and Hainmueller, https://doi.org/10.1198/jasa.2009.ap08746): weights w >= 0 that sum to 1 and minimise the squared distance between New York City and the weighted sum of the other cities before the start year. The gap is New York City minus the weighted sum.
- Demeaned synthetic control (Doudchenko and Imbens, https://www.nber.org/papers/w22791 ; Ferman and Pinto, https://doi.org/10.3982/QE1596): weights fitted to demeaned series; the gap is re-centred on its mean before the start year.
- Synthetic difference-in-differences (Arkhangelsky, Athey, Hirshberg, Imbens and Wager, https://doi.org/10.1257/aer.20190159): city weights with an intercept and ridge penalty zeta^2 = sqrt(T_post) * sigma^2, where sigma is the standard deviation of the comparison cities' year-to-year changes before the start year; year weights on the pre-period chosen to match the comparison cities' post-period average. The effect is the double difference.
- Offline only: augmented synthetic control, ridge version (Ben-Michael, Feller and Rothstein, https://doi.org/10.1080/01621459.2021.1929245), through `pysyncon.AugSynth` with the penalty chosen by cross-validation (`analysis/ascm.py`).

Code: `analysis/est.py` (Python, SciPy SLSQP) and `analysis/est_browser.js` (the page; accelerated projected gradient onto the simplex, up to 20,000 iterations).

## Inference

- Placebo tests: every other city is treated in turn as if it were New York City, with New York City removed from its comparison set.
- Rank: New York City's position among all cities on the average gap after the start year.
- Permutation p-value: the share of cities whose ratio of post-period to pre-period root mean squared prediction error is at least New York City's. With N cities the smallest possible value is 1/N.
- 95% permutation interval: every effect size theta for which |New York City's average log gap - theta| is no more extreme than the placebo cities' |average log gaps| (two-sided, p > 0.05). With 54 cities this is New York City's gap plus or minus the second-largest absolute placebo gap. A version based on the fit-error ratio was built and is not used: many cities fit almost perfectly before 1991, so their ratios become very large and the accepted set comes out empty or covers the whole grid. (`analysis/infer.py`)
- Synthetic difference-in-differences also gets the placebo standard-error interval from Arkhangelsky and co-authors.
- Multiple testing: Holm's adjustment across 3 crimes x 2 start years cannot go below 6/54 = 0.111. The joint test takes each city's worst rank across the six tests; p is the share of cities whose worst rank is at least as good as New York City's. (`analysis/joint_test.py`)

## Start year and comparison cities (`analysis/peak_pairs.py`)

- Peak-aligned placebo test. A comparison that starts in 1991 starts at New York City's peak, which can produce a gap by itself. Every city, New York City included, is compared from the year after its own peak: the year with the highest three-year centred average of the log rate between 1985 and 1995. The twin is fitted from 1975 through the peak year from every other city of 250,000 or more (New York City is left out of the other cities' twins), and the gap is averaged over the eight years from the start. Cities are ranked on that average. Result: other cities fall a median of 1% to 12% below their twins; New York City falls 32% to 38% below and ranks 2nd to 4th of 54, across 3 crimes and 3 estimators.
- Leave-two-out. For each of the 18 main estimates, every pair of cities carrying 2% or more of New York City's twin is left out together and the twin refitted. All 18 gaps stay at least 24% below zero. The largest change is homicide from 1991 under synthetic control: New Orleans and Washington, D.C., carry 33% of that twin, their homicide rates peaked in 1994 and 1991, and without them the gap moves from -47% to -29%. From 1994 the same estimate stays between -35% and -46% for every pair.

## Death-certificate homicides

- One record per death. `analysis/cdc_extract.py` streams each year's file and keeps only tallies of deaths and homicides by state, county and city of residence. Foreign residents are dropped.
- Homicide: underlying cause E960 to E969 (ICD-9, stored without the E) through 1998; X85 to Y09 and Y87.1 (ICD-10) from 1999. Deaths coded to terrorism (the Sept. 11, 2001, attacks) are not counted. National totals for 1999, 2000 and 2001 match the published counts (16,889, 16,765 and 17,386).
- Linking cities (`analysis/cdc_cities.py`): the files renumbered city codes around 1982 and 1994, and some county codes. Each city is anchored by its FIPS place code in 1994 to 2001; by its FIPS county and its rank by deaths among city codes in that county in 1982 to 1993; and in 1979 to 1981, when the files carry no FIPS codes, by the city code in the same county closest in deaths from all causes to the following year. New York City is the single code 33029, which covers all five boroughs. Honolulu uses the whole county, because its police department covers the county.
- Validation (`analysis/cdc_validate.py`): New York City's totals for 1979 to 2001 differ by 0.4% and the yearly series correlate at 0.999. Across the 51 cities used, the median absolute difference in totals is 6.8%.
- Dropped (death-record total outside 0.75 to 1.35 times the police total, or a coding break): Columbus (ratio 0.43), Las Vegas (0.60; the police department covers much of Clark County), Arlington, Texas (1.38), Salt Lake City (coding jumps 24% in 1993).
- Set to missing and filled: Aurora and Mesa in 1979 to 1981 (not coded as cities; filled with the 1982 value), Tucson in 1999 to 2001 (city coding jumps 43% in 1999; filled with the 1998 value).
- Rates use the same population series as the police-data panel.
- With a 1979 start there are 12 pre-period years and 50 comparison cities, and synthetic control's fit error before 1991 is 0.3%. A fit that close carries a risk of overfitting; synthetic difference-in-differences (fit error 4.8%) is the more cautious reading on this panel.

## Police headcount arithmetic

- New York City: 32,451 officers / 7,322,564 residents in 1990 = 443 per 100,000; 40,280 / 8,008,278 in 2000 = 503; a rise of 13.5%.
- Other cities of 250,000 or more: (130,242 - 32,451) / (45.0 million - 7.32 million) = 260 per 100,000 in 1990; (152,858 - 40,280) / (49.4 million - 8.01 million) = 272 in 2000; a rise of about 4.8%. The bureau's 1990 figures combine New York City's transit and housing police with the police department.
- Share of a gap explained by a cause = elasticity x ln((1 + change in New York City) / (1 + change elsewhere)), divided by the log gap. Against the homicide gap from 1994 (synthetic control, -38.6%), this is 8% at -0.5 (Chalfin and McCrary's -0.47 for crime weighted by cost, rounded), 11% at -0.67 (their murder estimate) and 14% at -0.84 (Evans and Owens's murder estimate, as tabulated by Chalfin and McCrary). Levitt's 45% growth in the police force from 1991 to 2001 is a count of officers; the page uses officers per resident, with the transit and housing police in both years.
- Assumptions: elasticities from year-to-year studies carry over to a decade; log effects add; the remainder includes estimation error.

## Results files

| File | Script | Contents |
|---|---|---|
| `analysis/results/main_results.json` | `analysis/run_main.py` | 3 crimes x 2 start years x 3 estimators, for 54 and 58 cities: gap, rank, p-values, intervals, 1993 rank; Holm |
| `analysis/results/cdc_results.json` | `analysis/run_cdc.py` | The same on death-certificate homicide, and on police counts for the same cities and years |
| `analysis/results/joint_test.json` | `analysis/joint_test.py` | Worst-rank joint test |
| `analysis/results/sdid_check.json` | `analysis/sdid_check.py` | Comparison with azcausal and the California Proposition 99 benchmark |
| `analysis/results/ascm.json` | `analysis/ascm.py` | Augmented synthetic control with placebos |
| `analysis/results/peak_pairs.json` | `analysis/peak_pairs.py` | Peak-aligned placebo test; leave-two-out over the twin's cities |
| `data/spec_curve.json` | `analysis/spec_curve.py` (writes `spec.json`; this is a copy) | 540 specifications |

`analysis/build_site.py` fills the page's two results tables from these files and stops if the main figures quoted in the page's text do not match them.

## Checks without scripts in this folder

These were run in an earlier offline session. Their results are quoted on the page and their scripts are not in this folder: the comparison of the synthetic control solver with `pysyncon`; placebo precision at 6,000 against 20,000 iterations; placebo standard errors restricted to cities over 500,000 or 700,000; conformal inference; the count of years in which New York City was outside the other cities' range; and matrix completion. Three more can be repeated in the page's explorer: the placebo in time (start in 1986 or 1988, follow through 1990), leaving out Buffalo and Newark, and leaving out Chicago.

## Limitations

- One treated city. Rank-based p-values cannot fall below 1/54, and the 95% intervals are wide: 10 of the 18 main intervals reach zero, 7 of the 9 for the 1994 start. The comparison cities' gaps include the noise of small homicide counts, so the intervals are wider than New York City's own uncertainty.
- Start year. The 1991 start begins at New York City's peak; part of that gap is recovery from the peak (peak-aligned test above).
- No covariates. The twin is matched only on each crime's own history, so a local economic or demographic shift particular to New York City would sit inside the gap.
- No property crime and no annual police counts by city in this dataset.
- Robbery and violent crime rest on police reports. Downgrading after 1994 would exaggerate those gaps, and no independent city-level record is used to test it. Homicide is checked against death certificates.
- Synthetic control weights are not unique; near-identical fits can move the homicide estimate by a couple of percentage points.
- The 540 specifications share data and are not independent tests.
- Death certificates begin in 1979 here. The 1975 to 1978 files use ICD-8 and a different layout and were not built.

## Rebuild

```
python3 analysis/baseline.py
# then: python3 analysis/cdc_concat.py; python3 analysis/cdc_split.py; python3 analysis/run_cdc_split.py; python3 analysis/coding_checks.py; python3 analysis/start_scan.py (about 18 minutes)
seq 1979 2001 | xargs -P 6 -I{} sh -c 'curl -s https://data.nber.org/mortality/{}/mort{}.csv.zip | funzip | python3 analysis/cdc_extract.py {} > data/cdc/agg_{}.csv'
python3 analysis/cdc_concat.py
curl -s -o data/cdc/places2k.zip https://www2.census.gov/geo/docs/maps-data/data/gazetteer/places2k.zip && unzip -o -q data/cdc/places2k.zip -d data/cdc/
python3 analysis/cdc_cities.py && python3 analysis/cdc_validate.py
python3 analysis/run_cdc.py && python3 analysis/run_main.py && python3 analysis/joint_test.py
python3 analysis/sdid_check.py && python3 analysis/ascm.py && python3 analysis/peak_pairs.py
python3 analysis/page_data_v2.py
python3 analysis/build_site.py     # writes index.html from site_template.html
python3 analysis/build_artifact.py <house.css> <out.html>   # self-contained copy for the claude.ai artifact
```

Needs Python 3 with `pandas`, `numpy`, `scipy`, `pysyncon` and `azcausal`.

## AI caution

The question and the direction of the work are the author's. The statistical analysis, the code, the page and its text were produced by Anthropic's Claude under that direction. The risks of using AI remain, and reports of errors are welcome.

## Crack pool

The "crack by 1986" pool comes from a published list of cities. Fryer, Heaton, Levitt and Murphy (Economic Inquiry, 2013, https://doi.org/10.1111/j.1465-7295.2012.00506.x) built a yearly city crack index for 1980 to 2000, which would be a better basis. Their public city file cuts names to the first word ("SAN", "NEW", "ST."), so cities sharing a first word can't be matched to this panel, and the swap was not made. It is listed as open in HANDOFF.md.

## Homicide by weapon and victim age (`analysis/cdc_split.py`, `analysis/run_cdc_split.py`)

`cdc_extract.py` also counts, for each state, county and city of residence, homicides with a gun (ICD-9 E965.0 to E965.4, stored 9650 to 9654, through 1998; ICD-10 X93 to X95 from 1999) and homicides of victims aged 15 to 24 (NCHS 12-group age recode 04). Re-extracting all 23 years left every earlier column identical. `cdc_split.py` sums the new counts over the same records that `cdc_cities.py` linked to each city and year, and stops unless each city-year's all-cause deaths and homicides match `city_homicides_1979_2001.csv` exactly; all 1,357 do. Output: `data/cdc/city_homicides_split_1979_2001.csv`.

`run_cdc_split.py` fits the death-certificate main specification (51 cities, 1979 fit start, smoothed populations) separately to gun, non-gun and ages 15 to 24 homicide rates, with in-space placebos and test-inversion intervals. Results: `analysis/results/cdc_split_results.json`. Gun homicide: New York City 48% to 57% below its twin, rank 1 or 2 of 51; non-gun: 9% to 19%, rank 11 to 18; ages 15 to 24: 40% to 49%, rank 3 to 6. Two of six gun intervals and none of six non-gun intervals exclude zero. Rates for ages 15 to 24 are per resident of all ages because the panel has no population by age. The interval search runs from -1.5 log points (-78%), so a lower bound of -78% means the interval reaches the edge of the grid.

Among the 22 cities of 500,000 or more (keys `big|...` in the same results file), the gun gap is 42% to 47% (rank 1 to 3) and the non-gun gap -6% to +9% (rank 8 to 17), so the non-gun result is not an artifact of small-city noise. The gun and non-gun gaps decompose the total homicide gap rather than test it again (guns were 72% of New York City's homicides in 1990). These splits were run after the main estimates.

## Coding checks (`analysis/coding_checks.py`)

`cdc_extract.py` also counts homicides by unspecified means (ICD-9 E968.9, ICD-10 Y09), deaths of undetermined intent (ICD-9 E980-E989, ICD-10 Y10-Y34), suicides (ICD-9 E950-E959, ICD-10 X60-X84, Y87.0) and firearm suicides (ICD-9 E955.0-E955.4, ICD-10 X72-X74); `cdc_split.py` carries them through the same city links. Results in `analysis/results/coding_checks.json`:

- New York City deaths of undetermined intent, 1990 to 2001: 61 to 111 a year, no rise as homicides fell. Counting every one in 1990 and 1998 as a homicide changes the 1990-98 decline from 70% to 67%.
- Homicides by unspecified means, 1990 to 2001: 28 to 69 a year.
- Firearm share of suicides (Azrael, Cook and Miller, https://www.nber.org/papers/w8570, validated mainly for states and large counties): New York City 23% (1989-91) to 19% (1999-2001); its relative fall ranks 13th of 55 cities.
- The files show a shift in New York City around 1989: undetermined-intent deaths ran 239 to 570 a year in 1979-88, and suicides rose from 197 in 1987 to 547 in 1989. Homicide counts show no break. The cause of the shift was not found.

## Start-year scan (`analysis/start_scan.py`)

For each start year from 1987 to 1997, twins for New York City and every placebo city are fitted from 1975 (1979 for death certificates) through the year before, and the gap is averaged over the start year and the next three, so every start year is judged on a four-year window. Synthetic control and synthetic difference-in-differences. New York City first ranks in the top five of 54 for windows starting in 1990 (violent crime), 1991 (robbery) and 1991 or 1993 (homicide; 1993 on death certificates). The 1990-93 window ranks 5th for violent crime, 7th to 9th for robbery and 15th to 25th for homicide. Results: `analysis/results/start_scan.json`.
