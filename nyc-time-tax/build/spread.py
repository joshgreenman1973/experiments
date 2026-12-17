"""For each big need: eq = the wait in everyday terms, var = how widely it varies. Sentences are functions so the
arithmetic runs on the live figures. v(id, year) is a city figure; year "now" is July to date."""
import datetime as dt, math
SCHOOL = dt.date(2026, 9, 10), dt.date(2027, 6, 28)  # first and last day for students, 2026-27
CAL = ["Public school calendar, 2026-27", "https://www.schools.nyc.gov/calendar/2026-2027-school-year-calendar"]
LEN = (SCHOOL[1] - SCHOOL[0]).days
W = "zero one two three four five six seven eight nine ten".split()
def word(n): return W[n] if n < 10 else str(n)
def date(d): return f"{['Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.'][d.month-1]} {d.day}"
def school(days): return round(100 * days / LEN), date(SCHOOL[0] + dt.timedelta(round(days)))
def after(d, days): return date(d + dt.timedelta(round(days)))
def clock(m):
    t = round(m * 60); a, b = divmod(t, 60); return f"{a} minute{'s' * (a != 1)}" + (f" {b} second{'s' * (b != 1)}" if b else "")
def halves(x):
    h = round(x * 2) / 2; return word(int(h)) + (" and a half" if h % 1 else "")
def slowest(avg, p15, p60):
    """Least the jobs over 60 days can have averaged, if every other job took as long as its bracket allows.
    Takes the worst case of the rounding in the published figures."""
    return min((m - a * 15 - (b - a) * 60) / (1 - b) for m in (avg - .05, avg + .05) for a in (p15 - .005, p15 + .005) for b in (p60 - .005, p60 + .005))
def tail(v): return math.floor(slowest(v("3157", 26), v("15852", 26) / 100, v("15853", 26) / 100) / 30.4)

ONLY = "The Mayor's Management Report gives an average and nothing about the slowest cases."
OFFICE = ["U.S. Citizenship and Immigration Services, processing times by office, read Dec. 16, 2026", "https://egov.uscis.gov/processing-times/"]
MEALS = "Thirty days is 90 meals."

