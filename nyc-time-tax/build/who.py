"""Who has a hand in each decision, by level of government: (body, what it does).
NEEDS = cards. LIST and SR = the longer list, where the reporting city agency is filled in by build.py and only
extra city bodies and any state or federal role are written here. An entry with no state or fed key is the city alone.
The test: does this level decide the case, set rules the decision turns on, or hear the appeal? Laws that apply to everything are left out."""
HRA = "Human Resources Administration, part of the Department of Social Services"
HPD = "Department of Housing Preservation and Development"
DOE = "Education Department"
NYCHA = "Housing Authority"
OTDA = "Office of Temporary and Disability Assistance"
HUD = "Department of Housing and Urban Development"
SED = "State Education Department"
_snap = dict(city=[(HRA, "takes the application, runs the interview and decides")], state=[(OTDA, "supervises the city and hears appeals")], fed=[("Department of Agriculture", "sets who qualifies and the deadlines, and pays for the benefits")])
_cash = dict(city=[(HRA, "takes the application, runs the interview and decides")], state=[(OTDA, "sets who qualifies and how much they get, and hears appeals")], fed=[("Department of Health and Human Services", "pays part of the cost for families with children and sets work rules tied to the money")])
def renew(d): return dict(d, city=[(HRA, "processes the renewal and decides whether to close the case")])
_iep = dict(city=[(DOE, "evaluates the student, holds the meeting and arranges services")], state=[(SED, "sets the deadlines and monitors the city")], fed=[("Department of Education", "enforces the Individuals with Disabilities Education Act, which creates the right to services")])
NEEDS = {
 "cityfheps": dict(city=[(HRA, "decides who qualifies and approves the apartment and rent"), ("Department of Homeless Services", "runs the shelters and helps with the search")]),
 "shelter": dict(city=[("Department of Homeless Services", "decides whether a family is eligible and places it"), (HRA, "handles the rent vouchers many families leave with")], state=[(OTDA, "sets shelter eligibility rules and hears appeals")]),
 "s8list": dict(city=[(NYCHA, "keeps the list and decides who gets a voucher")], fed=[(HUD, "pays for the vouchers and sets income limits and program rules")]),
 "s8lease": dict(city=[(HPD, "issues the voucher, inspects the apartment and approves the rent")], fed=[(HUD, "pays for the vouchers and sets inspection and rent rules")]),
 "nychaapt": dict(city=[(NYCHA, "repairs the empty apartment and picks the next tenant from its list")], fed=[(HUD, "pays much of the cost and sets admission rules")]),
 "nycharepair": dict(city=[(NYCHA, "takes the request, schedules it and does the work")], fed=[(HUD, "pays much of the cost and sets housing standards"), ("Federal monitor", "oversees the Housing Authority under a 2019 agreement with the federal government")]),
 "mold": dict(city=[(NYCHA, "inspects and does the repair")], fed=[("Federal court", "oversees a settlement with tenants that sets repair deadlines"), ("Federal monitor", "oversees the Housing Authority under a 2019 agreement with the federal government")]),
 "privrepair": dict(city=[(HPD, "inspects, issues the violation and closes the complaint")], fed=[(HUD, "pays part of the cost of code enforcement through block grants")]),
 "lottery": dict(city=[("The building's marketing agent, a private company", "reviews each applicant first"), (HPD, "sets lottery rules and signs off on the agent's decision"), ("Housing Development Corporation", "does the same for buildings it finances")], state=[("State Legislature", "sets the income limits for buildings that get state-authorized tax breaks")], fed=[(HUD, "publishes the income limits that decide who qualifies")]),
 "rentfreeze": dict(city=[("Department of Finance", "decides most applications"), (HPD, "decides applications from older tenants in Mitchell-Lama and some other government-aided buildings"), ("City Council", "votes on the income limit, up to the state's ceiling")], state=[("State Legislature", "wrote the law behind the program, including the ceiling on the income limit")]),
 "snap": _snap, "snaptake": _snap, "keepsnap": renew(_snap), "cash": _cash, "cashyes": _cash, "keepcash": renew(_cash),
 "hraoffice": dict(city=[(HRA, "runs and staffs the offices")]),
 "sickpay": dict(city=[("Department of Consumer and Worker Protection", "reviews the complaint and decides whether to investigate, under city law")]),
 "ui": dict(state=[("Department of Labor", "decides the claim and pays")], fed=[("Department of Labor", "sets the timeliness standard and pays for administration")]),
 "wages": dict(state=[("Department of Labor", "takes the claim, investigates and orders payment")]),
 "ssdi": dict(state=[(OTDA, "makes the medical decision on the first application, through its Division of Disability Determinations")], fed=[("Social Security Administration", "sets the rules, checks work history and pays")]),
 "va": dict(fed=[("Department of Veterans Affairs", "decides the claim and pays")]),
 "citizen": dict(fed=[("Citizenship and Immigration Services", "interviews the applicant and decides"), ("FBI", "runs fingerprint and name checks")]),
 "green": dict(fed=[("Citizenship and Immigration Services", "reviews the application and decides"), ("State Department", "controls when visas are available in categories with a yearly limit")]),
 "ccvoucher": dict(city=[("Administration for Children's Services", "decides for most low-income families and keeps the waiting list"), (HRA, "decides for families on cash assistance")], state=[("Office of Children and Family Services", "sets program rules and passes state and federal money to the city"), (OTDA, "hears appeals")], fed=[("Department of Health and Human Services", "pays part of the cost and sets basic rules")]),
 "iep": _iep, "iepserv": _iep,
 "preschool": dict(_iep, city=[(DOE, "arranges the evaluation, holds the meeting and arranges services")], state=[(SED, "approves the evaluators parents choose from, sets the deadlines and monitors the city")]),
 "hearing": dict(city=[("Office of Administrative Trials and Hearings", "provides the hearing officer who decides"), (DOE, "is the other side in the case")], state=[(SED, "certifies hearing officers and hears appeals")], fed=[("Department of Education", "enforces the Individuals with Disabilities Education Act, which creates the right to a hearing")]),
 "ei": dict(city=[("Department of Health and Mental Hygiene", "runs the program in the city, approves the plan and finds a provider")], state=[("Department of Health", "sets the rules and what providers are paid")], fed=[("Department of Education", "enforces the Individuals with Disabilities Education Act, which the program falls under")]),
 "homecare": dict(city=[(HRA, "decides on care and starts it for the small group it handles directly")], state=[("Department of Health", "runs Medicaid, sets who qualifies, hires the assessor who examines the person and oversees the private plans that serve most people"), (OTDA, "hears appeals")], fed=[("Centers for Medicare and Medicaid Services", "pays part of the cost and approves the state's rules")]),
 "clinic": dict(city=[("NYC Health + Hospitals", "runs the clinics and sets the appointment schedule")]),
 "ambulance": dict(city=[("Fire Department", "answers the medical call, dispatches and runs most 911 ambulances"), ("Police Department", "runs the 911 call center that picks up first")]),
 "police": dict(city=[("Police Department", "answers the call, dispatches and responds")]),
 "ccrb": dict(city=[("Civilian Complaint Review Board", "investigates and decides whether misconduct happened"), ("Police Department", "supplies the evidence, and the commissioner has the last word on discipline")], state=[("State civil service law", "limits how long the city has to bring disciplinary charges")]),
 "dna": dict(city=[("Office of Chief Medical Examiner", "tests the evidence and writes the report"), ("Police Department", "collects the kit and sends it to the lab")], state=[("Commission on Forensic Science", "accredits the lab"), ("State law", "gives police 10 days to send in a sexual assault kit and the lab 90 days to report")], fed=[("FBI", "sets quality standards for labs that use the national DNA database")]),
 "foil": dict(city=[("Each city agency", "searches for its own records and decides what to release and what to withhold"), ("Department of Records and Information Services", "runs the website where requests are filed")], state=[("State Legislature", "wrote the Freedom of Information Law, which sets the deadlines and exemptions"), ("State courts", "decide challenges to a denial")]),
 "fairfares": dict(city=[(HRA, "decides who qualifies and signs them up")], state=[("Metropolitan Transportation Authority, a state authority", "runs the fare system that applies the discount")]),
 "newhome": dict(city=[("Department of Buildings", "approves the plans, issues permits and does the final inspections"), ("Fire, Environmental Protection, Transportation and other departments", "approve their own parts"), (HPD, "approves and finances affordable projects"), ("Department of City Planning", "reviews projects that need a zoning change")], state=[("State environmental review law", "decides which projects need a review and exempts some housing")]),
 "zoning": dict(city=[("Department of City Planning", "reviews the application before it becomes public"), ("City Planning Commission", "votes on it after the public review"), ("City Council", "votes next on many applications, but not on those in a faster track created in 2025"), ("An affordable housing appeals board", "can overrule the Council on affordable housing. Its members are the mayor, the Council speaker and the borough president")], state=[("State environmental review law", "decides which projects need a review and exempts some housing")]),
 "permit": dict(city=[("Department of Buildings", "reviews the plans and approves them"), ("Landmarks Preservation Commission", "must also approve work on landmarks"), ("Board of Standards and Appeals", "hears appeals of Buildings Department decisions and can vary zoning rules")]),
 "electric": dict(city=[("Department of Buildings", "does electrical, construction and plumbing inspections"), ("Fire Department", "does fire alarm inspections")]),
 "shed": dict(city=[("Department of Buildings", "requires the shed, issues the permit and approves taking it down")]),
 "park": dict(city=[("Parks Department", "designs the project, hires the contractor and oversees the work"), ("Public Design Commission", "approves the design"), ("City Comptroller", "registers the contract")], state=[("State contracting law", "requires most construction contracts to go to the lowest responsible bidder")]),
 "schoolfix": dict(city=[("School Construction Authority", "designs the project, hires the contractor and oversees the work"), (DOE, "sets the priorities in its capital plan"), ("Panel for Educational Policy", "approves the capital plan"), ("Mayor and City Council", "approve the money")], state=[(SED, "pays part of the cost through state building aid")]),
 "dining": dict(city=[("Department of Transportation", "reviews the application and issues the license"), ("A community board", "reviews sidewalk cafe applications and makes a recommendation"), ("City Council", "can take up a sidewalk cafe application and reject it"), ("City Comptroller", "registers the agreement"), ("Landmarks Preservation Commission", "must also approve setups at landmarks")], state=[("State Liquor Authority", "decides whether alcohol can be served outside")]),
 "nonprofit": dict(city=[("The agency that hired the nonprofit", "writes the contract and approves the bills"), ("Mayor's Office of Contract Services", "sets the process and runs the online system"), ("City Comptroller", "registers the contract, which has to happen before payment")]),
}
_sche = dict(city=[("City Council", "sets the income limit within the state's range")], state=[("State Legislature", "wrote the law behind the exemption, including the income limits the city can choose from")])
_dna = dict(city=[("Police Department", "collects the evidence and sends it to the lab")], state=NEEDS["dna"]["state"][:1], fed=NEEDS["dna"]["fed"])
_hud = dict(fed=[(HUD, "pays much of the cost and sets housing standards"), ("Federal monitor", "oversees the Housing Authority under a 2019 agreement with the federal government")])
LIST = {
 "15434": dict(fed=[(HUD, "pays part of the cost of code enforcement through block grants")]), "15432": dict(fed=[(HUD, "pays part of the cost of code enforcement through block grants")]), "12376": _hud, "3160": _hud, "3190": dict(fed=[(HUD, "sets rules on transfers, including for victims of domestic violence")]),
 "2965": dict(city=[("Richmond County Clerk", "records the documents for Staten Island. The Department of Finance records them for the other four boroughs")]),
 "15638": dict(city=[("City Planning Commission", "reviews it")], state=[("State environmental review law", "decides which projects need a review and exempts some housing")]),
 "13651": dict(city=[("Department of Homeless Services", "refers households from shelter")]),
 **{i: dict(NEEDS["lottery"], city=[NEEDS["lottery"]["city"][0], ("Housing Development Corporation", "signs off on applicants in buildings it finances")]) for i in ("13623", "13624")},
 "11227": _sche, "11231": _sche, "15088": _dna, "3420": _dna,
 "2405": dict(city=[("Board of Correction", "sets minimum standards for health care in the jails"), ("NYC Health + Hospitals", "provides the care in the jails")], state=[("Commission of Correction", "sets minimum standards for jails")]),
 "10936": dict(state=[("Department of Motor Vehicles", "issues the driver license an applicant must already have")]),
 "2923": dict(state=[("Public Service Commission", "regulates Con Edison, the private utility that does the repair")]),
 "13741": dict(city=[("The agency that brought the case", "makes the final decision in many cases, after the judge's recommendation")]),
 "10991": dict(city=[("The agency that wrote the summons", "brings the case")]),
 "10720": dict(state=[("State civil service law", "requires competitive exams for most city jobs")]),
 "6301": {}, "926": dict(city=[("Fire Department", "inspects hydrants and reports broken ones")]),
 "15947": dict(state=[(OTDA, "sets the rules for the benefits and hears appeals")]),
 "10472": {}, "6365": {},
}
SR = {"Getting a dirty tap water complaint closed": dict(state=[("Department of Health", "enforces drinking water standards")], fed=[("Environmental Protection Agency", "sets drinking water standards")])}
