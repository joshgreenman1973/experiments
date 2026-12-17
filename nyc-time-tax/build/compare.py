"""Where a measure's definition changed, so its years may not be comparable.

level "break": the city changed what it counts. The trend starts at `base`, the first year counted the present way.
level "care" (set by build.py): the count is the same as far as is known, but the comparison is tricky for another reason.
level "maybe": something changed that could affect the comparison. The trend stays, with a note.
Found by reading the notes in every Mayor's Management Report from fiscal 2019 through 2026, and by comparing
the figures printed each year with the figures in today's data, and by comparing the city's fiscal 2019
definitions files with today's definitions. Reports: nyc.gov/mmr
"""
def rpt(y, a): return [f"Fiscal {y} report (PDF)", f"https://www.nyc.gov/assets/operations/downloads/pdf/mmr{y}/{a}.pdf"]
def idf(y, a): return [f"Fiscal {y} definitions (PDF)", f"https://www.nyc.gov/assets/operations/downloads/pdf/mmr{y}/{a}_idf.pdf"]
COMPARE = {
 "3157": dict(level="break", base=2023, src=idf(2023, "nycha"), note="The definition changed. Through fiscal 2022 it left out emergency and elevator requests. Starting with fiscal 2023 it leaves out only emergencies. The reports don't announce the change or say how it affects the average, so the trend here starts with fiscal 2023. The reported average rose from 19 days in fiscal 2019 to 49 in fiscal 2022 under the older wording."),
 "3156": dict(level="maybe", src=idf(2023, "nycha"), note="The definition changed. Through fiscal 2022 it covered heat, hot water and electrical emergencies. Starting with fiscal 2023 it covers heat, hot water and other high-priority complaints."),
 "10928": dict(level="maybe", src=idf(2025, "tlc"), note="The starting point changed in the fiscal 2026 definitions. The clock used to start when a call entered the phone system and included recorded greetings and menus. It now starts when the call is sent to the line for an agent. If the count changed along with the wording, the increase is larger than these figures show."),
 "3088": dict(level="maybe", src=idf(2025, "tlc"), note="The starting point changed in the fiscal 2026 definitions, from receiving a numbered ticket to arriving at the office."),
 "5751": dict(level="maybe", src=idf(2024, "cchr"), note="The definition changed after fiscal 2024. It used to start when a visitor met a greeter. It now starts when the visitor arrives, or at the scheduled time of an appointment with an attorney."),
 "11283": dict(level="break", base=2021, src=idf(2020, "dob"), note="The definition changed. Through fiscal 2020 it covered only minor renovations filed in the online system. The fiscal 2021 report also gives times for new buildings and major renovations filed there, and those take longer to review. The trend here starts with fiscal 2021."),
 "6367": dict(level="maybe", src=rpt(2022, "hra"), note="The city revised its earlier figures upward without explanation. Reports through fiscal 2022 gave the fiscal 2019 wait as 32 minutes, and reports since then give 43. The trend here uses the revised figures."),
 "4185": dict(level="break", base=2024, src=rpt(2023, "hra"), note="The deadline changed. A state law cut it from 45 days to 30 for some applications, starting with those filed in October 2022. The city says fiscal 2023 can't be compared with earlier years, so the trend here starts with fiscal 2024, the first full year under the new rule."),
 "6365": dict(level="break", base=2024, src=rpt(2024, "hra"), note="The phone system changed. The city says its counts from April 2020 into early 2023 were incomplete and can't be compared with fiscal 2024. The agency also merged its phone lines into one number in February 2023, so the trend here starts with fiscal 2024."),
 "5949": dict(level="break", base=2020, src=rpt(2021, "dhs"), note="The starting point changed. The measure used to stop when a family was sent to a line. It now runs until a family talks to a worker. The city said it revised fiscal 2019 too, but the 2019 figure in its data is still close to the old one, so the trend here starts with fiscal 2020."),
 "10720": dict(level="break", base=2020, src=rpt(2024, "dcas"), note="The unit changed from days to work days in the fiscal 2024 report. The target went from 290 days to 197 work days in fiscal 2025. The city converted fiscal 2020 and later. The 2019 figure is still in the old unit, so the trend here starts with fiscal 2020."),
 "11213": dict(level="break", base=2020, src=rpt(2023, "dob"), note="The city has published two figures for fiscal 2019, 45.6 days in five printed reports and 6.5 in its online data. I found no explanation, so the trend here starts with fiscal 2020."),
 "9204": dict(level="maybe", src=rpt(2023, "dohmh"), note="The fiscal 2023 report added in-person orders to this measure's title, and the average fell by more than half that year. Earlier reports counted mail and online orders. The report credits automation and other process improvements and doesn't mention a change in the count."),
 "9205": dict(level="maybe", src=rpt(2023, "dohmh"), note="The fiscal 2023 report added in-person orders to this measure's title, and the average fell by more than half that year. Earlier reports counted mail and online orders. The report credits automation and other process improvements and doesn't mention a change in the count."),
 "13689": dict(level="maybe", src=rpt(2024, "dcwp"), note="The measure was renamed in fiscal 2024 to include assessing a complaint as well as opening a case. Complaints also more than tripled that year, after a new minimum pay law for delivery workers and a new online form, so the mix of cases is different. The city called the measure volatile and said the fiscal 2024 figure fell for no operational reason, because several hundred complaints were folded into one existing case. The measure covers all the worker protection laws the agency enforces, and its caseload has changed as laws were added."),
 "5511": dict(level="maybe", src=rpt(2026, "dob"), note="The city lowered its figures for fiscal 2022 through 2025 by up to half a day in the fiscal 2026 report. It didn't revise 2019 through 2021."),
 "9042": dict(level="maybe", src=rpt(2021, "dpr"), note="The city reported no figure for fiscal 2020 or 2021 at the time and filled them in later, in the fiscal 2022 report. It didn't say whether the method changed. The fiscal 2019 definition counted closed requests, and by fiscal 2022 the definition counted all requests. Some of the drop after fiscal 2019 may come from that."),
 "9339": dict(level="maybe", src=rpt(2023, "dof"), note="A denial counts as a finished application. The fiscal 2023 report says processing took longer because the city had stopped denying applications with missing information during the pandemic. The definition is the same, but which cases were finished, and when, was not."),
 "3420": dict(level="maybe", src=rpt(2024, "ocme"), note="A case counts in the year it is finished. The city said clearing its oldest cases temporarily inflated the fiscal 2024 figure."),
 "4401": dict(level="maybe", src=rpt(2023, "dhs"), note="The definition is the same, but who was in shelter changed. The city said many new arrivals, mainly asylum seekers, left a larger share of people with shorter stays in fiscal 2023 and 2024, and that this and more housing placements lowered the average. A lower average doesn't show that families who were already there left faster."),
}
COMPARE["13741"] = dict(level="maybe", src=rpt(2022, "oath"), note="The city changed how it counts this in the fiscal 2022 report and revised earlier years. Reports through fiscal 2021 gave the fiscal 2019 figure as 4.2 days, and it is now 19.8. The trend here uses the revised figures.")
COMPARE["13635"] = dict(level="maybe", src=rpt(2026, "hpd"), note="The kind of voucher changed. In fiscal 2026 the department issued only vouchers tied to particular buildings, and those go faster because people don't have to search for an apartment. Earlier years included vouchers people could use with any landlord. The city says this is part of why the time fell.")
COMPARE["15209"] = dict(level="maybe", src=rpt(2026, "oath"), note="Who hears the cases changed. Through fiscal 2024, contractors outside this office handled some of them. The mix also changed in fiscal 2026, when slower, more complex filings rose 14% and quicker ones fell 45%.")
COMPARE["15208"] = COMPARE["15209"]
for i in ("10773", "10774"): COMPARE[i] = dict(level="maybe", src=rpt(2026, "hhc"), note="Each year's figure is the reading for June, and readings jump from month to month. A change between two years can reflect an unusual month.")
COMPARE["10796"] = COMPARE["9339"]
COMPARE["15825"] = dict(level="break", base=2021, src=idf(2024, "sca"), note="The city loosened the test. Through the fiscal 2024 report, a project counted as on time if it was substantially finished within 15 days of its scheduled date. Since the fiscal 2025 report it has had 30 days. The city recalculated fiscal 2021 through 2024, and fiscal 2024 went from 15% on time to 43%. It also lowered the target from 80% to 60%. The fiscal 2025 report's list of changes doesn't mention the new test. Figures before fiscal 2021 use the old one, so the trend here starts with fiscal 2021.")
COMPARE["12300"] = dict(level="break", base=2020, src=idf(2020, "doi"), note="The city changed which cases it counts. Since fiscal 2020 the average has left out background checks requested before July 1, 2019, which are tracked separately as a backlog. The last average under the old count was 605 days, in fiscal 2019. The starting figure here is also low for a reason of arithmetic: a check finished in fiscal 2020 could have been open for a year at most, because older requests were left out.")
for i in ("1830", "4400"): COMPARE[i] = COMPARE["4401"]
# Waits with typed-in figures
COMPARE_NEED = {
 "preschool": dict(level="maybe", note="The city moved preschool special education records to a new data system in December 2024, partway through the 2024-25 school year. Some of the change may come from better record keeping."),
 "foil": dict(level="maybe", note="The log gives the date a request was closed and leaves out the reason. A quick closing can be a denial or a referral. The Police Department, which gets the most requests, had a median of [[nypdmed]] for those filed in fiscal 2019, so some of the change may come from how agencies use the log."),
 "cityfheps": dict(level="maybe", note="The yearly figures were given by officials and reported in the press. The city hasn't published how it worked them out, so I can't tell whether each year was counted the same way."),
}
# Nothing in the count is known to have changed, but the comparison needs care for the reason given. Added to any note above.
# Keyed by measure id or card id.
CARE = {
 "s8list": "This counts families on the list, so it can't show how long they wait. The list shrank from 138,000 families in fiscal 2019 to 5,000 in fiscal 2024. Then the city opened it in June 2024 and added 200,000 households by lottery, which accounts for the jump.",
 "nychaapt": "This times the empty apartment between tenants. It moves with how long repairs and move-ins take, and it doesn't measure how long applicants wait on the list.",
 "ui": "This counts first payments statewide among people who were paid. A change in how many claims are denied or stuck wouldn't appear in it.",
 "ssdi": "The earlier figure is from a single year, fiscal 2019, and the years between it and fiscal 2024 aren't shown.",
 "iep": "This compares two years, fiscal 2025 and 2026. One year's change may not last.",
 "homecare": "This covers only the cases the city handles, about 2% of the total, so it can't show whether the wait changed for most people.",
 "keepsnap": "This compares one three-month period with the same months a year earlier. The result depends on the year chosen: the share was about the same in late 2023.",
 "keepcash": "This compares one three-month period with the same months a year earlier. The result depends on the year chosen: the share was higher in late 2023, at 77%.",
 "fairfares": "June 2019 was the program's first year, and the city has raised the income limit since then, so more people qualify. Growth in enrollment doesn't show that signing up got easier.",
 "shed": "This is the average age of sheds still standing. It can go up while sheds are coming down, if newer ones come down first. The number of sheds has fallen this year.",
 "nonprofit": "The result depends on the year chosen. Measured from fiscal 2018, when it was 596 days, the wait is shorter. Measured from fiscal 2019, when it was 335, it is longer.",
 "zoning": "The figures go back only to fiscal 2024 and cover a small number of projects, 56 in fiscal 2026. A few slow ones can move the result.",
 "15638": "The figures go back only to fiscal 2024, so there's no comparison with the years before the pandemic.",
 "2267": "This rests on a handful of licenses a year, eight in fiscal 2026, and the city says one unusually long case raised that year's average.",
 "6433": "The city's definition describes an in-person wait and its report describes phone calls. The report credits part of the 2026 drop to a new virtual agent. If that system now answers people who used to wait for a person, the two years measure different things.",
 "2317": "This is the average age of cases still open. It can go up when newer cases are closed first and down when old ones are cleared, whatever happens to the typical wait.",
 "11195": "This covers only trips that were completed. If the share of requests that go unfilled changes, the average can move for that reason.",
 "890": "The printed fiscal 2026 report gives 3.4 hours and the city's online data gives 3.3. This page uses the online figure.",
 "10221": "The printed fiscal 2026 report gives 9.8 days and the city's online data gives 9. The increase since fiscal 2019 would be about 17% with the printed figure. This page uses the online figure.",
 "924": "The printed fiscal 2026 report gives 3 hours 54 minutes and the city's online data gives 3 hours 56 minutes. This page uses the online figure.",
 "8982": "The share on time fell to 37% in fiscal 2020 and 40% in fiscal 2021, so most of the recent rise is a recovery. The gain since fiscal 2019 is two points, close to the cutoff for calling it about the same.",
}
# 311 complaint types whose volume more than doubled or fell by more than half since fiscal 2022 are noted by build.py.