SPREAD = {
 "cityfheps": dict(
  eq=lambda v: "A family found eligible on the first day of school, Sept. 10, would leave shelter on {1}, {0}% of the way through the school year.".format(*school(236)),
  var=lambda v: "The commissioner gave only an average. In a State Comptroller sample of 52 earlier cases, the average was 292 days and one household waited more than three years.",
  src=[["State Comptroller audit 2023-N-1, October 2024 (PDF)", "https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2025-23n1.pdf"], CAL],
  note="The auditors picked the 52 cases by judgment, so they don't stand for all cases. Their clock ran from the first shopping letter to leaving shelter."),
 "shelter": dict(
  eq=lambda v: "More than a full year. A family that applied on the first day of kindergarten, Sept. 10, 2026, and stayed that long would still be in shelter on {}.".format((SCHOOL[0] + dt.timedelta(round(v("4401", 26)))).strftime("%B %-d, %Y").replace("October", "Oct.")),
  var=lambda v: ONLY),
 "mold": dict(
  eq=lambda v: f"Of 20 families with a complex mold job, about {round(v('13836', 26) / 5)} had it finished within about two weeks.", var=lambda v: "The report doesn't say how late the late ones were."),
 "privrepair": dict(
  eq=lambda v: "Report a broken stove on the first of the month, and the typical complaint closes on the {}th.".format(1 + round(v("15437", 26))), var=lambda v: "65% of nonemergency problems were closed within 20 days in fiscal 2026, down from 71% the year before. The other 35% took longer."),
 "hraoffice": dict(
  eq=lambda v: f"Longer than a 90-minute movie, and {v('6367', 26) - v('6367', 19):.0f} minutes longer than in fiscal 2019.", var=lambda v: ONLY),
 "sickpay": dict(
  eq=lambda v: f"About {v('13689', 26) / 7:.0f} weekly paychecks before an investigation opens.", var=lambda v: "The Mayor's Management Report gives the middle case and nothing about the slowest ones."),
 "clinic": dict(
  eq=lambda v: f"Call on a Monday, and the opening is on Wednesday of the next week." if round(v("10773", 26)) == 9 else f"About {v('10773', 26) / 7:.1f} weeks.", var=lambda v: "By month, yes. The figure for adults ran from 9 days to 23 in fiscal 2026. The city doesn't break it down by hospital in this report."),
 "ambulance": dict(
  eq=lambda v: "That is {} longer than in fiscal 2019.".format(clock(v("10470", 26) - v("10470", 19))), var=lambda v: ONLY),
 "police": dict(
  eq=lambda v: "That is {} longer than in fiscal 2019.".format(clock(v("10558", 26) - v("10558", 19))), var=lambda v: ONLY),
 "ccrb": dict(
  eq=lambda v: f"About one year and {halves((v('2134', 26) - 365) / 30.4)} months.", var=lambda v: ONLY),
 "dna": dict(
  eq=lambda v: f"About {halves(v('3419', 26) / 30.4)} months. In fiscal 2019 it was about one.", var=lambda v: "The Mayor's Management Report gives the middle case and nothing about the slowest ones."),
 "s8list": dict(
  eq=lambda v: "The Housing Authority placed 462 applicants in Section 8 from July through September 2026. The list has about 202,000 families.",
  var=lambda v: "No figures are published on how long anyone on the list has waited.",
  note="Placements can include people who didn't come from the general list. The authority placed 7,546 applicants in fiscal 2026, up from 6,320, and credits the increase to public housing buildings being converted to Section 8."),
 "s8lease": dict(
  eq=lambda v: f"More than two months' rent at the old place. At this year's pace, about {halves(v('13635', 'now') / 30.4)}.", var=lambda v: "The Mayor's Management Report gives one typical figure and nothing about the slowest cases."),
 "nychaapt": dict(
  eq=lambda v: f"An apartment that empties on New Year's Day would fill on {after(dt.date(2027, 1, 1), v('3208', 26))}.", var=lambda v: ONLY),
 "nycharepair": dict(
  eq=lambda v: f"Report a broken ceiling on Labor Day, and the average plaster, paint or plumbing job would finish on {after(dt.date(2026, 9, 7), v('13828', 26))}.",
  var=lambda v: f"Very widely. {v('15852', 26):.0f}% of requests were resolved within 15 days and {v('15853', 26):.0f}% within 60. For the average to reach {v('3157', 26):.0f} days, the slowest {100 - v('15853', 26):.0f}% had to average at least {tail(v)} months.",
  note="The figure for the slowest requests was worked out for this page. It assumes the three published numbers cover the same requests and that every faster job took as long as its bracket allows, so the true figure is probably higher."),
 "lottery": dict(
  eq=lambda v: f"About {halves(v('13627', 26) / 30.4)} months' rent somewhere else.",
  var=lambda v: f"Widely. {v('13624', 26):.0f}% of apartments had an approved applicant within three months and {v('13625', 26):.0f}% within six, so {100 - v('13625', 26):.0f}% took longer than six. In fiscal 2025, the latest figure, {v('13626', 25):.0f}% took more than two years."),
 "rentfreeze": dict(
  eq=lambda v: f"About one month's rent. At this year's pace, about {halves(v('9339', 'now') / 30.4)} months' rent.", var=lambda v: ONLY),
 "snap": dict(
  eq=lambda v: f"{MEALS} {100 - v('4116', 26):.0f} in 100 applicants waited past their deadline.", var=lambda v: "The report doesn't say how late the late ones were."),
 "cash": dict(
  eq=lambda v: f"The 30-day limit is already long enough for a month's rent to come due. {100 - v('4185', 26):.0f} in 100 applicants waited past it.", var=lambda v: "The report doesn't say how late the late ones were."),
 "ui": dict(
  eq=lambda v: "Twenty-one days is three weekly paychecks. Seventy days is 10.",
  var=lambda v: f"{v('UI70', 26):.0f}% of first payments took more than 70 days in the year ending June 2026, up from {v('UI70', 19):.0f}% in the year ending June 2019."),
 "wages": dict(
  eq=lambda v: f"About {72 / 7:.0f} weekly paychecks. The longest, 409 days, is {409 / 7:.0f}.",
  var=lambda v: "The investigation that follows can take far longer. An earlier audit found 80% of 1,155 New York City wage cases received from January 2019 to July 2021 weren't finished within the one-year target the auditors applied. A follow-up found all 18 city cases in a later sample, from October 2024 through November 2025, closed within a new 180-day limit.",
  src=[["State Comptroller audit 2022-S-17, January 2024 (PDF)", "https://www.osc.ny.gov/files/state-agencies/audits/pdf/sga-2024-22s17.pdf"]]),
 "ccvoucher": dict(
  eq=lambda v: "A baby born in May 2025, when the city stopped giving new vouchers, turned 19 months old in December 2026.", var=lambda v: "No figures are published on how long families have waited."),
 "iep": dict(
  eq=lambda v: "Sixty days is {0}% of the school year. Consent given on the first day of school, Sept. 10, means a meeting by {1}.".format(*school(60)),
  var=lambda v: "Widely by neighborhood. District 2, which covers much of Manhattan below Harlem, held 91% of meetings on time. District 5 in Harlem held 44%. The report doesn't say how late the late ones were.", src=[CAL],
  note="District shares are worked out from the counts in the report."),
 "iepserv": dict(
  eq=lambda v: f"Enough students to fill about {round(12942 / 25, -1):.0f} classrooms of 25.", var=lambda v: "The report doesn't say how long students went without."),
 "preschool": dict(
  eq=lambda v: f"For a child who just turned 3, the 60-day limit is {100 * 60 / 1096:.0f}% of a lifetime.",
  var=lambda v: "Widely by neighborhood. District 10 in the northwest Bronx held 57% of meetings on time. District 21 in southern Brooklyn held at least 97%. The report doesn't say how late the late ones were.",
  note="District shares are worked out from the counts in the report. Small counts are hidden there, so the District 21 share is a minimum."),
 "hearing": dict(
  eq=lambda v: "{0}% of a school year. A case assigned on the first day of school, Sept. 10, would close on {1}.".format(*school(v("15209", 26))),
  var=lambda v: f"{100 - v('15208', 26):.0f}% of cases ran past the legal time limit, including extensions. The report doesn't say by how much.", src=[CAL]),
 "ei": dict(
  eq=lambda v: f"For a 1-year-old, the 30-day limit is {100 * 30 / 365:.0f}% of a lifetime.", var=lambda v: "The testimony doesn't say how late the late services were."),
 "ssdi": dict(
  eq=lambda v: "A little over six months of rent or mortgage payments.", var=lambda v: "Social Security publishes the average. I found no figure for how long the slowest first decisions take."),
 "homecare": dict(
  eq=lambda v: f"About {v('4154', 26):.0f} mornings of getting up, washed and dressed without the aide.", var=lambda v: ONLY),
 "foil": dict(
  eq=lambda v: f"A request filed on New Year's Day would close on {after(dt.date(2027, 1, 1), v('FOIL', 26))}.",
  var=lambda v: "Widely by agency. Of requests filed in fiscal 2026, the Buildings Department closed [[dob]]% within 150 days, the Police Department [[nypd]]% and the Fire Department [[fdny]]%. In fiscal 2019 the Police Department closed [[nypd19]]% within 150 days."),
 "cashyes": dict(
  eq=lambda v: f"About {round(v('10776', 26) / 5)} of every 20 applications are approved.", var=lambda v: "The citywide report doesn't break the approval rate down."),
 "keepsnap": dict(
  eq=lambda v: "Nearly two in three closed cases ended over a missed step.", var=lambda v: "From July through September 2025 the share was 62%, with 21,017 failures to renew. Among the four largest racial and ethnic groups, the share from October through December ran from 62% for Black households to 65% for white households.",
  src=[["Human Resources Administration, food stamp cases closed by reason and ethnicity (PDF)", "https://www.nyc.gov/assets/hra/downloads/pdf/news/ll168-170/fy26q2/2025-Oct-Dec-SNAP-1-Cases-Closed-by-Ethnicity.pdf"]]),
 "keepcash": dict(
  eq=lambda v: "About two in three closed cases ended over a missed step.", var=lambda v: "From July through September 2025 the share was 60%. That counts 6,115 cases the city printed under a Social Security card code. The code and the numbers in other quarters suggest they were missed interviews. Without them the share is 46%."),
 "fairfares": dict(
  eq=lambda v: "Under the new limit, about 14 of every 20 people who qualify weren't signed up, using June's enrollment.", var=lambda v: "The report doesn't break the share down by neighborhood or age."),
 "snaptake": dict(
  eq=lambda v: "Of every 20 people who appeared eligible, about four went without.", var=lambda v: "The estimate is for the whole city."),
 "newhome": dict(
  eq=lambda v: "A child who starts high school the day the application is filed would graduate before the building is done.",
  var=lambda v: "The report gives averages. One of its examples, a 571-apartment office conversion at 55 Broad Street, took about three and a half years from filing plans to leasing. Another, Glenmore Manor, an affordable building with 230 apartments, took about eight years from choosing a builder to being ready for tenants."),
 "zoning": dict(
  eq=lambda v: f"About {v('15641', 26) / 30.4:.0f} months, before the seven months of public review.",
  var=lambda v: f"38% of these projects got there within 15 months in fiscal 2026. Simple zoning changes took a median of {v('15638', 26):.0f} days. Large ones that need a full environmental impact statement took 659, but that is based on five projects. The median was 369 the year before."),
 "permit": dict(
  eq=lambda v: f"About {v('11213', 26) / 5:.0f} weeks, counting weekends.", var=lambda v: "The Mayor's Management Report gives an average for all applications together and nothing about the slowest ones."),
 "electric": dict(
  eq=lambda v: f"Ask on a Monday, and the first opening is about {v('11092', 26) / 5:.1f} weeks later. At this year's pace it is about {v('11092', 'now') / 5:.1f}.", var=lambda v: ONLY),
 "shed": dict(
  eq=lambda v: f"The average shed has been up more than a year and a half.", var=lambda v: "Very widely. More than half the sheds standing on Dec. 16, 2026, had been up less than a year. Another 954 had been up more than three years, 342 of those for more than five."),
 "park": dict(
  eq=lambda v: "A child who was 5 when design began would be 8 when the gates opened.",
  var=lambda v: "Widely. One in 10 projects finished in fiscal 2026 took more than [[pk90]] months. The [[pkbn]] with a restroom in the title finished in fiscal 2024 through 2026 took a median of [[pkb]] months, about [[pkby]] years."),
 "schoolfix": dict(
  eq=lambda v: f"About {round((100 - v('15825', 26)) / 10)} in 10 projects ran late.", var=lambda v: "The report doesn't say how late the late ones were."),
 "dining": dict(
  eq=lambda v: "Nearly 20 months. An application filed on April 1, 2024, would have been approved on Nov. 22, 2025.",
  var=lambda v: "58 of the first applications, from March 2024, were still pending more than two years later. Fifteen of the applications submitted in 2024 got a license within eight months."),
 "nonprofit": dict(
  eq=lambda v: f"More than a year of payroll before the first invoice is paid.", var=lambda v: "Widely by agency, from 69 days to 765."),
 "va": dict(
  eq=lambda v: f"About {69.5 / 7:.0f} weekly paychecks.",
  var=lambda v: "Of 18,341 disability and pension claims open in New York State on Dec. 12, 2026, 16% had been waiting more than 125 days, the department's own mark for a backlog.",
  src=[["Monday Morning Workload Report, Dec. 12, 2026 (spreadsheet)", "https://department.va.gov/vba/wp-content/uploads/sites/78/2026/12/MMWR-12-12-2026.xlsx"]]),
 "citizen": dict(
  eq=lambda v: f"Apply on New Year's Day, and the typical decision comes around {after(dt.date(2027, 1, 1), 7.6 * 30.4)}.",
  var=lambda v: "One applicant in five waited more than 15 months in Brooklyn, 14.5 in Queens and 12.5 at the Manhattan office.", src=[OFFICE],
  note="The office figures are the time within which 80% of cases were finished over the past six months, for cases that were decided."),
 "green": dict(
  eq=lambda v: f"The 6.6 months for a work permit is about {6.6 * 30.4 / 7:.0f} weekly paychecks.",
  var=lambda v: "One family-based applicant in five waited more than 18.5 months in Queens, 18 in Brooklyn and 12 at the Manhattan office.", src=[OFFICE],
  note="The office figures are the time within which 80% of cases were finished over the past six months, for cases that were decided."),
}
# label, anchor, who the 20 people are, [(share, caption)], closing sentence
def charts(v, sr, FOILROW):
    a, b = v("15852", 26), v("15853", 26)
    l3, l6 = v("13624", 26), v("13625", 26); by = {x["label"]: x for x in sr}
    return [
     ("Getting a repair done in public housing", "nycharepair", [(a, "within 15 days"), (b - a, "16 to 60 days"), (100 - b, "more than 60 days")], f"The average is {v('3157', 26):.0f} days. The slowest group averaged at least {tail(v)} months."),
     ("Getting approved for a housing lottery apartment", "lottery", [(l3, "within three months"), (l6 - l3, "three to six months"), (100 - l6, "more than six months")], f"The middle case took {v('13627', 26):.0f} days. In fiscal 2025, {v('13626', 25):.0f}% took more than two years."),
     FOILROW,
    ] + [
     (name, "sr-" + k, [(50, f"within {by[k]['p50']} day{'s' * (by[k]['p50'] > 1)}"), (40, f"{by[k]['p50'] + 1} to {by[k]['p90']} days"), (10, f"more than {by[k]['p90']} days")], f"Reported to 311. {by[k]['open'] * 100:.0f}% were still open.")
     for k, name in (("Street light out", "Getting a complaint about a dark street light closed"), ("Pothole", "Getting a pothole complaint closed"), ("Graffiti", "Getting a graffiti complaint closed"))]

