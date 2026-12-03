# NYC Crime Drop Lab: status after the December 2, 2026 work session

This is the working record: what was done to the original to-do list, every new result with the script behind it, and what is still open. The reader-facing description of sources, method and limits is `METHODOLOGY.md`. The original handoff written in claude.ai (design, data, estimators, first results) is not in this folder; a copy is at `~/Desktop/nyc_crime_drop_handoff.md` and in the history of branch `claude/nyc-crime-drop-handoff-10a06f`.

Live page: https://joshgreenman1973.github.io/experiments/nyc-crime-drop-lab/ (public since December 2, 2026, marked as an experiment). The private claude.ai artifact, https://claude.ai/artifact/44158dLjPhreUS3H6EsvXt, carries the same page; `analysis/build_artifact.py` writes its self-contained copy (stylesheet inline, data links pointed at the live page).

## Public page (version 4, December 2, 2026)

- `site_template.html` is the page: house style v5 (black ground, Helvetica Neue, Gloock title, `../house-style/house.css`), a sun-yellow "Experiment" band, the twin chart ahead of the controls, the stat tiles replaced by a sentence and a small table, and a y-axis-from-zero switch on the twin chart.
- `analysis/build_site.py` writes `index.html` from the template, `data/crime_data_v2.json`, `data/spec_curve.json`, `analysis/est_browser.js` and the results files. It builds the main-estimates and death-certificate tables from the results JSON and asserts the figures quoted in the prose against them.
- Copy rules applied: no first person, "New York City" spelled out, acronyms spelled out, no serial comma, sentence-case subject headings, curly quotes (run `~/.claude/skills/vital-city-voice/scripts/smartquotes.py site_template.html` after editing text), and every figure linked to its source, a results file or the "Calculations" paragraph.
- The old "Referee report" table is now "Robustness checks": standing questions, tests and results, without the history of what changed. That history stays in this file.
- Two defaults in the police-headcount calculator changed to match the arithmetic shown on the page: 13.6% to 13.5% (New York City) and 4.7% to 4.8% (other cities). The Bureau of Justice Statistics file says its 1990 figures combine the transit and housing police with the New York Police Department, so the earlier caveat about that was dropped.
- The Chicago data note now cites the break in the data itself (violent crime rate 877 per 100,000 in 1982, 2,011 in 1984, homicide flat) in place of an unsourced description.
- Removed from the folder: `page_v2.html`, `page_template.html` and `analysis/build_page_v2.py` (the claude.ai artifact build chain).
- Gallery: `project-overrides.json` gives the project a description, the "Crime & safety" section and polish "alpha".

## Page version 6 (December 3, 2026): after an economist's and a criminologist's review

- Headline now uses the 1994 start (30% to 43%, 1975 to 1993 fit). The 1991 start (37% to 49%) is reported with two caveats, and the explorer opens on 1994.
- New script `analysis/peak_pairs.py` -> `analysis/results/peak_pairs.json`:
  - Peak-aligned placebo test: every city compared from the year after its own peak (three-year centred average of the log rate, 1985 to 1995), eight-year average gap. Other cities: median -1% to -12%. New York City: -32% to -38%, rank 2nd to 4th of 54 (3 crimes x 3 estimators). Houston and Dallas match or beat it on homicide.
  - Leave-two-out over cities with 2% or more of the twin, all 18 main estimates: every gap stays at least 24% below zero. Homicide 1991 synthetic control: -47% -> -29% without New Orleans and Washington (33% of the twin; homicide peaks 1994 and 1991). Homicide 1994 synthetic control stays between -35% and -46%.
- New explorer button: leave out New Orleans and Washington.
- Objections rewritten on regression to the mean, overfitting and interpolation, the size of the uncertainty (small-count noise; one-sided p), the pre-1994 divergence (Houston and Dallas fell faster from 1990 to 1993), the reliability ranking of the three measures, and causes.
- `analysis/build_site.py` asserts every new figure in the text.

## Page version 5 (December 2, 2026)

- Explanations on hover, keyboard focus or tap: 45 definitions in one `GLOSS` table in `site_template.html`, attached to terms in the prose (dotted underline), every control, every row of the readout, the cells and headers of the main-estimates table, the readings in the robustness table and the three numbered events on the gap chart. A line under the estimator buttons always states what the selected estimator does.
- Chart readouts: each chart shows its values at the pointer. The gap chart names the nearest other city and counts how many cities were further below their twins that year. A click on a dot in the specification chart loads that specification in the explorer.
- Motion, all switched off under the reduced-motion setting: charts are revealed left to right when first seen, lines move to their new positions when a setting changes, the other cities' lines fade in as their fits finish, and the weight bars resize.
- The first chart tints the area between New York City and its twin and labels the final-year gap.
- Cities left out of the twin are listed under the weights and in the controls, each with a "Put back" button, plus "Put all back" when there are several.
- The jump bar stays at the top on wide screens and marks the current section.

