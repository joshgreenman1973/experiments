# Audit log, agent B (housing, nycha, homelessness), Dec. 10, 2026

Note: the session's shared web-search limit ran out partway through, so currency checks after that point relied on direct page fetches (agency, Council, Rent Guidelines Board and news pages). Council Legistar refused connections all day.

## housing.json

Checked 45 existing facts: all quotes found on their pages. 39 were correct as written, with prose that matches; 6 changed (below). Added 20 facts (f60 to f79). `verify.py housing` at the end: 65 of 65 verified.

### Corrections to existing facts and prose
- f27 (Adrienne Adams, City of Yes): the quote did not support the argument ("could not be the body that says no"). Now quotes her line "This Council cannot be the body that says 'no' to people that need a place to live" from the same City Limits page.
- Summary, 38,691 completions: "the most since 1965" had no source. Now linked to f60, the Rent Guidelines Board 2026 Housing Supply Report ("the most units completed in a single year since 1965"). The sentence no longer implies that City of Yes and the November 2025 charter votes caused 2025 completions.
- f41 (Commercial Observer, 485-x): the claim and argument included "almost all projects stay under 100 units", which the quote did not cover. Split it out into new fact f61 (3 of 312 registrations through April 2026 had 100+ units), quoted from the same article.
- f42 (comptroller on 421-a): the argument said the units were unaffordable to most New Yorkers, which the quote did not cover. Added f62 with the report's sentence on that point.
- f32 (charter vote "about 58%"): City & State's election-night figure. Added f72 with Ballotpedia's certified result for Question 3 (56.94% yes), and holder_detail now gives both. Board of Elections certification itself not fetched.
- housing-485x status_detail: "467-m conversion benefits are accepting applications" had no source. Replaced with the sourced 25- to 35-year exemption (f43). Dates now link to f40 and f39.
- in_charge: Leila Bozorg "in office by May 2026" is now January 2026 (appointment announced Dec. 19, 2025; f77, City & State). Dina Levy "in office by May 2026" is now January 2026 (tapped Jan. 4; f75, City & State). Chantella Mitchell is now cited to the Rent Guidelines Board's own board page (f69). Added Sideya Sherman, City Planning director and Commission chair (f76).
- COPA status (f56): first-pass notes cite Legistar for Mayor Mamdani's Nov. 10, 2026 signature (Local Law 164 of 2026). Legistar refused connections, so this was NOT re-verified. Left as is and flagged in f56 notes.

### Checked and still current
- Rent freeze: the Nov. 25, 2026 dismissal (Judge Brendan Lantry) stands. The landlords can still appeal (f67). No appeal found in pages reachable without search.
- Good Cause local rent standard: still 8.38% as of May 4, 2026 on the HPD page.
- Housing and Vacancy Survey: 2023 is still the latest published.
- Council press releases Nov. 1 to Dec. 10, 2026: no new housing votes.

### Part 2 additions (housing)
- in_numbers: 1.41% vacancy (f1), 996,600 stabilized apartments (f3), 51.6% rent-burdened (f7).
- who_decides: 5 levels (Rent Guidelines Board, Albany, City Hall, City Council, Voters).
- decisions: 7 rows. Officeholders cited: Hochul re-election (f78), Menin (f79), Sherman (f76), Levy (f75), Mitchell (f69).
- hold_up:
  - rent freeze: possible appeal (f67)
  - 485-x: 100-unit wage threshold (f61)
  - Block by Block: reliance on federal money (f74)
  - left "" for City of Yes, charter fast track and COPA: no sourced obstacle found
- New arguments:
  - rent freeze: Rent Guidelines Board chair Mitchell for (f65); Small Property Owners of New York against (f66)
  - City of Yes: Adams administration for (f26); community boards against (f64)
  - charter fast track: League of Women Voters for (f70); Council Member Holden against (f71)
  - Block by Block: NYCHA chief executive Bova-Hiatt for (f73)
  - 485-x and COPA: no new named sources found
- Calendar: Dec. 31, 2026, when Rent Guidelines Board terms end (f68).
- more_charts:
  - (1) New housing units authorized by building permits, 1990 to 2025. 36 points per series (all units; units in buildings of 5+). Source: Census Building Permits Survey county files, five counties summed.
  - (2) Income-restricted homes the city financed, by project start year, 2014 to June 2026. 13 points per series (new construction; preservation). Source: NYC Open Data hg8x-zxpr. 2026 is a partial year and is marked in the note.
- Tried and dropped: an American Community Survey median rent chart. The Census API now needs a key, and reading it from the Keychain was blocked by the permission system.

## nycha.json

Checked 46 existing facts (quote on page, prose matches, still current). 39 were correct as written. Changes below.