# Typed-in waits: how days are counted, the legal or agency deadline, and the earlier figure for the trend (year, value, slower is up?)
LAW = "a legal deadline"
TYPED = {
 "cashyes": dict(days=None, word={"longer": "Lower share", "shorter": "Higher share", "same": "About the same"}),
 "keepsnap": dict(days=None, trend=("longer", "Larger share", "From 59% from October through December 2024 to 64% in the same months of 2025. It was 65% in those months of 2023")),
 "keepcash": dict(days=None, trend=("longer", "Larger share", "From 57% from October through December 2024 to 66% in the same months of 2025. It was 77% in those months of 2023")),
 "fairfares": dict(days=None, trend=("shorter", "More signed up", "Enrollment went from 58,946 in June 2019, the program's first year, to 384,914 in June 2026")),
 "snaptake": dict(days=None, trend=("none", "No earlier figure", "The report's method was used for one year")),
 "newhome": dict(days=None, trend=("none", "No earlier figure", "The report gives one average")),
 "shed": dict(days="calendar", trend=("longer", "Longer", "From 497 days in July 2023 to 557 in March 2026, and 572 in December")),
 "dining": dict(days="unstated", trend=("none", "No earlier figure", "The program began in March 2024")),
 "nonprofit": dict(days="unstated", trend=("longer", "Longer", "Up 16% from fiscal 2019 to fiscal 2024, the latest year. Down 35% from fiscal 2018")),
 "mold": dict(days="calendar"), "foil": dict(days="calendar"),
 "cityfheps": dict(days="unstated"), "iep": dict(days="calendar"), "preschool": dict(days="calendar", goal=("100%", LAW, False)),
 "iepserv": dict(days=None, trend=("same", "About the same", "7% of students in 2024-25 (11,904) and 7% in 2025-26")),
 "ccvoucher": dict(days=None, trend=("none", "No earlier figure", "The list began in May 2025")),
 "ei": dict(days="unstated", trend=("same", "About the same", "55% in fiscal 2023 and 55% in fiscal 2025, the latest year")),
 "wages": dict(days="unstated", trend=("none", "No earlier figure", "One sample")), "va": dict(days="unstated", trend=("none", "No earlier figure", "The page shows the current month only")),
 "green": dict(days=None), "citizen": dict(days=None), "ssdi": dict(days="unstated"), "ui": dict(days="calendar"),
 "snap": dict(days="calendar"), "cash": dict(days="unstated"), "s8list": dict(days=None),
}