## To-do list status

| # | Item | Status |
|---|---|---|
| 1 | Independent homicide data from death certificates | Done. Built at city level, not just county. |
| 2 | Independent Synthetic DiD check | Done. Matches; no change to the estimator. |
| 3 | Augmented synthetic control | Done offline, with full placebos. |
| 4 | Test-inversion permutation intervals | Done, and live in the page. The fit-error-ratio version in the original plan failed; a version based on the average gap is used. |
| 5 | Multiple-testing adjustment | Done. Holm is uninformative with 54 cities; a joint permutation test replaces it. |
| 6 | Wider donor pool (58 cities over 100,000) | Done. |
| 7 | Property crime and police counts (Kaplan's files on openICPSR) | Not done. openICPSR requires a signed-in account to download. |
| 8 | Covariates (age structure, poverty, unemployment) | Not done. |
| 9 | Robbery downgrading after 1994 | Not testable with these data; still disclosed on the page. |

## New results

All main-spec numbers: cities of 250,000+ in 1990, logs, smoothed population, 1975 to 2001 unless noted. Baseline numbers in the original handoff reproduce exactly (`analysis/baseline.py`).

### 1. Death-certificate homicide (to-do 1)

Source: National Center for Health Statistics multiple-cause-of-death microdata, 1979 to 2001, NBER's CSV copies at https://data.nber.org/mortality/. One record per death, about 2 million a year. `analysis/cdc_extract.py` streams each year (nothing but the tallies is stored) and counts deaths and homicides by state, county and city of residence. Homicide is underlying cause E960 to E969 (ICD-9, stored without the E) through 1998, and X85 to Y09 plus Y87.1 (ICD-10) from 1999. Foreign residents are dropped. National totals match NCHS's published counts for 1999, 2000 and 2001 (16,889, 16,765, 17,386; the 2001 figure excludes Sept. 11 deaths, which are coded as terrorism).

Linking cities (`analysis/cdc_cities.py`): NCHS renumbered its city codes twice (around 1982 and 1994) and some county codes too. Each city is anchored by FIPS place code in 1994 to 2001, by its FIPS county and its deaths-rank among city codes in that county for 1982 to 1993, and for 1979 to 1981 (no FIPS codes on file) by the city code in the same NCHS county closest in all-cause deaths to the next year. New York City is the single NCHS county code 33029, which covers all five boroughs. Honolulu uses the whole county, because the Honolulu police cover the county. Continuity of all-cause deaths was checked year to year.

Validation against police counts (`analysis/cdc_validate.py`): New York's death-certificate and police homicide totals for 1979 to 2001 differ by 0.4%, with year-to-year log correlation 0.999 (1990: 2,167 vs. 2,245; 1998: 655 vs. 633). Across the 51 cities used, the median absolute difference in totals is 6.8%.

Dropped by rule (death-record total outside 0.75 to 1.35 times the police total, or a coding break): Columbus (ratio 0.43, no correlation), Las Vegas (0.60; the police department covers much of Clark County), Arlington, Texas (1.38), Salt Lake City (coding jumps 24% in 1993). Set to missing and interpolated: Aurora and Mesa 1979 to 1981 (not coded as cities then), Tucson 1999 to 2001 (city coding jumps 43% in 1999). Denominators are the same UCR population series as the main panel.

Results, 1979 to 2001, 51 cities (`analysis/run_cdc.py`, output in `analysis/results/cdc_results.json`):

| Start | Estimator | Police counts, same cities and years | Death certificates | Rank (death cert.) | 95% permutation interval (death cert.) |
|---|---|---|---|---|---|
| 1991 | SCM | −49% | −45% | 2 of 51 | −68% to −2% |
| 1991 | Demeaned SCM | −48% | −46% | 1 of 51 | −70% to −3% |
| 1991 | SDID | −41% | −38% | 2 of 51 | −64% to +8% |
| 1994 | SCM | −37% | −39% | 2 of 51 | −63% to −1% |
| 1994 | Demeaned SCM | −38% | −39% | 2 of 51 | −65% to +6% |
| 1994 | SDID | −43% | −42% | 1 of 51 | −63% to −9% |

Dropping three more cities with weak agreement (Orlando, Sacramento, Cincinnati) or turning off population smoothing moves these by about a point. New York's 1993 gap on death-certificate data ranks 10th (SCM), 8th (demeaned) and 14th (SDID) of 51, the same "within noise" reading as the police data.

Caveat on the pre-period: with a 1979 start there are 12 pre-period years and 50 donors, and SCM's pre-1991 fit error is 0.3%. That is close to an exact fit and a sign of overfitting risk; SDID (fit error 4.8%) is the safer read on this panel.

### 2. Synthetic DiD check (to-do 2)

`analysis/sdid_check.py` compares this project's SDID with `azcausal`, a Python port of the R `synthdid` package that includes its sparsify step, Frank-Wolfe solver and n−1 noise estimate. R itself is not installed on this machine.

- California Proposition 99 benchmark: R's published estimate −15.604; azcausal −15.604; this project's code −15.604.
- On all six main specifications (3 crimes × start 1991 and 1994), the two agree within 0.0005 log points, and exhaustive placebo standard errors agree within 0.0001.

Decision: keep the estimator as is. (`sdid_check.json` also carries an `ours_Rstyle` column, a rough home-made sparsify that is not R's routine. It gives −15.87 on Prop 99 and is not used anywhere.)

### 3. Augmented synthetic control (to-do 3)

`analysis/ascm.py`, ridge ASCM through `pysyncon.AugSynth` (follows the R `augsynth` package; penalty by cross-validation), full placebo set.

| Start | Homicide | Robbery | Violent | Homicide, death certificates |
|---|---|---|---|---|
| 1991 | −47% (1 of 54) | −36% (3) | −35% (1) | −45% (2 of 51) |
| 1994 | −39% (5) | −34% (2) | −30% (3) | −39% (2) |

Within 2 points of plain SCM everywhere. In four of six cases cross-validation picks a large penalty, which shrinks ASCM back to SCM because the pre-period fit is already tight.

### 4. Permutation intervals (to-do 4)

`analysis/infer.py`, `summarize()`. Two versions were built.

- Fit-error-ratio version, as in the original plan: shift New York's post-period gap by θ and compare its post/pre ratio with the placebos'. It fails here. Many cities fit almost perfectly before 1991, so ratios explode; the accepted set comes out empty for some specifications and covers the whole grid for others. Not used.
- Average-gap version: keep every θ for which |New York's average gap − θ| is not more extreme than the placebos' |average gaps| (two-sided, p > 0.05). With 54 units this is New York's gap ± the second-largest absolute placebo gap. This is what the page now shows live for every estimator.

Main spec, 95% permutation intervals (SCM / demeaned SCM / SDID):

| Crime, start | SCM | Demeaned SCM | SDID |
|---|---|---|---|
| Homicide 1991 | −71% to −2% | −71% to −11% | −65% to +3% |
| Homicide 1994 | −65% to +7% | −66% to +9% | −68% to 0% |
| Robbery 1991 | −62% to +5% | −67% to +16% | −62% to −4% |
| Robbery 1994 | −59% to +8% | −57% to +7% | −56% to −5% |
| Violent 1991 | −58% to −5% | −59% to −4% | −57% to −7% |
| Violent 1994 | −58% to +17% | −61% to +6% | −51% to −1% |

They track the SDID placebo-standard-error intervals closely. Only violent crime from 1991 excludes zero under all three estimators.

### 5. Multiple testing (to-do 5)

`analysis/run_main.py` (Holm) and `analysis/joint_test.py`.

- Holm across 3 crimes × 2 start years cannot go below 6 × 1/54 = 0.111 with 54 cities, whatever the data. Every Holm-adjusted p is 0.10 to 0.17.
- Joint permutation test: for each city take its worst rank across the six tests; p is the share of cities whose worst rank is at least as good as New York's. New York's worst rank is 4 (SCM), 4 (demeaned) and 2 (SDID). The next-best city's worst rank is 9 (Boston), 8 (Fort Worth) and 10 (Fort Worth). p = 1/54 = 0.019 under every estimator, and the same with the 58-city pool.

### 6. Wider donor pool (to-do 6)

58 cities over 100,000 (`analysis/run_main.py`). Estimates move 0 to 5 points. The largest change is homicide from 1994: SCM −39% → −44%, SDID −43% → −45%, and both intervals then exclude zero. New York ranks 1st to 4th of 58 throughout.

## Page changes (version 3, the claude.ai artifact)

Built at the time by `analysis/build_page_v2.py` (since removed) from the live version-1 page and `data/crime_data_v2.json`.

- A fourth "crime measured" option, "Homicide, death records," refits everything live on the death-certificate panel (1979 to 2001).
- A "Death records" section: New York's two homicide series charted together, and the results table above.
- A live 95% permutation interval in the stats row for every estimator (log mode, after all placebos finish). SDID also shows its placebo-s.e. interval.
- Objections: updated answers on uncertainty, police-data gaming and pre-Bratton timing; a new one on multiple testing.
- Referee table: SDID check and multiple testing resolved; four new rows (death certificates, augmented SCM, permutation intervals, wider pool).
- Method, data notes and sources updated.
- Fix: the referee table now scrolls sideways on phones instead of being cut off.

The browser estimators were run in Node against Python on the new panel: all six death-certificate estimates and the permutation intervals match.

## Rebuild

```
python3 analysis/baseline.py            # reproduces the original results table
seq 1979 2001 | xargs -P 6 -I{} sh -c 'curl -s https://data.nber.org/mortality/{}/mort{}.csv.zip | funzip | python3 analysis/cdc_extract.py {} > data/cdc/agg_{}.csv'
python3 analysis/cdc_concat.py
curl -s -o data/cdc/places2k.zip https://www2.census.gov/geo/docs/maps-data/data/gazetteer/places2k.zip && unzip -o -q data/cdc/places2k.zip -d data/cdc/
python3 analysis/cdc_cities.py && python3 analysis/cdc_validate.py
python3 analysis/run_cdc.py && python3 analysis/run_main.py && python3 analysis/joint_test.py
python3 analysis/sdid_check.py && python3 analysis/ascm.py
python3 analysis/page_data_v2.py && python3 analysis/build_site.py   # writes index.html
```

Needs `pandas`, `numpy`, `scipy`, `pysyncon`, `azcausal` (all pip-installed for the system Python 3.9 on this Mac).

## Gun and non-gun homicide (December 3, 2026)

Re-extracted all 23 NCHS years with gun and age 15 to 24 counts (national gun homicide totals from the extraction: 18,253 in 1993, 10,801 in 2000). New York City gun killings 797 (1985) to 1,629 (1991) to 393 (1998); non-gun 591 (1986) to 520 (1991) to 262 (1998). Gun twin gap 48% to 57%, rank 1 to 2 of 51; non-gun 9% to 19%, rank 11 to 18; ages 15 to 24, 40% to 49%, rank 3 to 6. Page section `#weapon`, chart f5.

## Public health and political science review (December 3, 2026)

Added: start-year scan (`start_scan.py`), coding checks (`coding_checks.py`, with re-extracted undetermined, unspecified, suicide and firearm-suicide counts), the gun/non-gun split on the 22 cities of 500,000+, and page copy on the treatment bundle, Safe Streets hiring straddling 1994, CompStat diffusion to comparison cities (Weisburd et al. 2004: 32.6% of departments with 100+ officers implemented, 25.6% planning, 1999-2000 survey), the page's scope (ends 2001; stop-and-frisk peak 685,724 in 2011; Floyd 2013), costs not measured, precinct-level designs, Blumstein 1995, Fagan, Wilkinson and Davies 2007, Harris et al. 2002 on trauma care.

## Still open

1. Property crime and annual police counts (original to-do 7). Needs Jacob Kaplan's "offenses known" and LEOKA files from openICPSR, which require a login. With them: a property-crime replication and a police-per-resident synthetic control.
2. Covariates as balance checks (original to-do 8).
3. Robbery downgrading after 1994 has no independent city-level check here (original to-do 9).
4. Death certificates for 1975 to 1978 would lengthen the death-record pre-period from 12 years to 16 and ease the overfitting worry above. Those files use ICD-8 and a different cause-code layout; not attempted.
5. The specification curve (540 combinations) does not include death-certificate homicide or augmented SCM.
6. Matrix completion was not rerun on the death-certificate panel.
7. Done Dec. 3, 2026: gun and non-gun homicide and victims aged 15 to 24 (see METHODOLOGY.md). Still open within it: an age-specific population denominator, and police-count weapon data to cross-check (Supplementary Homicide Reports).
8. Motor vehicle theft from Jacob Kaplan's files, as a crime measure that is hard to downgrade (it is reported for insurance).
9. Penalized synthetic control (Abadie and L'Hour, 2021), which discourages twins that average very different cities.
10. Data on New York City-specific explanations the twin can't separate: immigration, incarceration and local economic change.
11. Replace the crack pool with one built from Fryer, Heaton, Levitt and Murphy's city crack index (1980 to 2000). The public PDF truncates city names to the first word; the full-name file (or the authors' code) is needed to match cities such as San Francisco, San Diego, San Jose and San Antonio. Then rerun spec_curve.py and page_data_v2.py.
12. Age-specific population denominators for the 15 to 24 split (census 1980, 1990, 2000 by place).
13. Nonfatal gunshot injuries from New York State hospital discharge data, to separate fewer shootings from lower lethality.
14. Cocaine-related deaths by city from the same NCHS files as a direct crack measure (coding differs across the ICD-9/ICD-10 break).
15. The cause of New York City's 1989 shift from undetermined-intent deaths to suicides.