### Corrections and updates to existing facts
- f14: lead abatement was 19,416 apartments (Eighth monitor report, April 30, 2026); now 20,907 apartments as of July 31, 2026, about a third of apartments known to have lead paint. Source: Ninth monitor report, https://www.nychamonitor.com/s/NYCHA-Monitorship-Ninth-Report-12-2026.pdf . Prose in how_it_works and the monitor lever updated.
- f15: heat interruptions were partial-season figures (28% to 36% through April 30); now full-season 29% (2024-25) to 37% (2025-26). Same Ninth report. how_it_works prose updated.
- f50: Bozorg fact (City & State who’s who) did not support “since January 2026”; now amNY, December 19, 2025 appointment, https://www.amny.com/law/mamdani-announces-top-housing-economic-justice-cabinet-members . in_charge “since” set to January 2026.
- f48, f49, f46, f56: notes updated (CEO departure, Rubin still chair per November 18, 2026 minutes, Chelsea financing closed, possible 2027 cuts).
- in_charge: Lisa Bova-Hiatt is stepping down; added Annika Lescott-Martinez, interim chief executive from January 2027 (new f66, City Limits, Dec. 4, 2026). Summary gained a sentence on this.
- nycha-federal-funding: status stalled -> pending; Congress had no full-year federal fiscal 2027 HUD bill and a stopgap ran through Dec. 11, 2026 (new f60, NLIHC, Dec. 7, 2026).
- nycha-demolish-rebuild: status_detail now includes the first financial closing on Dec. 2, 2026 (new f68, City Limits, Dec. 3, 2026); status_fact f46 -> f68.
- nycha-federal-monitor: status_detail moved from the July 2026 to the September 2026 report; its “for” argument now cites f63 (on track to abate 50% by end of 2029, Ninth report) instead of f14.
- how_it_works: added that NYCHA may need further 2027 cuts if the 14% federal cut holds (new f78, NYCHA FY2028 budget consultation) and that the monitors’ term runs to Feb. 27, 2029 (new f64).
- Calendar: added Jan. 2027 interim CEO (f66); 2027-01 budget item re-sourced from f56 to f78.
- Fixed one unlinked figure ($5.4 billion) in a new argument.

### New facts (f60 to f79)
f60 NLIHC on no final FY27 HUD bill by Dec. 11; f61 NLIHC operating-fund ask (+$598 million); f62 HUD FY2027 budget justification (operating request covers 100% of costs); f63-f65 Ninth monitor report (lead on track, heat compliance not projected before Feb. 27, 2029, mold needs capital); f66-f67 City Limits Dec. 4 (CEO change; conversion protests); f68-f71 City Limits Dec. 3 (first Chelsea financing closing, 27 households refusing to move, Cea Weaver, Leila Bozorg); f72-f74 amNY Dec. 6 (Renee Keitt, Layla Law-Gisiko, Eric Enderlin); f75 NYCHA board minutes Nov. 18, 2026 (Rubin chair); f76 mayor’s transcript Sept. 2026 (Bova-Hiatt chairs Trust board); f77 Council Finance June 2026 (Speaker Julie Menin, Public Housing chair Chris Banks); f78 NYCHA FY2028 budget consultation; f79 NLIHC Nov. 23 (Senate Appropriations Chair Susan Collins).

### Part 2 additions
- in_numbers: 177,565 apartments (f1); $78.3 billion 20-year need (f10); 59.8% rent collected (f18).
- who_decides: 5 levels (appointed boards, City Hall, Washington, the courts, Albany).
- decisions: 7 rows (federal money, PACT, Trust, city capital, repair standards, who runs NYCHA, Chelsea rebuild), each with a current officeholder and fact.
- hold_up on all 6 levers, each sourced.
- Arguments added: PACT +1 for (Cea Weaver); federal funding +2 for (NLIHC, Block by Block) +1 against (HUD); city capital +1 for (co-monitors); Chelsea +2 for (Bozorg, Enderlin) +2 against (Keitt, Law-Gisiko). Trust and monitor levers left as is: no second named source found on the thin side.
- more_charts (3), all from NYC Open Data rbed-zzin (FY2016-26) + jhjm-vsp8 (FY2003-12) + FY2016 MMR PDF (FY2013-15):
  - Average days to resolve non-emergency repair requests, FY2003-2026, 23 points (FY2010 missing in source).
  - Average days to turn over a vacant apartment, FY2003-2026, 24 points.
  - Occupancy rate, FY2003-2026, 24 points.

### Unresolved
- No new Preservation Trust votes found since Isaacs Houses (March 2026); NYCHA’s votes page lists none.
- NYCHA board had not adopted its 2027-2031 financial plan at the Nov. 18, 2026 meeting; no later adoption found.
- Whether Congress passed another stopgap by Dec. 11, 2026 was unknown at the time of writing.
- Web search budget ran out late in the pass; the Trust lever still has one “against” argument.

verify.py nycha: 66 of 66 facts verified.

## homelessness.json (second pass)

Checked all 61 existing facts against their pages (verify.py: all quotes found) and against the prose that links them. 53 were correct and current; 8 changed; 11 added (f62 to f72). verify.py at the end: 72 of 72 verified.

