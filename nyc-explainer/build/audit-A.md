# Audit log, agent A: budget, government, economy

Second pass, December 10, 2026. All 151 original facts (budget 55, government 45, economy 51) were re-checked against their pages with `build/verify.py`, and the prose linking to each was read against the claim. 140 were correct and current with no change. Final verify run: budget 73/73, government 60/60, economy 69/69 verified.

## Corrections and updates to existing facts and prose

### Budget
- f58 claim: said the Citizens Budget Commission thinks the city "should find far more" savings, but the claim did not name who said it. Now attributes it to Andrew Rein, president of the Citizens Budget Commission, who "implored the city to find deeper savings". Source: City & State, Nov. 12, 2026 (same URL).
- f41 notes: added that the governor's opposition still held in December 2026 (see f88).
- Summary, last sentence: said only that the millionaire tax was left out of the state budget. Now adds Mamdani's December 8, 2026 proposal (6.876% above $2.5 million) and that it needs Albany. Sources: amNY, Dec. 8, 2026 (f84, f87).
- budget-millionaire-income-tax: status `stalled` → `proposed`; status_detail now covers the December 8 relaunch and Hochul declining to back it after her November 3 re-election. Sources: amNY (f84, f85, f88); City & State (f96).
- budget-corporate-tax: status `stalled` → `proposed`; `what` now gives the proposed rate (8.85% to 10.85%). Source: amNY (f86).
- budget-pied-a-terre-tax: status_detail now notes that the Appellate Division threw out the rollout lawsuit on Nov. 4, 2026 (the Sept. 29 Staten Island ruling had blocked the rollout). Source: Fortune (f97). Two constitutional challenges were still pending. Source: Habitat (f98).
- budget-agency-savings: Citizens Budget Commission argument rewritten so it says what the source says. Source: City & State (f100).
- Who decides and calendar: "SNAP" was not spelled out; now "Supplemental Nutrition Assistance Program (SNAP)".

### Government
- government-open-primaries status_detail was wrong: it said the Adams commission "approved an open-primaries question on May 27, 2026". May 27 is the date Mamdani disbanded the commission. Rewritten. Sources: CityLand, July 27, 2026 (f63, f65). Also added the July 22, 2026 Staten Island ruling upholding the mayor's power (f64). Added the Unite NY petition, more than 45,000 signatures filed in July for a 2027 vote (CityLand, July 13, 2026, f66, f67). Status `stalled` → `pending`.
- f46 notes: said no ruling had been found in the Adams commission suit. The court ruled July 22, 2026 (f64).
- government-end-charter-bumping: the veto was linked to f23, a Council statement that does not mention the veto. It now links to f70, Hochul's veto message as quoted by the New York Post via AOL. f23 notes updated.
- government-rainy-day-targets: the only "against" argument came from unnamed civic groups. Added a named critic, the city comptroller (f74).

### Economy
- f6: replaced the September 2026 USAFacts reading (Bronx 7%, ranked first) with October 2026 (Bronx 6.7%, still first of 62 counties). The page had updated since the first pass. Summary now says "in October". Cache entry cleared and the fact re-verified live. Source: https://usafacts.org/answers/what-is-the-unemployment-rate/county/bronx-county-ny/
- f3 notes: added the U.S. rate for November 2026, 4.0% (BLS API, LNS14000000).
- f7 notes: added that the November 2026 New York-area index was 4.9% above November 2025 (BLS API, CUURS12ASA0). The summary keeps the published September figure, 4.5%, because the November release page cannot be fetched.
- economy-millionaire-tax: `what` described it as "a 2% city income tax", sourced to a law-firm client alert (f51). It is a rate increase. Now gives the December 2026 rates (5.876% and 6.876%) from amNY (f56). holder_fact f52 (Fisher Phillips) replaced with f57 (amNY). Status `stalled` → `proposed`. status_detail had stopped at "as of March 2026". It now covers the spring budget and the December relaunch (f58, f62).
- economy-street-vendor-licenses status_detail: "Council Member Pierina Sanchez has pressed for money to carry out the law" had no source. Replaced with the city's start date for the new licenses, Jan. 15, 2027. Source: Department of Consumer and Worker Protection FAQ (f70). The calendar item is now dated 2027-01-15.
- economy-city-grocery status_detail: added the July 2026 operator request for proposals and the city's "by the end of 2027" opening date. Source: nyc.gov, July 27, 2026 (f67, f69). The late-2027 calendar item now cites f67, which names Hunts Point; f40 did not.
- economy-min-wage-offramp "against": cut the unsourced rationale ("as a check on raising labor costs in a weak economy"). The argument now says only what f23 supports.
- economy-30-minimum-wage status_detail: "as of December 2026" changed to "as of early December 2026". Legistar is not reachable now (HTTP 403), so the last confirmed check is Dec. 2.

## Checked and current, no change
140 facts. Spot checks of currency: DOL New York City page still shows October 2026 (4.7%, 4,229,600 private jobs). Census Reporter still shows the 2024 ACS ($81,228; 18%). The Labor Department still shows $17.00 for Jan. 1, 2027. Hochul's $17.60 proposal is still pending in the Legislature (Spectrum News, Dec. 7, 2026). Officeholders checked: Mamdani, Menin, Levine, Williams, Soliman, Lee and Samuel A.A. Levine. Hochul was re-elected Nov. 3, 2026.

## Additions (Part 2)
- New facts: budget f84-f101 (18), government f63-f77 (15), economy f56-f73 (18). All verified.
- in_numbers, who_decides and decisions added to all three files. hold_up added to every lever (18 levers).
- New arguments: budget 8, government 9, economy 9.
- more_charts:
  - budget: property tax share of city tax revenue, FY1980-FY2020 (41 points, IBO 7zhs-43jt); spending by area, FY1980-FY2020 (4 series, 41 points each).
  - government: general-election turnout as a share of registered voters, by election type (mayoral 18 points, 1953-2021; presidential 13 points; governor 13 points; BOE 2021 Annual Report).
  - economy: unemployment rate 1990-2025 (36 points, BLS LAUS); yearly change in New York-area CPI-U 1990-2025 (36 points, BLS); median household income 2005-2025 (20 points, ACS 1-year, no 2020).

## Unresolved
- The web-search quota ran out partway through. Levers still with one argument on a side: budget property-tax reform (1/1), rainy-day fund (1/1), state aid (for 1), agency savings (against 0); government even-year elections and charter bumping (against 1); economy off-ramp (against 1, and that entry is the law itself, not a named critic), delivery pay (for 1), grocery and vending (against 1).
- The Mamdani Dec. 8 and Hochul Dec. 7 tax announcements rest on amNY. The nyc.gov and governor.ny.gov originals could not be retrieved (the first renders with JavaScript, the second is behind a bot check).
- The bumping veto rests on an AOL reprint of a New York Post article. The State Senate bill page (S590A) returns a block page to scripts.
- Status of Int. 0757-2026 after Dec. 2 could not be confirmed (Legistar API and site blocked).
- f51/f52 (Fisher Phillips) are no longer linked from prose but were left in the file.
