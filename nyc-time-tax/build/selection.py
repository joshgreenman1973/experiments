"""What the tracker follows, and what each row is called.

mmr: (indicator id, section, label, who waits, unit, note)
Units are the unit of the published number: min, hr, day, bday (business days).
Every label was written against the indicator's official definition, not its title.
"""
SECTIONS = {
    "phone": "On the phone",
    "line": "In line, in person",
    "emergency": "In an emergency",
    "health": "Health and care",
    "repairs": "Repairs at home",
    "streets": "Streets, water and lights",
    "housing": "Getting housing",
    "benefits": "Benefits and tax breaks",
    "permits": "Licenses, permits and city jobs",
    "records": "Records and documents",
    "justice": "Justice and oversight",
}

GREETER = "The clock runs from meeting a greeter to being seen. The city's older title for this measure, “wait time to speak with a customer service agent,” reads like a phone wait; the definition says it is in person."
CO = "The clock starts when the building gets its certificate of occupancy, not when the applicant applied. The wait from application is longer."
SUBSIDY = "Counts approvals, denials and applications sent back as incomplete."

# Labels and "who" text for ids that came over from the cloud version live in
# carried.json. Entries here override them.
OVERRIDE = {
    "268":   dict(sec="phone", label="Reaching a 311 operator", note="The clock starts after the recorded messages end."),
    "10928": dict(sec="phone", label="Reaching a Taxi and Limousine Commission agent"),
    "6367":  dict(sec="line", label="Being seen at a Human Resources Administration office", who="People seeking food stamps, cash assistance and other benefits", note=GREETER),
    "5949":  dict(sec="line", label="Being seen by the homeless services agency", who="People seeking shelter or help from the agency", note=GREETER + ""),
    "6301":  dict(sec="line", label="Being seen at a Fire Department service counter", who="Businesses and contractors with fire permits and inspections", note=GREETER),
    "6433":  dict(sec="line", label="Reaching a NYCHA customer service agent", who="Public housing tenants", note="The definition describes an in-person wait. The report's own text credits a 2026 drop partly to a new virtual agent, which suggests phone calls. The city's documents don't settle which it is."),
    "6345":  dict(sec="line", label="Being seen at a housing department office", who="Tenants and owners with business at HPD", note=GREETER),
    "5751":  dict(sec="line", label="Being seen at the Commission on Human Rights", who="People reporting discrimination", note="The clock runs from arrival, or from the scheduled appointment time, to meeting a specialist or attorney."),
    "6059":  dict(sec="line", label="Being seen at a Department of Finance office", who="People with tax, parking or property business", note="The clock starts when the visitor takes a numbered ticket."),
    "5993":  dict(sec="line", label="Being seen at a Buildings Department office", who="Owners, contractors and residents", note="The clock starts when the visitor takes a numbered ticket."),
    "5905":  dict(sec="line", label="Being seen at a water and sewer office", who="Water customers", note=GREETER),
    "3088":  dict(label="Being seen at the taxi commission's Long Island City office"),
    "3451":  dict(label="Being seen at the city's business licensing center"),
    "2989":  dict(label="Contesting a parking ticket in person, start to finish", note="The clock runs from taking a numbered ticket to the end of the hearing, so it includes the hearing itself."),
    "2405":  dict(sec="health", label="Seeing medical staff in a jail clinic"),
    "924":   dict(note="The clock starts when the broken main is shut off, not when it breaks or is reported."),
    "890":   dict(note="A complaint also counts as resolved if inspectors find no backup or find the problem is in a private pipe."),
    "15431": dict(note="Counts the first inspection attempt, whether or not the inspector got in."),
    "15434": dict(note="Counts the first inspection attempt, whether or not the inspector got in."),
    "15437": dict(note="Closed doesn't always mean fixed. Problems can also close after a call to the tenant or repeated failed attempts to get in."),
    "5511":  dict(unit="bday", label="Buildings Department visiting a site after a nonemergency complaint", note="The definition counts work days."),
    "13634": dict(label="Section 8 from the housing department: application to voucher", note="The title says median; the definition says average. Includes incomplete applications. Excludes time on a waiting list."),
    "13635": dict(label="Section 8 from the housing department: voucher to signed lease", note="The title says median; the definition says average. Includes the voucher holder's apartment search."),
    "13627": dict(label="Housing lottery: new building opening to applicant approval", note=CO),
    "13623": dict(label="Housing lottery: new building opening to nearly all approvals", note=CO),
    "13651": dict(label="Homeless household moving into a set-aside apartment in a new building", note="The clock starts at the building's temporary certificate of occupancy and ends when the household leaves shelter."),
    "3208":  dict(label="NYCHA refilling a vacant apartment", note="No one person waits this long. It is how long an apartment sits empty between tenants."),
    "11227": dict(note=SUBSIDY), "9339": dict(note=SUBSIDY), "10796": dict(note=SUBSIDY),
    "10936": dict(note="Includes the applicant's own time completing requirements. The agency's share was about four days in fiscal 2026."),
    "10736": dict(note="Excludes applications put under long-term investigation, so the slowest cases are missing."),
    "2267":  dict(note="Excludes applications put under long-term investigation, so the slowest cases are missing. The city says one unusually long case raised the fiscal 2026 average, which covers eight approvals."),
    "2965":  dict(note="Excludes Staten Island, where the county clerk records property documents."),
    "12300": dict(label="Background check for a senior or sensitive city job"),
    "3409":  dict(note="The clock starts after the autopsy is complete."),
    "2317":  dict(sec="justice", label="Discrimination complaints: average age of open cases", note="This is how long open cases have been waiting so far. It isn't the time to resolve a case.", pending=True),
    "13741": dict(note="Counts only the time after the record closes, not the proceeding before it."),
    "11096": dict(note="The clock stops when the remains are ready to be released. Release to a funeral director is timed separately. Fiscal 2020's figure of 6 minutes looks like an error and isn't shown.", drop_years=[2020]),
}