### Facts updated or replaced
- f1, f2, f3: Department of Homeless Services census moved from November 30 to the latest record, December 9, 2026: 83,053 total (was 83,203), 50,436 in families with children (was 50,599), 27,554 single adults (was 27,527). Source: NYC Open Data k46n-sa2m, date_of_census=2026-12-09.
- f4: all-systems nightly count was 96,852 (August 2026); the Coalition for the Homeless page now reads 96,773 for October 2026. Updated quote, as_of and note; cleared the stale cached copy of the page.
- f5: children in shelter 30,835 (August) now 30,778 (October 2026), same page; still 65 percent in families.
- f22: rested on an amNY report of the city’s February 2026 shelter plan; replaced with the plan itself (DSS Emergency Executive Order 2 Action Plan PDF), quoting the end-of-2026 Bruckner closure objective.
- f23: amNY said 69,000 asylum seekers were in care in January 2025; the city’s own plan says the peak of about 69,000 was January 2024. Replaced with the plan (about 30,000 in February 2026) and noted the discrepancy. Not linked in prose.
- f25: rested on amNY; replaced with the plan’s sentence that local law caps most single adult shelters at 200 beds. The 2027 deadline moved to new fact f72.

### New facts
- f62: enacted 2026-27 state budget holds the Housing Access Voucher Program at $50 million (Legislature sought $250 million). Source: NY Senate release, Sen. Lea Webb.
- f63: the last emergency migrant center (Bruckner Boulevard, Mott Haven) closed in November 2026. Source: Gothamist; Snopes for the November 19 court letter (in notes).
- f64: adopted fiscal 2027 Department of Homeless Services budget is $4.24 billion ($4,240,114,207). Source: NYC Open Data expense budget mwzb-yiwb, June 30, 2026 publication. Prior prose cited only the $4.22 billion executive proposal (f12, kept).
- f65: same-day record a year earlier (December 9, 2025): 24,487 single adults, 56,597 people in families with children. Backs the summary’s year-over-year comparison.
- f66: State Comptroller DiNapoli audit (January 2026): weak CityFHEPS oversight adding to costs.
- f67: Sen. Brian Kavanagh and Assemblymember Linda Rosenthal: $250 million would stabilize about 20,000 households.
- f68, f69: City comptroller’s 2023 statement (Brad Lander era) on the right to shelter and on the 30-day cut without court permission.
- f70, f71, f72: DSS February 2026 plan: new shelters delayed under the previous administration; hotels not designed for long-term family shelter (112 hotels, about 8,100 families); compliance with the bed cap by end of 2027.

### Prose fixes
- Summary 1: figures moved to December 9, 2026 and October 2026.
- Summary 2: said single adults had grown “even as the number of migrant families has fallen”; no source mentioned migrant families. Now compares December 9, 2026 with December 9, 2025 (f65): fewer people in families, more single adults.
- How it works, shelter systems: “emergency migrant centers is closing” now says the last one closed in November 2026 (f63).
- How it works, costs: cited the $4.22 billion executive proposal as the fiscal 2027 figure; now the adopted $4.24 billion (f64).
- HAVP lever status: added the enacted $50 million (f62); status_fact now f62.
- Shelter time limits lever status: stated we found no announcement ending the limits as of December 10, 2026 (searches found none).
- Shelter siting lever: “last emergency migrant center was to close by the end of 2026” now “closed in November 2026” (f63); 2027 deadline now cites f72.
- Calendar: HAVP item said “second year”; the 2027 budget funds the third year. 2027-12 deadline now cites f72.

### Part 2 additions
- in_numbers: 83,053 (f1), 4,991 (f26), $4.48 billion (f11).
- who_decides: five levels (courts, City Hall, City Council, Albany, Washington).
- decisions: six rows (right to shelter, shelter spending, city voucher eligibility, state vouchers, involuntary removal standard, shelter siting and size), each with a current named officeholder.
- hold_up on all seven levers; two left blank (shelter time limits, involuntary removal) for lack of a sourced obstacle.
- Arguments added: CityFHEPS expansion (+1 for: City Council; +1 against: DiNapoli), right to shelter (+1 for: comptroller 2023), time limits (+1 for: comptroller 2023), HAVP (+1 for: Kavanagh and Rosenthal), involuntary removal (+1 against: Mayor Mamdani), shelter siting (+1 for: Department of Social Services). Supportive housing left at one per side; no named source found for a second.
- more_charts (3): HOPE street count 2005 to 2026 (22 points); single adults in shelter, average per day, fiscal 2003 to 2026 (24 points); families with children in shelter, average per day, fiscal 2003 to 2026 (24 points). Sources: MMR open data rbed-zzin and jhjm-vsp8, plus the fiscal 2016 MMR PDF for fiscal 2013 to 2015.

### Unresolved
- Whether the 30-day (single adult) and 60-day (family) migrant shelter limits and the 2024 Callahan settlement terms are still applied: no announcement found either way.
- Erin Dalton and Reesa Henderson: confirmed by February and July 2026 appointment releases; could not find a later confirmation (web search budget ran out), and found no report of a change.
- The Coalition’s all-systems count (96,773, October) and our own Local Law 79 sum (about 92,900) differ; noted in f4.
