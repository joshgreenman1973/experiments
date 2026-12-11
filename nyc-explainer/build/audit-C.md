# Audit log, agent C: safety, jails, immigration (Dec. 10, 2026)

Facts checked: 154 existing facts (safety 49, jails 49, immigration 56). Each quote was re-fetched and matched by build/verify.py, and each prose link was checked against its fact. 141 were found correct and current and left unchanged. All 230 facts now in the three files pass verify.py (safety 77, jails 77, immigration 76).

## Safety (data/issues/safety.json)

- f4: Was October 2026 year-to-date (536 shootings, 230 murders). Now November year-to-date: 584 shootings, 253 murders. Source: NY1, Dec. 3, 2026, https://ny1.com/nyc/all-boroughs/news/2026/12/03/city-murders-and-shootings-at-historic-lows
- f5: Was transit major crime up 2.2% through October. Now up 4% through November. Same NY1 page.
- f50, f51 (new): November record low for murders (prior low 264 in 2017) and overall major crime down 6%. Same NY1 page.
- summary[2]: Rewritten to the November figures.
- summary[4]: Linked "budgeted size of about 35,000 officers" to f12, but f12 says nothing about 35,000. Now "roughly 34,000 officers", linked to new f55 (amNY editorial, Aug. 2026). The Tisch link now points to new f52 (amNY, Oct. 13, 2026: Mamdani has "no plans to change that").
- how_it_works step 2: Used preliminary-plan figures ($6.7 billion; 34,066 officers in January 2026). Now uses the May 2026 executive budget: $6.59 billion (f53) and 34,497 officers in April 2026 (f54). Source: Council Finance Division, https://council.nyc.gov/budget/wp-content/uploads/sites/54/2026/05/New-York-Police-Department.pdf. I could not find the adopted fiscal 2027 NYPD total in a primary source.
- Headcount lever "what": Cited 34,975 budgeted officers, the preliminary-plan figure, which was superseded. Now "roughly 34,000 through June 2027" (f55).
- Headcount lever status: Added that Speaker Julie Menin is still calling for 580 more officers (f56, City & State, Dec. 9, 2026).
- f25: Was a Gothamist article reposted on Council Member Lynn Schulman's site, with the note "enactment not confirmed". Now the primary source: Local Law 90 of 2026, https://intro.nyc/local-laws/2026-90, which confirms the first report is due June 1, 2027.
- f33: Was an AOL reprint. Now the original New York Post article, same quote.
- f43: Was an AOL reprint. Now the original Daily Caller article, same quote.
- f41: Kept the Yahoo reprint. The Daily News original hides the quote behind a paywall. Noted in the fact.
- CCRB lever status: The Adams body-camera veto was stated with no source. Now linked to f74 (City & State, Jan. 28, 2026: the Council was expected to let the veto stand).
- Subway patrol lever status: Added that the state's $77 million ran out and the city resumed paying in September 2026 (f69, amNY, Dec. 10, 2026). Added more than 600 officers a day (f68).
- f18, f40 notes: Confirmed no action on Intro. 403 or Intro. 460 since Oct. 30 and Jan. 29, 2026.
- in_charge: Added Community Safety Commissioner Ayesha Delany-Brumsey (f76).
- Shootings chart note: Added that the dataset has no report-date field, so it counts by date of occurrence.
- New facts f50 to f77: November statistics, budget and headcount, eight new attributed arguments, hold_up sources and the murder row of the police department's table.

## Jails (data/issues/jails.json)