# Added locally. Not in the cloud version.
ADDED = [
    ("10773", "health", "New adult primary care appointment at a public hospital", "Patients new to NYC Health + Hospitals", "day", "Measured to the third available opening, a standard that screens out flukes like last-minute cancellations."),
    ("10774", "health", "New pediatric appointment at a public hospital", "Children new to NYC Health + Hospitals", "day", "Measured to the third available opening, a standard that screens out flukes like last-minute cancellations."),
    ("4154", "health", "Starting home care after applying", "Older and disabled New Yorkers on Medicaid", "day", None),
    ("11195", "streets", "Wheelchair-accessible taxi arriving", "Riders who use wheelchairs", "min", "Covers completed trips. About 15% of requests in fiscal 2026 went unfilled."),
    ("2922", "streets", "Fixing a street light: city crews", "Anyone on a dark block", "day", None),
    ("2923", "streets", "Fixing a street light: Con Edison", "Anyone on a dark block", "day", "Applies when the fault is in the utility's power supply."),
    ("15275", "streets", "Closing a pothole repair", "Drivers, cyclists and bus riders", "day", None),
    ("15433", "repairs", "First inspection of a lead paint complaint", "Tenants, mostly with young children", "day", "Counts the first inspection attempt, whether or not the inspector got in."),
    ("15432", "repairs", "First inspection of other emergency complaints", "Tenants in private buildings", "day", "Counts the first inspection attempt. Excludes heat, lead paint and immediate emergencies."),
    ("11231", "benefits", "Disabled homeowner exemption: first application", "Homeowners with disabilities", "day", SUBSIDY),
    ("15276", "permits", "Business license from the consumer agency", "Small businesses and vendors", "day", "Covers new and renewal applications and leaves out time spent waiting on the applicant. Excludes licenses needing outside approval, special inspections or long legal review."),
    ("11213", "permits", "Construction filing to approval", "Owners, architects and contractors", "bday", "Includes time the applicant spends answering objections."),
    ("11091", "permits", "Construction inspection after requesting one", "Owners and contractors", "bday", "Measured to the first date an inspector is available."),
    ("11092", "permits", "Electrical inspection after requesting one", "Owners and electricians", "bday", "Measured to the first date an inspector is available."),
    ("11093", "permits", "Plumbing inspection after requesting one", "Owners and plumbers", "bday", "Measured to the first date an inspector is available."),
    ("SIMPLEZONING", "permits", "Simple zoning change: start to public review", "Owners and developers", "day", "Covers only the stage before public review begins."),
    ("EASZONING", "permits", "Zoning change with an environmental assessment: start to public review", "Owners and developers", "day", "Covers only the stage before public review begins."),
    ("13689", "justice", "Opening an investigation into a labor law complaint", "Workers owed sick leave or stable schedules", "day", None),
    ("10991", "justice", "Decision after a city summons hearing", "People and businesses fighting a summons", "day", None),
    ("SPECIALED", "justice", "Special education hearing: officer appointed to case closed", "Students with disabilities and their parents", "day", "Excludes the time between a parent's complaint and the appointment of a hearing officer."),
    ("15088", "justice", "DNA results in a gun case", "Victims, defendants and investigators", "day", None),
    ("3420", "justice", "DNA results in a property crime", "Victims, defendants and investigators", "day", None),
]
NAMED = {  # ids looked up by exact title at build time
    "SIMPLEZONING": ("DCP", "Median days for simple zoning action projects to enter public review"),
    "EASZONING": ("DCP", "Median days for zoning actions with CEQR (EAS) to enter public review"),
    "SPECIALED": ("OATH", "Average time from appointment to OATH Special Education Hearing Officer to case closure"),
}

