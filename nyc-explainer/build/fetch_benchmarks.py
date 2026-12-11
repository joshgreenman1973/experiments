#!/usr/bin/env python3
"""Build data/benchmarks.json: New York City against the 10 largest U.S. cities.

Every value is downloaded from a primary source and computed here, so anyone can
rerun it. Downloads are cached in build/cache/bench/ (delete a file to refetch).

Sources
  Census Bureau Vintage 2025 city population estimates (SUB-EST2025)
  Census 2020 Gazetteer, places (land area)
  American Community Survey 2024 1-year, via api.census.gov (needs a key)
  BLS Local Area Unemployment Statistics, city series, via the BLS public API
  Census Building Permits Survey, 2025 annual place files
  FTA National Transit Database, Complete Monthly Ridership, via data.transportation.gov
  Major Cities Chiefs Association, Violent Crime Survey, year-end 2025 (PDF)

Census API key: read from the CENSUS_API_KEY environment variable or the macOS
keychain item CENSUS_API_KEY. It is never written to disk or printed.

Usage: python3 build/fetch_benchmarks.py
Standard library plus PyMuPDF (fitz).
"""
import csv
import io
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "build", "cache", "bench")
OUT = os.path.join(ROOT, "data", "benchmarks.json")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
os.makedirs(CACHE, exist_ok=True)

# ---------------------------------------------------------------- download helpers


def fetch(url, name, data=None, headers=None):
    """Download url (GET, or POST if data) to build/cache/bench/name and return bytes."""
    path = os.path.join(CACHE, name)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, "rb").read()
    h = {"User-Agent": UA}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
    if not body:
        raise SystemExit(f"FAIL: empty download for {name}")
    open(path, "wb").write(body)
    return body


def census_key():
    k = os.environ.get("CENSUS_API_KEY", "").strip()
    if k:
        return k
    try:
        r = subprocess.run(["security", "find-generic-password", "-s", "CENSUS_API_KEY", "-w"],
                           capture_output=True, text=True, timeout=20)
        k = r.stdout.strip()
    except Exception:
        k = ""
    if not k:
        raise SystemExit("FAIL: no Census API key (set CENSUS_API_KEY or add it to the keychain)")
    return k


# ---------------------------------------------------------------- the ten cities

POP_URL = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/cities/totals/sub-est2025.csv"


def short_name(name):
    return re.sub(r" (city|town|village|municipality|borough|CDP)$", "", name)


def load_population():
    raw = fetch(POP_URL, "sub-est2025.csv").decode("latin-1")
    rows = [r for r in csv.DictReader(io.StringIO(raw)) if r["SUMLEV"] == "162"]  # incorporated places
    rows.sort(key=lambda r: -int(r["POPESTIMATE2025"]))
    top = rows[:10]
    cities, geo, pop = [], {}, {}
    for r in top:
        c = short_name(r["NAME"])
        cities.append(c)
        geo[c] = (r["STATE"], r["PLACE"])
        pop[c] = int(r["POPESTIMATE2025"])
    return cities, geo, pop, rows[10]


# ---------------------------------------------------------------- land area

GAZ_URL = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_Gaz_place_national.zip"


def load_land(geo):
    z = zipfile.ZipFile(io.BytesIO(fetch(GAZ_URL, "2020_Gaz_place_national.zip")))
    txt = z.read(z.namelist()[0]).decode("latin-1")
    rdr = csv.reader(io.StringIO(txt), delimiter="\t")
    head = [h.strip() for h in next(rdr)]
    gi, ai = head.index("GEOID"), head.index("ALAND_SQMI")
    by = {row[gi].strip(): float(row[ai]) for row in rdr if row}
    return {c: by[s + p] for c, (s, p) in geo.items()}


# ---------------------------------------------------------------- ACS 2024 1-year

