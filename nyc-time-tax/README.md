# The time tax

How long New York City government takes to deliver. 41 city needs come first, including five on signing up for a benefit or keeping it and nine on building and business. One list of 88 other city waits follows. Six state and federal waits sit in a short section near the bottom.

Open `index.html`. It works straight from the folder.

## Updating

`python3 build/build.py` fetches the latest city and unemployment figures and rebuilds the data. `--cached` rebuilds without fetching. No extra software is needed.

City figures inside the text refresh themselves. These were typed in from the linked sources and need checking by hand, in `build/needs.py`: CityFHEPS, Section 8 lottery counts, wage claims, the child care waiting list, special education evaluations and services, preschool special education, Early Intervention, Social Security, veterans' claims and immigration. `build/spread.py` has the typed figures on how much waits vary (State Comptroller audits, Social Security, Veterans Affairs, immigration offices, housing lottery).

The script assumes fiscal 2026 is the latest full year. Change `YEARS` in `build/build.py` and the year references in `build/needs.py` when the fiscal 2027 report comes out, around September 2027.

## Files

- `build/needs.py`: the big needs, their text, sources and the list of waits with no figure
- `build/spread.py`: for each big need, the comparison ("81% of a school year"), how much the wait varies, the kind of days and any trend that can't be computed
- `build/labels.py`: the name of every wait, all in the form "Getting ..."
- `build/compare.py`: waits whose definition changed, or may have, with the fine print and the report it came from. "break" restarts the trend in the first comparable year; "maybe" keeps it and adds an asterisk
- `build/selection.py`, `build/carried.json`: the other waits and their labels
- `build/build.py`: fetches, checks and writes `data/tracker.json` and `data/tracker.js`
- `index.html`, `app.js`, `house.css`: the page

- `build/who.py`: which city, state and federal bodies have a hand in each decision. Written by hand; update it when a program changes.

## Definition changes

Fact-checked Dec. 17, 2026, by separate AI checkers working from the claims alone. No person has reviewed it. Definitions were compared between the city's fiscal 2019 files and today's data for every agency on the page (`.../mmr<year>/<agency>_idf.pdf` on nyc.gov). The main finds: on-time school repairs (15825) went from a 15-day to a 30-day test in the fiscal 2025 report, with no note, and background checks (12300) have left out older requests since fiscal 2020. Also, nonemergency public housing repairs (3157) left out elevator requests through fiscal 2022 and include them from fiscal 2023, so the trend starts in 2023. `build/compare.py` holds the notes. `CARE` covers comparisons that are tricky for another reason, and `care()` in `build.py` adds notes by rule: trends that start in fiscal 2020 or 2021, trends whose direction changes if measured from fiscal 2018, and one-unit changes in whole-number figures. Repeat the comparison when the fiscal 2027 report comes out.

Also typed in and not refreshed: sidewalk shed ages (from the Buildings Department's daily file), Fair Fares eligibility and the street vendor lists.

## Choices in the data

- "Who decides" lists a level of government if it decides the case, sets rules the decision turns on, pays with conditions or hears the appeal. No agency has reviewed it.
- The shares in "Signing up and staying on" come from the Human Resources Administration's quarterly Local Law 168-170 reports for October through December 2025. They are typed into `build/needs.py` and don't refresh with the rest.

- Titles marked "hours:minutes" or "minutes:seconds" store 6 minutes 41 seconds as 6.41. The build converts them and drops impossible readings such as 2.75.
- Several office waits are titled as time to "speak with a customer service agent" but defined as in-person waits. They are listed as in person.
- Unemployment: first payments in the first three weekly buckets of federal report 9050, divided by all first payments. The build stops if the buckets don't sum to the total.
- 311: complaints still open are counted as longer than the percentile shown.
- Trend: fiscal 2026 against fiscal 2019, or the first year on record since. Under 5% (two points for shares) is "about the same." 311 compares with complaints made in fiscal 2022, because the current 311 file starts in 2020.
- Public records requests come from the city's OpenRecords log (`kegn-anvq`). Each fiscal year's requests are followed to the latest date in the log, and open ones count as longer than the median. The build stops if the follow-up is under 150 days.
- Targets are the fiscal 2026 targets in the city's data. Targets that have moved since fiscal 2019 are listed under the entry.
- 311 types whose volume more than doubled or fell by more than half since fiscal 2022 get an asterisk.
- Calendar or work days: read from the city's own definition. If the definition doesn't say, the page says so.
- 311 entries say "complaint closed" because many closings aren't fixes. How they ended is typed into `build/labels.py` (`SR_END`) and needs rechecking when the 311 year changes.
- Three fiscal 2026 figures differ between the city's data and its printed report: sewer backups (3.3 hours and 3.4) , water leaks (9.0 days and 9.8) and water restored after a main break (3:56 and 3:54). The page notes all three.