- f15: Was 10 deaths in 2026 as of Nov. 30. Now 11 as of Dec. 6 (Vera tracker, updated; the Queens Daily Eagle reported the same count Dec. 8). summary[4] updated.
- summary[1] and the borough-jails lever: The $13.7 billion cost is City Hall's March 2026 figure; the prose now says so. The Queens Daily Eagle has since printed $16 billion with no source. Noted on f7. Not resolved.
- summary[4]: "Since January 2026" changed to "Since February 2026" with a link to f60 (Queens Daily Eagle: Deml began work in February).
- Closure-deadline lever status: Added the Council's planned December oversight hearing (f56) and Sandy Nurse's statement that the bill will likely set conditional benchmarks rather than a final date (f55). As of Nov. 20, 2026 the bill had not been introduced (f5). I found no later introduction. Calendar: added the December 2026 hearing.
- Remediation-manager lever status: Added Deml's February start (f60), the court-approved action plan (f63) and the monitor's November 2026 "glacial pace" finding (f62, The City Reporter, Nov. 25, 2026).
- Local Law 42 lever status: Added that the emergency order was still being renewed every five days as of Dec. 6, 2026 (f66, Emergency Executive Order 1.67, nyc.gov).
- in_charge: Added Board of Correction chair Christopher Watler (f68, appointed October 2026) and Mayor's Office of Criminal Justice director Sherene Crawford (f69, appointed Dec. 3, 2026).
- New facts f55 to f82: the above, plus attributed arguments and hold_up sources.

## Immigration (data/issues/immigration.json)

- f22: Was a Reuters reprint in The Daily Record. Now Gothamist, https://gothamist.com/news/federal-judge-tosses-trump-administration-lawsuit-challenging-nyc-sanctuary-laws. Claim reworded to "lacked standing", which is how Gothamist describes the ruling. The docket showed no appeal as of Dec. 10.
- f27: Was The Polis Project. Now the primary source, Executive Order 1 of 2026 on nyc.gov. That order revoked orders issued on or after Sept. 26, 2024; the old claim said "after September 2024". The Rikers lever prose was reworded to match.
- f61: Was The Polis Project ("pledged to close by August 2027"). Now Local Law 16 of 2021 (intro.nyc). The calendar entry also adds Mamdani's 2032 proposal (f64, ABC7).
- How it works step 7 and the HERRC glossary entry: Said the last emergency shelter was to close by the end of 2026. It closed Nov. 19, 2026 (f63, Gothamist).
- in_charge, Faiza Ali: "since 2026" changed to "February 2026", per her Feb. 17, 2026 appointment release on nyc.gov (f65).
- New York for All lever status: Added that the 2026 session ended without passage (f66, City & State, June 2026).
- 26 Federal Plaza lever status: Added the government's December 2026 appeal of Judge Castel's ruling (f75, CourtListener docket). The docket dates that ruling Sept. 30, 2026; news reports dated it Oct. 1. The prose now says "reported October 1".
- New facts f63 to f82: the above, plus attributed arguments and hold_up sources.

## Part 2 additions (all three files)

- in_numbers: 3 figures per file.
- who_decides: 4 levels (safety) and 5 levels (jails, immigration).
- decisions: 8 rows (safety), 6 rows (jails), 8 rows (immigration).
- hold_up: on all 21 levers. Two are empty because I found no sourced obstacle: jails bail law and immigration ICE off Rikers.
- Arguments: 24 added in total. Sides left with fewer than 2 arguments: no second named source could be found.
- New charts:
  - Safety: murders 2000 to 2025 (26 points, police department's seven-major-felony table, by report date).
  - Safety: arrests 2006 to 2025 (20 points, NYC Open Data 8h9b-rp9u).
  - Jails: admissions, fiscal 2012 to 2026 (15 points, Mayor's Management Report).
  - Immigration: foreign-born residents by citizenship, 2005 to 2025 (20 points per series, ACS table B05001).

## Not resolved

- Adopted fiscal 2027 NYPD budget total: no primary source found.
- Current cost of the borough jails: $13.7 billion (City Hall, March 2026) against $16 billion (Queens Daily Eagle, November 2026, unsourced).
- Whether the Rikers deadline bill has been introduced since Nov. 20, and the hearing outcome: the hearing reportedly falls on Dec. 16.
- Whether the Justice Department will appeal the Oct. 15 sanctuary ruling.
- Jennifer Jones Austin's CCRB chair status after July 2026: not reconfirmed.
- The web-search budget ran out partway through; later checks used known URLs only.