ACS_BASE = "https://api.census.gov/data/2024/acs/acs1"
ACS_VARS = [
    "B05002_001E", "B05002_013E",                       # total, foreign born
    "B19013_001E",                                      # median household income
    "B15003_001E", "B15003_022E", "B15003_023E", "B15003_024E", "B15003_025E",  # 25+, BA, MA, prof, PhD
    "B17001_001E", "B17001_002E",                       # poverty universe, below poverty
    "B25064_001E",                                      # median gross rent
    "B25070_001E", "B25070_007E", "B25070_008E", "B25070_009E", "B25070_010E", "B25070_011E",
    "B25003_001E", "B25003_002E",                       # occupied units, owner occupied
    "B08301_001E", "B08301_010E", "B08301_021E",        # workers, public transit, worked from home
]


def acs_public_url(geo):
    """The API call, without the key, for source_url."""
    states = sorted({s for s, _ in geo.values()})
    return (f"{ACS_BASE}?get=NAME,{','.join(ACS_VARS)}&for=place:*&in=state:{','.join(states)}")


def load_acs(geo):
    name = "acs2024_1yr_places.json"
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        key = census_key()
        out = {}
        for st in sorted({s for s, _ in geo.values()}):
            places = ",".join(p for s, p in geo.values() if s == st)
            q = urllib.parse.urlencode({"get": "NAME," + ",".join(ACS_VARS), "for": "place:" + places,
                                        "in": "state:" + st, "key": key})
            req = urllib.request.Request(ACS_BASE + "?" + q, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                rows = json.load(r)
            hdr = rows[0]
            for row in rows[1:]:
                d = dict(zip(hdr, row))
                out[d["state"] + d["place"]] = d
        json.dump(out, open(path, "w"), indent=1)  # data only; the key is not stored
    data = json.load(open(path))
    res = {}
    for c, (s, p) in geo.items():
        d = data[s + p]
        res[c] = {k: (float(v) if k in ACS_VARS else v) for k, v in d.items()}
    return res


# ---------------------------------------------------------------- BLS LAUS

BLS_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"


def laus_series(state, place):
    return f"LAUCT{state}{place}00000003"  # area CT+state+place+000000, measure 03 = unemployment rate


def load_unemployment(geo):
    ids = {c: laus_series(s, p) for c, (s, p) in geo.items()}
    body = json.dumps({"seriesid": list(ids.values()), "startyear": "2025", "endyear": "2025",
                       "annualaverage": True}).encode()
    raw = fetch(BLS_URL, "bls_laus_2025.json", data=body, headers={"Content-Type": "application/json"})
    d = json.loads(raw)
    if d.get("status") != "REQUEST_SUCCEEDED":
        os.remove(os.path.join(CACHE, "bls_laus_2025.json"))
        raise SystemExit(f"FAIL: BLS API: {d.get('message')}")
    by = {}
    foot = set()
    for s in d["Results"]["series"]:
        for o in s["data"]:
            if o["year"] == "2025" and o["period"] == "M13":
                by[s["seriesID"]] = float(o["value"])
                for f in o.get("footnotes", []):
                    if f.get("text"):
                        foot.add(f["text"])
    return {c: by.get(i) for c, i in ids.items()}, ids, sorted(foot)


# ---------------------------------------------------------------- Building Permits Survey

BPS_FILES = {
    "Northeast": "https://www2.census.gov/econ/bps/Place/Northeast%20Region/ne2025a.txt",
    "Midwest": "https://www2.census.gov/econ/bps/Place/Midwest%20Region/mw2025a.txt",
    "South": "https://www2.census.gov/econ/bps/Place/South%20Region/so2025a.txt",
    "West": "https://www2.census.gov/econ/bps/Place/West%20Region/we2025a.txt",
}


def load_permits(geo):
    """Total units (1-unit + 2-unit + 3-4 unit + 5+ unit, estimates with imputation), 2025.

    Matches on state + FIPS place code. New York City is reported by borough;
    the five borough rows share FIPS place 51000 and are summed.
    """
    want = {(s, p): c for c, (s, p) in geo.items()}
    units = {c: 0 for c in geo}
    rows_used = {c: [] for c in geo}
    months = {c: set() for c in geo}
    for reg, url in BPS_FILES.items():
        txt = fetch(url, url.rsplit("/", 1)[1]).decode("latin-1")
        for row in csv.reader(io.StringIO(txt)):
            if len(row) < 29 or not row[0].strip().isdigit():
                continue
            k = (row[1].strip(), row[5].strip())
            if k not in want:
                continue
            c = want[k]
            u = sum(int(row[i]) for i in (18, 21, 24, 27))
            units[c] += u
            rows_used[c].append(row[16].strip())
            months[c].add(row[15].strip())
    for c in geo:
        if not rows_used[c]:
            raise SystemExit(f"FAIL: no permit rows for {c}")
        if months[c] != {"12"}:
            raise SystemExit(f"FAIL: {c} permit rows do not cover 12 months: {months[c]}")
    return units, rows_used


# ---------------------------------------------------------------- NTD ridership

NTD_DATASET = "https://data.transportation.gov/resource/8bui-9xvu.json"
NTD_PAGE = "https://data.transportation.gov/Public-Transit/Complete-Monthly-Ridership-with-Adjustments-and-E/8bui-9xvu"
AGENCIES = {  # main transit operator serving each city, by NTD ID
    "New York": "20008",       # MTA New York City Transit
    "Los Angeles": "90154",    # Los Angeles County Metropolitan Transportation Authority
    "Chicago": "50066",        # Chicago Transit Authority
    "Houston": "60008",        # Metropolitan Transit Authority of Harris County
    "Phoenix": "90032",        # City of Phoenix (Public Transit Department)
    "Philadelphia": "30019",   # SEPTA
    "San Antonio": "60011",    # VIA Metropolitan Transit
    "San Diego": "90026",      # San Diego Metropolitan Transit System
    "Dallas": "60056",         # Dallas Area Rapid Transit
    "Fort Worth": "60007",     # Fort Worth Transportation Authority (Trinity Metro)
}


def ntd_query(where):
    return {"$select": "ntd_id,agency,sum(upt) as upt,count(date) as n,min(date) as first,max(date) as last",
            "$where": where, "$group": "ntd_id,agency", "$limit": "1000"}


def load_transit():
    ids = list(AGENCIES.values()) + ["20188", "90209"]  # plus MTA Bus and Valley Metro Rail, for notes
    where = ("date between '2025-01-01T00:00:00' and '2025-12-31T23:59:59' and ntd_id in ("
             + ",".join(f"'{i}'" for i in ids) + ")")
    url = NTD_DATASET + "?" + urllib.parse.urlencode(ntd_query(where))
    rows = json.loads(fetch(url, "ntd_upt_2025.json"))
    by = {r["ntd_id"]: r for r in rows}
    for c, i in AGENCIES.items():
        r = by.get(i)
        if not r:
            raise SystemExit(f"FAIL: no NTD rows for {c} ({i})")
        if not (r["first"].startswith("2025-01") and r["last"].startswith("2025-12")):
            raise SystemExit(f"FAIL: NTD rows for {c} do not span 2025: {r['first']} to {r['last']}")
    return by


# ---------------------------------------------------------------- MCCA homicides

MCCA_URL = "https://majorcitieschiefs.com/wp-content/uploads/2026/02/MCCA-Violent-Crime-Report-2025-and-2024-Year-End.pdf"
MCCA_AGENCY = {
    "New York": "New York City NY Police", "Los Angeles": "Los Angeles CA Police",
    "Chicago": "Chicago IL Police", "Houston": "Houston TX Police", "Phoenix": "Phoenix AZ Police",
    "Philadelphia": "Philadelphia PA Police", "San Antonio": "San Antonio TX Police",
    "San Diego": "San Diego CA Police", "Dallas": "Dallas TX Police", "Fort Worth": "Fort Worth TX Police",
}


def load_homicides():
    import fitz
    doc = fitz.open(stream=fetch(MCCA_URL, "mcca_2025_year_end.pdf"), filetype="pdf")
    text = "\n".join(p.get_text() for p in doc)
    flat = re.sub(r"\s+", " ", text)
    out, rows = {}, {}
    for c, a in MCCA_AGENCY.items():
        # agency name, then eight numbers: homicide 2025, 2024, rape 25, 24, robbery 25, 24, agg assault 25, 24
        m = re.search(re.escape(a) + r" ((?:[\d,]+ ){7}[\d,]+)", flat)
        if not m:
            raise SystemExit(f"FAIL: {a} not found in MCCA report")
        nums = [int(x.replace(",", "")) for x in m.group(1).split()]
        out[c] = nums[0]
        rows[c] = (a, nums)
    return out, rows


# ---------------------------------------------------------------- build


def r1(x):
    return None if x is None else round(x, 1)


SPELL = [("ACS", "American Community Survey"), ("BLS", "Bureau of Labor Statistics"), ("NTD", "National Transit Database"),
         ("SEPTA", "the Southeastern Pennsylvania Transportation Authority"), ("DART", "Dallas Area Rapid Transit")]


def spell_out(text):
    """Reader-facing notes spell out acronyms."""
    import re as _re
    for short, long in SPELL:
        text = _re.sub(r"\b" + short + r"\b", long, text)
    return text.replace("the the ", "the ")


def main():
    cities, geo, pop, eleventh = load_population()
    land = load_land(geo)
    acs = load_acs(geo)
    unemp, laus_ids, laus_notes = load_unemployment(geo)
    units, bps_rows = load_permits(geo)
    ntd = load_transit()
    hom, mcca_rows = load_homicides()

    def acs_val(fn):
        return {c: fn(acs[c]) for c in cities}

    def pct(n, d):
        return round(100 * n / d, 1)

    acs_src = "U.S. Census Bureau, American Community Survey 2024 1-year estimates"
    acs_url = acs_public_url(geo)
    acs_moe = ("ACS figures are survey estimates with margins of error; differences of a point or two "
               "between cities may not be meaningful.")
    pop_src = "U.S. Census Bureau, Vintage 2025 city and town population estimates (SUB-EST2025)"

    ny_bps = ", ".join(bps_rows["New York"])
    nyct = ntd[AGENCIES["New York"]]
    mta_bus = ntd.get("20188")
    vmr = ntd.get("90209")

    measures = [
        {
            "id": "population", "label": "Population", "unit": "residents", "year": "July 1, 2025",
            "better": None, "per_resident": False, "format": "int",
            "values": {c: pop[c] for c in cities},
            "source_name": pop_src, "source_url": POP_URL,
            "method": ("Column POPESTIMATE2025 for summary level 162 (incorporated places) in sub-est2025.csv. "
                       "The ten largest places by that column, in order, are the ten cities used throughout. "
                       f"The 11th, {short_name(eleventh['NAME'])}, had {int(eleventh['POPESTIMATE2025']):,}."),
            "note": "City limits. Estimates, not a count; the Census Bureau revises them each year.",
        },
        {
            "id": "land_area", "label": "Land area", "unit": "square miles", "year": "2020",
            "better": None, "per_resident": False, "format": "dec1",
            "values": {c: r1(land[c]) for c in cities},
            "source_name": "U.S. Census Bureau, 2020 Census Gazetteer files, places", "source_url": GAZ_URL,
            "method": "Column ALAND_SQMI (land area, square miles) for each city's GEOID (state + place FIPS) in 2020_Gaz_place_national.txt.",
            "note": ("Land only; water is excluded, which matters for New York City, much of whose area is harbor and rivers. "
                     "Boundaries as of 2020; some Sun Belt cities have annexed land since."),
        },
        {
            "id": "density", "label": "Residents per square mile", "unit": "residents per square mile of land",
            "year": "2025 population, 2020 land area", "better": None, "per_resident": False, "format": "int",
            "values": {c: round(pop[c] / land[c]) for c in cities},
            "source_name": pop_src + "; 2020 Census Gazetteer", "source_url": POP_URL,
            "method": "POPESTIMATE2025 from SUB-EST2025 divided by ALAND_SQMI from the 2020 Gazetteer place file.",
            "note": "A citywide average. Parks, airports, industrial land and, in Sun Belt cities, large undeveloped tracts all pull it down.",
        },
        {
            "id": "foreign_born", "label": "Residents born abroad", "unit": "share of residents", "year": "2024",
            "better": None, "per_resident": False, "format": "pct1",
            "values": acs_val(lambda d: pct(d["B05002_013E"], d["B05002_001E"])),
            "source_name": acs_src + ", table B05002", "source_url": acs_url,
            "method": "B05002_013E (foreign born) divided by B05002_001E (total population), times 100.",
            "note": "Foreign born includes naturalized citizens and noncitizens of any legal status. " + acs_moe,
        },
        {
            "id": "median_income", "label": "Median household income", "unit": "dollars", "year": "2024",
            "better": "high", "per_resident": False, "format": "usd",
            "values": acs_val(lambda d: int(d["B19013_001E"])),
            "source_name": acs_src + ", table B19013", "source_url": acs_url,
            "method": "B19013_001E, median household income in the past 12 months, in 2024 inflation-adjusted dollars.",
            "note": "Not adjusted for differences in living costs, which are much higher in New York City, Los Angeles and San Diego than in the Texas cities. " + acs_moe,
        },
        {
            "id": "bachelors", "label": "Adults with a bachelor's degree or more", "unit": "share of residents 25 and older",
            "year": "2024", "better": "high", "per_resident": False, "format": "pct1",
            "values": acs_val(lambda d: pct(d["B15003_022E"] + d["B15003_023E"] + d["B15003_024E"] + d["B15003_025E"],
                                            d["B15003_001E"])),
            "source_name": acs_src + ", table B15003", "source_url": acs_url,
            "method": "Sum of B15003_022E to B15003_025E (bachelor's, master's, professional and doctorate degrees) divided by B15003_001E (population 25 and older), times 100.",
            "note": acs_moe,
        },
        {
            "id": "poverty", "label": "Poverty rate", "unit": "share of residents below the federal poverty line",
            "year": "2024", "better": "low", "per_resident": False, "format": "pct1",
            "values": acs_val(lambda d: pct(d["B17001_002E"], d["B17001_001E"])),
            "source_name": acs_src + ", table B17001", "source_url": acs_url,
            "method": "B17001_002E (income below poverty level) divided by B17001_001E (population for whom poverty status is determined), times 100.",
            "note": ("Uses the official federal poverty thresholds, which are the same everywhere in the country and ignore local housing costs. "
                     "New York City's own poverty measure adjusts for them. " + acs_moe),
        },
        {
            "id": "unemployment", "label": "Unemployment rate", "unit": "share of the labor force", "year": "2025 annual average",
            "better": "low", "per_resident": False, "format": "pct1",
            "values": {c: unemp[c] for c in cities},
            "source_name": "U.S. Bureau of Labor Statistics, Local Area Unemployment Statistics (city series)",
            "source_url": "https://www.bls.gov/lau/",
            "method": ("Annual average (period M13) for 2025 from the BLS public API, not seasonally adjusted, series "
                       + "; ".join(f"{c} {laus_ids[c]}" for c in cities) + "."),
            "note": ("City limits. BLS city figures are modeled from state and county data and are less precise than state rates. "
                     + " ".join(laus_notes)).strip(),
        },
        {
            "id": "median_rent", "label": "Median gross rent", "unit": "dollars a month", "year": "2024",
            "better": None, "per_resident": False, "format": "usd",
            "values": acs_val(lambda d: int(d["B25064_001E"])),
            "source_name": acs_src + ", table B25064", "source_url": acs_url,
            "method": "B25064_001E, median gross rent (contract rent plus utilities and fuels) for renter-occupied units paying cash rent.",
            "note": ("Covers all renters, including tenants in rent-stabilized apartments and public housing whose rents are "
                     "below market, so it runs well below asking rents for vacant apartments. " + acs_moe),
        },
        {
            "id": "rent_burden", "label": "Renters paying 30% or more of income on rent", "unit": "share of renter households",
            "year": "2024", "better": "low", "per_resident": False, "format": "pct1",
            "values": acs_val(lambda d: pct(d["B25070_007E"] + d["B25070_008E"] + d["B25070_009E"] + d["B25070_010E"],
                                            d["B25070_001E"] - d["B25070_011E"])),
            "source_name": acs_src + ", table B25070", "source_url": acs_url,
            "method": "Sum of B25070_007E to B25070_010E (gross rent 30% or more of household income) divided by B25070_001E minus B25070_011E (renter households, excluding those for which the share is not computed), times 100.",
            "note": acs_moe,
        },
        {
            "id": "homeownership", "label": "Homeownership rate", "unit": "share of occupied homes", "year": "2024",
            "better": None, "per_resident": False, "format": "pct1",
            "values": acs_val(lambda d: pct(d["B25003_002E"], d["B25003_001E"])),
            "source_name": acs_src + ", table B25003", "source_url": acs_url,
            "method": "B25003_002E (owner-occupied housing units) divided by B25003_001E (occupied housing units), times 100.",
            "note": "Co-op and condo owners count as owners. " + acs_moe,
        },
        {
            "id": "permits_per_1000", "label": "New homes authorized", "unit": "housing units authorized per 1,000 residents",
            "year": "2025", "better": None, "per_resident": True, "format": "dec1",
            "values": {c: round(1000 * units[c] / pop[c], 1) for c in cities},
            "source_name": "U.S. Census Bureau, Building Permits Survey, 2025 annual place files",
            "source_url": "https://www2.census.gov/econ/bps/Place/",
            "method": ("Total units in new privately owned residential buildings authorized in 2025 (1-unit, 2-unit, 3-4 unit and 5+ unit columns, "
                       "estimates with imputation) from the four regional annual files (ne2025a.txt, mw2025a.txt, so2025a.txt, we2025a.txt), "
                       "matched on state and FIPS place code, divided by the July 1, 2025 population, times 1,000. "
                       f"New York City is reported by borough ({ny_bps}); the five rows are summed. "
                       "Units authorized: " + "; ".join(f"{c} {units[c]:,}" for c in cities) + "."),
            "note": ("Permits are authorizations, not completions, and one year's count can swing sharply with tax-incentive deadlines "
                     "and large projects. Covers new privately owned residential buildings only, not conversions of existing buildings."),
        },
        {
            "id": "transit_commute", "label": "Workers who commute by public transit", "unit": "share of workers 16 and older",
            "year": "2024", "better": None, "per_resident": False, "format": "pct1",
            "values": acs_val(lambda d: pct(d["B08301_010E"], d["B08301_001E"])),
            "source_name": acs_src + ", table B08301", "source_url": acs_url,
            "method": "B08301_010E (public transportation, excluding taxicab) divided by B08301_001E (all workers 16 and older, including those who work from home), times 100.",
            "note": "Counts where residents work, not where commuters come from. People who work from home stay in the denominator. " + acs_moe,
        },
        {
            "id": "transit_trips", "label": "Transit trips per resident", "unit": "unlinked passenger trips on the main transit agency per city resident",
            "year": "2025", "better": None, "per_resident": True, "format": "int",
            "values": {c: round(int(ntd[i]["upt"]) / pop[c]) for c, i in AGENCIES.items()},
            "source_name": "Federal Transit Administration, National Transit Database, Complete Monthly Ridership (with adjustments and estimates)",
            "source_url": NTD_PAGE,
            "method": ("Sum of unlinked passenger trips (upt) for January to December 2025, all modes, for one agency per city, divided by the city's "
                       "July 1, 2025 population. Agencies (NTD ID, 2025 trips): "
                       + "; ".join(f"{c}: {ntd[i]['agency'].strip()} ({i}, {int(ntd[i]['upt']):,})" for c, i in AGENCIES.items())
                       + ". Queried from data.transportation.gov dataset 8bui-9xvu."),
            "note": ("An unlinked trip counts each boarding, so a transfer counts twice. Riders come from the whole region, and most of these agencies "
                     "serve far more than the city (Los Angeles Metro covers the county; SEPTA five counties; DART 13 cities). Only one agency is "
                     f"counted: New York City’s figure leaves out MTA Bus Company ({int(mta_bus['upt']):,} trips), the Long Island Rail Road and Metro-North; "
                     f"Phoenix's leaves out Valley Metro Rail ({int(vmr['upt']):,} trips). Monthly figures include NTD estimates for agencies that had not finished reporting."
                     if mta_bus and vmr else
                     "An unlinked trip counts each boarding. Riders come from the whole region."),
        },
        {
            "id": "homicide_rate", "label": "Homicides per 100,000 residents", "unit": "homicides per 100,000 residents",
            "year": "2025", "better": "low", "per_resident": True, "format": "dec1",
            "values": {c: round(100000 * (305 if c == "New York" else hom[c]) / pop[c], 1) for c in cities},
            "source_name": "Major Cities Chiefs Association, Violent Crime Survey, year-end 2025 and 2024; New York City from the police department",
            "source_url": MCCA_URL,
            "method": ("Homicide count for January 1 to December 31, 2025, for each city's police department from the Major Cities Chiefs Association agency table, "
                       "except New York City, which uses the 305 murders the New York City Police Department announced for 2025 (the count used across this site). "
                       "Each count is divided by the city's July 1, 2025 population, times 100,000. Counts: "
                       + "; ".join(f"{c} {305 if c == 'New York' else hom[c]}" for c in cities) + "."),
            "note": ("Other cities' figures are preliminary counts each department reports voluntarily to the association; police jurisdictions match city limits. "
                     f"The association's table lists {hom['New York']} homicides for New York City, without explaining the gap from the department's 305; "
                     f"at {hom['New York']}, the rate would be {round(100000 * hom['New York'] / pop['New York'], 1)}."),
        },
    ]

    groups = [
        {"name": "People and place", "measures": ["population", "land_area", "density", "foreign_born"]},
        {"name": "Economy", "measures": ["median_income", "bachelors", "poverty", "unemployment"]},
        {"name": "Housing", "measures": ["median_rent", "rent_burden", "homeownership", "permits_per_1000"]},
        {"name": "Getting around", "measures": ["transit_commute", "transit_trips"]},
        {"name": "Public safety", "measures": ["homicide_rate"]},
    ]

    a, nums = mcca_rows["New York"]
    facts = [
        {
            "id": "b1",
            "claim": f"The NYPD reported {nums[0]} homicides to the Major Cities Chiefs Association for 2025, down from {nums[1]} in 2024.",
            "value": str(nums[0]), "as_of": "2025",
            "publisher": "Major Cities Chiefs Association",
            "title": "Violent Crime Survey: Agency Totals, Year-End Comparison, January 1 to December 31, 2025, and 2024",
            "url": MCCA_URL,
            "quote": f"{a} {' '.join(f'{n:,}' for n in nums)}",
            "notes": "Row from the agency table: homicide, rape, robbery and aggravated assault, 2025 then 2024. Preliminary.",
        },
        {
            "id": "b2",
            "claim": "The NYPD announced 305 murders in 2025, down from 382 in 2024.",
            "value": "305", "as_of": "2025",
            "publisher": "New York City Police Department",
            "title": "NYPD announces safest year ever for gun violence with fewest shooting incidents and shooting victims in recorded history",
            "url": "https://www.nyc.gov/site/nypd/news/PR001/nypd-safest-year-ever-gun-violence-fewest-shooting-incidents-shooting-victims",
            "quote": "Across the city, murder declined by 20.2% (305 vs. 382), with 77 fewer murders compared to 2024.",
            "notes": "Preliminary. Higher than the count the NYPD reported to the Major Cities Chiefs Association (fact b1); the benchmark uses the MCCA figure so all ten cities come from one source.",
        },
    ]

    for m in measures:
        m["note"] = spell_out(m.get("note", ""))
    out = {"as_of": "December 2026", "cities": cities, "groups": groups, "measures": measures, "facts": facts}
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, OUT)

    # ---- printed check table
    w = 13
    print("cities:", ", ".join(cities))
    print(f"{'measure':18}" + "".join(f"{c[:w - 1]:>{w}}" for c in cities))
    for m in measures:
        line = f"{m['id'][:18]:18}"
        for c in cities:
            v = m["values"].get(c)
            line += f"{'n/a' if v is None else (f'{v:,.1f}' if isinstance(v, float) else f'{v:,}'):>{w}}"
        print(line)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(measures)} measures, {len(facts)} facts")


if __name__ == "__main__":
    sys.exit(main())