# Share handled on time. Higher is better.
ONTIME = [
    ("6365", "HRA calls answered within 30 seconds", "Human Resources Administration", "30 seconds"),
    ("6431", "NYCHA calls answered within 30 seconds", "Housing Authority", "30 seconds"),
    ("271", "311 calls answered within 30 seconds", "311", "30 seconds"),
    ("4185", "Cash assistance applications decided on time", "Human Resources Administration", "30 days, required"),
    ("4116", "Food stamp applications decided on time", "Human Resources Administration", "30 days, or 7 if expedited, required"),
    ("15947", "HIV/AIDS rental assistance applications decided on time", "Human Resources Administration", "30 days, required"),
    ("13853", "Child care assistance applications decided on time", "Administration for Children's Services", "30 days"),
    ("10787", "IDNYC cards mailed on time", "Human Resources Administration", "14 business days"),
    ("13624", "Housing lottery applicants approved within three months", "Housing Preservation and Development", "three months"),
    ("13835", "NYCHA simple mold repairs done on time", "Housing Authority", "7 days"),
    ("13836", "NYCHA complex mold repairs done on time", "Housing Authority", "15 days"),
    ("15817", "Missed trash collections resolved on time", "Sanitation", "5 days"),
    ("8859", "Street light outages closed on time", "Transportation", "10 days"),
    ("9042", "Tree-damaged sidewalk requests given a first look on time", "Parks", "30 days"),
    ("8982", "Rodent complaints acted on in time", "Health and Mental Hygiene", "14 days"),
]

# 311 requests: agency, complaint_type, descriptor, label, what "closed" tends to mean
SR = [
    ("DOT", "Street Condition", "Pothole", "Pothole"),
    ("DOT", "Street Light Condition", "Street Light Out", "Street light out"),
    ("DSNY", "Dirty Condition", "Trash", "Trash on the street"),
    ("DSNY", "Illegal Dumping", "Removal Request", "Illegal dumping pickup"),
    ("DSNY", "Derelict Vehicles", "Derelict Vehicles", "Derelict vehicle"),
    ("DSNY", "Missed Collection", "Trash", "Missed trash collection"),
    ("DSNY", "Graffiti", "Graffiti", "Graffiti"),
    ("DSNY", "Dead Animal", "Cat", "Dead cat pickup"),
    ("DEP", "Water System", "Leak (Use Comments) (WA2)", "Water leak in the street"),
    ("DEP", "Water System", "Dirty Water (WE)", "Dirty tap water"),
    ("DEP", "Sewer", "Catch Basin Clogged/Flooding (Use Comments) (SC)", "Clogged storm drain"),
    ("DEP", "Noise", "Noise: Construction Before/After Hours (NM1)", "After-hours construction noise"),
    ("DOHMH", "Rodent", "Rat Sighting", "Rat sighting"),
    ("DPR", "Damaged Tree", "Branch or Limb Has Fallen Down", "Fallen tree limb"),
    ("DPR", "Overgrown Tree/Branches", "Hitting Building", "Branches hitting a building"),
    ("DPR", "Dead/Dying Tree", "Planted More Than 2 Years Ago", "Dead or dying tree"),
    ("DPR", "Root/Sewer/Sidewalk Condition", "Trees and Sidewalks Program", "Sidewalk broken by a tree"),
]

# Extra indicators used only in the "big needs" cards
BIG_IDS = ["3183","15624","15208","10367","15002","5049","15876","4401","4400","1830","13853","11060","15508","15852","15853","13625","13626","13696","15825","11283","10776","10656","10782","12325"]
