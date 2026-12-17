#!/usr/bin/env python3
"""Build data/tracker.json from NYC Open Data. Standard library only.

  python3 build/build.py            fetch fresh data and rebuild
  python3 build/build.py --cached   rebuild from build/raw

Annual value = the June 1 row's acceptedvalueytd (the full fiscal year).
Monthly value = acceptedvalue. This year so far = latest row's acceptedvalueytd.
"""
import csv, json, math, os, re, statistics, subprocess, sys, datetime as dt, urllib.parse, urllib.request
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import selection as S, needs as N, spread as P, compare as X, labels as L, who as H
RAW = os.path.join(HERE, "raw"); OUT = os.path.join(HERE, "..", "data")
BASE = "https://data.cityofnewyork.us/resource/"
CACHED = "--cached" in sys.argv

def get(name, ds, **q):
    p = os.path.join(RAW, name + ".json")
    if CACHED and os.path.exists(p): return json.load(open(p))
    url = f"{BASE}{ds}.json?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()})
    with urllib.request.urlopen(url, timeout=170) as r: d = json.load(r)
    if len(d) >= int(q.get("limit", 1e9)): sys.exit(f"FAIL {name}: hit the row limit")
    os.makedirs(RAW, exist_ok=True); json.dump(d, open(p, "w")); return d

def num(s):
    s = str(s if s is not None else "").replace(",", "").replace("%", "").strip()
    try: v = float(s)
    except ValueError: return None
    return v if math.isfinite(v) else None

COLON = re.compile(r"\((hours?\s*:\s*minutes?|minutes?\s*:\s*seconds?)\)", re.I)
def decode(raw, title, agency):
    """Titles with a colon pair store 6:41 as 6.41. FDNY response times omit the unit."""
    v = num(raw)
    if v is None: return None
    if COLON.search(title) or (agency == "FDNY" and "response time" in title.lower()):
        w = math.floor(v); f = round((v - w) * 100)
        if f > 59:  # not a clock reading; unusable, so dropped and logged
            BADCLOCK.add((agency, title, str(raw))); return None
        return w + f / 60
    return v

BADCLOCK = set()
MULT = {"min": 1, "hr": 60, "day": 1440, "bday": 1440 * 7 / 5}

carried = {c["id"]: c for c in json.load(open(os.path.join(HERE, "carried.json")))}
rows = []
CATMAP = {"hold": "line"}
for i, c in carried.items():
    o = S.OVERRIDE.get(i, {})
    rows.append(dict(id=i, sec=o.get("sec") or CATMAP.get(c["cat"], c["cat"]), label=o.get("label", c["label"]), who=o.get("who", c["who"]),
        unit=o.get("unit", c["unit"]), note=o.get("note", c["note"]), page=c["page"], pdf2026=c["pdf2026"], drop=o.get("drop_years", []), pending=o.get("pending", False)))
rows = [r for r in rows if r["id"] != "5795"]  # same walk-in wait as 3451, reported twice
ids_named = {}
for k, (ag, title) in S.NAMED.items():
    hit = get("id_" + k, "rbed-zzin", select="id,indicator,max(valuedate) as m", where=f"agency='{ag}' and indicator='{title}'", group="id,indicator", order="m desc", limit=20)
    if not hit: sys.exit("FAIL no id for " + title)
    ids_named[k] = [h["id"] for h in hit if h["m"] == hit[0]["m"]][0]
for (i, sec, label, who, unit, note) in S.ADDED:
    rows.append(dict(id=ids_named.get(i, i), sec=sec, label=label, who=who, unit=unit, note=note, page=None, pdf2026=None, drop=[], pending=False))

allids = [r["id"] for r in rows] + [o[0] for o in S.ONTIME] + S.BIG_IDS
assert len({r["id"] for r in rows}) == len(rows), "duplicate ids"
data = defaultdict(list)
for n in range(0, len(allids), 20):
    chunk = ",".join(f"'{i}'" for i in allids[n:n + 20])
    for r in get(f"mmr_{n}", "rbed-zzin", select="id,agency,agency_name,indicator,description,fiscalyear,valuedate,acceptedvalue,acceptedvalueytd,targetmmr,geo,geovalue,frequency,reporting_period",
                 where=f"id in({chunk}) and valuedate>='2015-07-01'", limit=49000, order="id,valuedate"):
        data[r["id"]].append(r)

YEARS = list(range(2016, 2027))
def daytype(title, defn):
    t = f"{title} {defn or ''}".lower()
    if re.search(r"business day|work day", t): return "work"
    return "calendar" if "calendar day" in t else "unstated"
def trend(v, unit, base=2019):
    """Latest full year against 2019, or the first year since. Under 5% (2 points for shares) counts as the same."""
    pts = [(y, x) for y, x in zip(YEARS, v) if x is not None and y >= base]
    if len(pts) < 2 or pts[-1][0] != YEARS[-1]: return dict(d="none")
    def cmp_(a, b):
        ch = b - a if unit == "pct" else 100 * (b / a - 1)
        big = abs(ch) >= (2 if unit == "pct" else 5)
        return dict(ch=round(ch, 1), d="same" if not big else "longer" if (ch < 0) == (unit == "pct") else "shorter")
    out = cmp_(pts[0][1], pts[-1][1]); out["y"] = pts[0][0]
    if pts[-2][0] == YEARS[-1] - 1 and pts[0][0] != pts[-2][0]: out["last"] = cmp_(pts[-2][1], pts[-1][1])
    return out
def oldgoals(rs, ag, unit=None):
    """Targets the city has since changed: [[target, first June, last June], ...], newest last, from fiscal 2019."""
    runs = []
    for r in rs:
        if r["valuedate"][5:7] == "06" and r["valuedate"] >= "2019":
            y, g = int(r["valuedate"][:4]), decode(r.get("targetmmr"), r["indicator"], ag) or None
            if runs and runs[-1][0] == g: runs[-1][2] = y
            else: runs.append([g, y, y])
    while runs and runs[0][0] is None: runs.pop(0)  # no target yet
    return runs if len(runs) > 1 else None
def compare(i):
    c = X.COMPARE.get(i)
    return dict(level=c["level"], base=c.get("base"), note=c["note"], src=c["src"]) if c else None
def care(c, keys, v, unit, tr):
    """Add fine print for comparisons that are tricky though the count didn't change. Returns the note to show, or None."""
    more = [X.CARE[k] for k in keys if k in X.CARE]; y = tr.get("y")
    if v and y in YEARS and tr["d"] != "none":
        b = YEARS.index(y); pct = unit == "pct"; U = {"day": "days", "bday": "work days", "hr": "hours", "min": "minutes", "month": "months", "pct": "%"}.get(unit, "")
        say = lambda x: f"{x:.0f}%" if pct else f"{fmt(round(x, 1))} {U}"
        if y in (2020, 2021):
            more.append(f"The trend starts in fiscal {y}, during the pandemic. Closings and unusual demand may have skewed that starting figure, and the trend can't show what changed before it.")
        if y == 2019 and v[b - 1] is not None and unit != "count":
            t = trend([v[b - 1] if i == b else x for i, x in enumerate(v)], unit)
            if t["d"] != tr["d"]:
                w = {"same": "about the same", "longer": "worse" if pct else "longer", "shorter": "better" if pct else "shorter"}
                more.append(f"The result depends on the starting year. Fiscal 2019 was {say(v[b])} and fiscal 2018 was {say(v[b - 1])}. Measured from fiscal 2018, the answer would be \u201c{w[t['d']]}.\u201d".replace("\u201c", '"').replace("\u201d", '"'))
        z = [x for x in v if x is not None]
        if not pct and unit != "count" and all(x == int(x) for x in z) and tr["d"] != "same" and v[b] < 20 and abs(v[b] - z[-1]) <= 1:
            more.append("The city reports this in whole units, so a change of one could be mostly rounding.")
    if not more: return c
    return dict(c, more=more) if c else dict(level="care", base=None, note=" ".join(more), src=None)
def base(i): return X.COMPARE.get(i, {}).get("base") or 2019
def series(i, drop=()):
    rs = sorted(data[i], key=lambda r: r["valuedate"])
    if not rs: sys.exit("FAIL no rows for " + i)
    seen = {}
    for r in rs:
        o = seen.get(r["valuedate"])
        if o and any(o.get(k) != r.get(k) for k in ("acceptedvalue", "acceptedvalueytd")): sys.exit(f"FAIL duplicate month {i} {r['valuedate']}")
        seen[r["valuedate"]] = r
    rs = [seen[k] for k in sorted(seen)]  # exact repeats collapse
    last = rs[-1]; title = last["indicator"]; ag = last["agency"]
    ann = {}
    for r in rs:
        if r["valuedate"][5:7] == "06":
            y = int(r["valuedate"][:4]); v = decode(r.get("acceptedvalueytd"), r["indicator"], ag)
            if v is not None and v > 0 and y not in drop: ann[y] = v
    cur = [(r["valuedate"][:7], decode(r.get("acceptedvalueytd"), r["indicator"], ag)) for r in rs if r["valuedate"] >= "2026-07-01"]
    cur = [c for c in cur if c[1]]
    mon = [[r["valuedate"][:7], decode(r.get("acceptedvalue"), r["indicator"], ag)] for r in rs if r["valuedate"] >= "2018-07-01"]
    freq = (last.get("frequency") or "")
    goal = next((decode(r.get("targetmmr"), r["indicator"], ag) for r in rs if r["valuedate"][:7] == "2026-06"), None)
    return dict(title=title, agency=ag, agencyName=last["agency_name"], def_=last.get("description"), ann=ann, ytd=cur[-1] if cur else None, goal=goal, og=None if i == "10720" else oldgoals(rs, ag), days=daytype(title, last.get("description")),
                mon=[m for m in mon if m[1]] if freq.lower().startswith("month") else [], freq=freq, rp=last.get("reporting_period"))

out, problems = [], []
for r in rows:
    s = series(r["id"], r["drop"])
    if 2026 not in s["ann"]:
        problems.append(f"{r['id']} {r['label']}: no fiscal 2026 value"); continue
    if r["pdf2026"] is not None and abs(s["ann"][2026] - r["pdf2026"]) > 0.02 + 0.005 * r["pdf2026"]:
        problems.append(f"{r['id']} {r['label']}: Open Data {s['ann'][2026]} vs printed report {r['pdf2026']}")
    out.append(dict(id=r["id"], sec=r["sec"], label=r["label"], who=r["who"], unit=r["unit"], note=r["note"], page=r["page"], pending=r["pending"],
        title=s["title"], agency=s["agencyName"], ab="311" if s["agency"] == "3-1-1" else s["agency"], defn=s["def_"], v=[s["ann"].get(y) for y in YEARS],
        ytd=s["ytd"], mon=[[m, round(v, 3)] for m, v in s["mon"]], freq=s["freq"], rp=s["rp"], mult=MULT[r["unit"]], goal=s["goal"], og=s["og"], cmp=compare(r["id"]), days=s["days"] if r["unit"] in ("day", "bday") else None))
    if (r["unit"] == "bday") != (s["days"] == "work") and r["unit"] in ("day", "bday"): sys.exit(f"FAIL {r['id']}: unit says {r['unit']}, definition says {s['days']} days")

ontime = []
for (i, label, ag, std) in S.ONTIME:
    s = series(i)
    if 2026 not in s["ann"]: problems.append(f"{i} {label}: no fiscal 2026"); continue
    ontime.append(dict(id=i, label=label, agency=ag, std=std, v=[s["ann"].get(y) for y in YEARS], ytd=s["ytd"], title=s["title"], defn=s["def_"], goal=s["goal"], og=s["og"], cmp=compare(i)))
big = {i: (lambda s: dict(title=s["title"], v=[s["ann"].get(y) for y in YEARS], ytd=s["ytd"], mon=s["mon"], defn=s["def_"], goal=s["goal"], og=s["og"]))(series(i)) for i in S.BIG_IDS}

# --- 311: requests made in fiscal 2026, followed to now
sr = []
last311 = get("sr_max", "erm2-nwe9", select="max(created_date) as m")[0]["m"][:10]
for n, (ag, ct, de, label) in enumerate(S.SR):
  for yr in (2022, 2026):
    q = f"agency='{ag}' and complaint_type='{ct}' and descriptor='{de}' and created_date between '{yr-1}-07-01' and '{yr}-06-30T23:59:59'"
    h = get(f"sr_{n}" + ("" if yr == 2026 else "_22"), "erm2-nwe9", select="date_diff_d(closed_date,created_date) as d,count(*) as n", where=q, group="d", limit=5000)
    closed = sorted((float(x["d"]), int(x["n"])) for x in h if x.get("d") is not None)
    neg = sum(c for d, c in closed if d < 0); closed = [(d, c) for d, c in closed if d >= 0]
    opened = sum(int(x["n"]) for x in h if x.get("d") is None)
    tot = sum(c for _, c in closed) + opened
    def pct(p):
        k = 0
        for d, c in closed:
            k += c
            if k >= p * tot: return int(d) + 1  # whole days elapsed, so "within" is one more
        return None  # still open
    if not tot: sys.exit(f"FAIL 311 {label} {yr}: no complaints")
    if yr == 2022: old = dict(n=tot, p50=pct(.5), p90=pct(.9), over30=1 - sum(c for d, c in closed if d < 30) / tot); continue
    sr.append(dict(old=old, label=label, agency=ag, n=tot, p50=pct(.5), p90=pct(.9), open=opened / tot, bad=neg, over30=1 - sum(c for d, c in closed if d < 30) / tot))

# --- unemployment insurance: first payments within 21 days, New York State, years ending June
def ui():
    p = os.path.join(RAW, "ui_ny.csv")
    if not CACHED:
        c = subprocess.run(["curl", "-sfL", "--max-time", "170", "https://oui.doleta.gov/unemploy/csv/ar9050.csv"], capture_output=True, text=True)
        t = c.stdout.splitlines()
        if c.returncode or len(t) < 1000:
            if not os.path.exists(p): sys.exit("FAIL unemployment: couldn't download the file and no saved copy")
            print("CHECK unemployment: download failed, using the saved copy"); t = None
        if t: open(p, "w").write("\n".join([t[0]] + [l for l in t if l.startswith('"NY"')]))
    rs = list(csv.DictReader(open(p))); ann = {}; late = {}
    buckets = ["c%d" % k for k in range(9, 90, 8)]  # 0-7 days, 8-14, 15-21 ... over 70
    if any(sum(int(r[c]) for c in buckets) != int(r["c1"]) for r in rs): sys.exit("FAIL unemployment: time buckets don't sum to the total")
    for y in YEARS:
        m = [r for r in rs if f"{y-1}-07" <= r["rptdate"][:7] <= f"{y}-06"]
        if len(m) != 12: sys.exit(f"FAIL unemployment {y}: {len(m)} months")
        ann[y] = 100 * sum(int(r[c]) for r in m for c in ("c9", "c17", "c25")) / sum(int(r["c1"]) for r in m)
        late[y] = 100 * sum(int(r["c89"]) for r in m) / sum(int(r["c1"]) for r in m)
    m = [r for r in rs if r["rptdate"] >= "2026-07"]
    now = [max(r["rptdate"] for r in m)[:7], 100 * sum(int(r[c]) for r in m for c in ("c9", "c17", "c25")) / sum(int(r["c1"]) for r in m)]
    return (ann, now), (late, None)

# --- the big needs: fill figures from the data so text and numbers can't part ways
lookup = {}
for x in out + ontime: lookup[x["id"]] = ({y: v for y, v in zip(YEARS, x["v"]) if v is not None}, x["ytd"])
for i, x in big.items(): lookup[i] = ({y: v for y, v in zip(YEARS, x["v"]) if v is not None}, x["ytd"])
lookup["UI"], lookup["UI70"] = ui()
# --- public records requests: each year's requests followed to now, open ones counted as longer
def foil():
    by, med, WIN = {}, {}, 150
    last = get("foil_last", "kegn-anvq", select="max(request_created_date) as m")[0]["m"][:10]
    if (dt.date.fromisoformat(last) - dt.date(YEARS[-1], 6, 30)).days < WIN: sys.exit("FAIL records requests: follow-up shorter than the window")
    for y in range(2019, YEARS[-1] + 1):
        a = defaultdict(list)
        for r in get(f"foil_{y}", "kegn-anvq", select="agency_name as a,request_status as s,date_diff_d(request_close_date,request_created_date) as d,count(*) as n",
                     where=f"request_created_date between '{y-1}-07-01' and '{y}-06-30T23:59:59'", group="a,s,d", limit=50000):
            d = float(r["d"]) if r.get("d") is not None and r["s"] == "Closed" else math.inf
            if d < 0: sys.exit("FAIL records requests: closed before filed")
            a[r.get("a")].append((d, int(r["n"]))); a["ALL"].append((d, int(r["n"])))
        by[y] = a
    tot = lambda l: sum(n for _, n in l)
    share = lambda l, lo, hi: 100 * sum(n for d, n in l if lo < d <= hi) / tot(l)
    def median(l):
        k = 0
        for d, n in sorted(l):
            k += n
            if k >= tot(l) / 2: return d
    med = {y: median(a["ALL"]) for y, a in by.items()}
    if med[YEARS[-1]] > WIN: sys.exit("FAIL records requests: median past the follow-up window")
    z, o = by[YEARS[-1]], by[2019]; pd = "New York City Police Department"; w = median(o[pd]); dd = dt.date.fromisoformat(last)
    facts = dict(n26=f"{tot(z['ALL']):,}", n19=f"{tot(o['ALL']):,}", open=f"{100 * sum(n for d, n in z['ALL'] if d == math.inf) / tot(z['ALL']):.0f}", asof=f"{dd:%b. %-d, %Y}",
        doe=f"{100 * sum(n for d, n in z['Department of Education'] if d == math.inf) / tot(z['Department of Education']):.0f}", nypdmed="one day" if w == 1 else f"{w:.0f} days",
        dob=f"{share(z['Department of Buildings'], -1, WIN):.0f}", nypd=f"{share(z[pd], -1, WIN):.0f}", fdny=f"{share(z['New York City Fire Department'], -1, WIN):.0f}", nypd19=f"{share(o[pd], -1, WIN):.0f}")
    a, b, c = share(z["ALL"], -1, 5), share(z["ALL"], 5, 30), share(z["ALL"], 30, WIN)
    row = ("Getting public records from a city agency", "foil", [(a, "within five days"), (b, "six to 30 days"), (c, f"31 to {WIN} days"), (100 - a - b - c, f"more than {WIN} days, or still open")], f"For requests filed in fiscal 2026. Half took {med[YEARS[-1]]:.0f} days or less; the rest took longer or are still open.")
    return med, facts, row
# --- parks projects: design start to end of construction, by the fiscal year construction ended
def parks():
    one = {r["trackerid"]: r for r in get("parks", "4hcv-tc5r", select="trackerid,title,designstart,designactualcompletion,procurementstart,procurementactualcompletion,constructionstart,constructionactualcompletion", limit=50000)}.values()  # one row per project, not per site
    D = lambda r, k: dt.date.fromisoformat(r[k][:10]) if r.get(k) else None
    def months(r, a, b):
        x, y = D(r, a), D(r, b); return (y - x).days / 30.4 if x and y else None
    mid = lambda l: statistics.median([x for x in l if x is not None])
    by = defaultdict(list)
    for r in one:
        e = D(r, "constructionactualcompletion"); m = months(r, "designstart", "constructionactualcompletion")
        if m and m > 0: by[e.year + (e.month > 6)].append((m, r))
    z = [r for _, r in by[YEARS[-1]]]; t = sorted(m for m, _ in by[YEARS[-1]])
    bath = [m for y in range(YEARS[-1] - 2, YEARS[-1] + 1) for m, r in by[y] if re.search("bathroom|restroom|comfort station", r["title"], re.I)]
    f = {"pk" + k[0]: f"{mid([months(r, k + 'start', k + 'actualcompletion') for r in z]):.0f}" for k in ("design", "procurement", "construction")}
    late = [m for m, r in by[YEARS[-1] + 1]]; f |= dict(pkln=str(len(late)), pkl=f"{mid(late):.0f}")
    f |= dict(pkn=str(len(z)), pk90=f"{t[int(.9 * len(t))]:.0f}", pkbn=str(len(bath)), pkb=f"{mid(bath):.0f}", pkby=P.word(round(mid(bath) / 12)))
    return {y: mid([m for m, _ in by[y]]) for y in YEARS}, f
FOIL, FACTS, FOILROW = foil(); lookup["FOIL"] = (FOIL, None)
PARK, pf = parks(); lookup["PARK"] = (PARK, None); FACTS |= pf
def facts(t): return re.sub(r"\[\[(\w+)\]\]", lambda m: FACTS[m[1]], t) if t else t
MONTHS = "January February March April May June July August September October November December".split()
def fmt(v): return f"{v:,.0f}" if v >= 100 else f"{v:.1f}".removesuffix(".0")
def fill(t):
    def sub(m):
        i, k = m.groups(); ann, now = lookup[i]
        if k == "nowm":
            n = MONTHS[int(now[0][5:7]) - 1]; return "July" if n == "July" else f"July through {n} 2026"
        if k == "nowc": return P.clock(now[1])
        if k.endswith("m"): return P.clock(ann[2000 + int(k[:2])])
        if k.endswith("k"): return f"{ann[2000 + int(k[:2])] * 1000:,.0f}"
        return fmt(now[1] if k == "now" else ann[2000 + int(k)])
    return re.sub(r"\{([A-Z0-9]+):(\w+)\}", sub, t)
def val(i, k):
    ann, now = lookup[i]; return now[1] if k == "now" else ann[2000 + k]
meta = {x["id"]: x for x in out + ontime}; meta |= {i: dict(days=daytype(x["title"], x["defn"]), goal=x["goal"], og=x["og"], cmp=compare(i)) for i, x in big.items()}
for x in meta.values(): x.setdefault("days", None)
for x in out: x["trend"] = trend(x["v"], x["unit"], base(x["id"]))
for x in ontime: x["trend"] = trend(x["v"], "pct", base(x["id"]))
for x in out + ontime: x["cmp"] = care(x["cmp"], [x["id"]], x["v"], x.get("unit", "pct"), x["trend"])
used = set()
def ref(i): used.add(i); return lookup[i]
need = []; FLAG = {}
for n in N.NEEDS:
    n = dict(n); used |= set(re.findall(r"\{(\w+):", n["value"] + n["body"])) - {"6365", "13623", "13651", "13624", "8825", "11091", "11093"}
    for k in ("value", "vtext", "body"): n[k] = fill(n[k])
    c = n["chart"]
    if c:
        k = c.get("scale", 1)
        if "ref" in c: ann, now = ref(c["ref"])
        else: ann, now = c["pts"], None
        n["chart"] = dict(unit=c["unit"], cap=c.get("cap"), v=[ann[y] * k if y in ann else None for y in YEARS], now=[now[0], now[1] * k] if now else None)
    x = P.SPREAD[n["id"]]; n["eq"], n["vary"] = x["eq"](val), x["var"](val)
    n["src"] = n["src"] + x.get("src", []); n["note"] = " ".join(t for t in (n.get("note"), x.get("note")) if t) or None
 
    r = (c or {}).get("ref"); y = P.TYPED.get(n["id"], {}); m = meta.get(r, {})
    unit = c["unit"] if c else None
    n["days"] = y["days"] if "days" in y else m["days"] if unit == "day" else None
    n["trend"] = dict(zip(("d", "word", "why"), y["trend"])) if "trend" in y else trend([None if x is None else x for x in n["chart"]["v"]], unit, base(r))
    if n["trend"]["d"] == "none" and "word" not in n["trend"]: sys.exit("FAIL no trend for " + n["id"])
    if "word" in y: n["trend"]["word"] = y["word"][n["trend"]["d"]]
    n["unit"] = unit; n["goal"] = m.get("goal"); n["og"] = m.get("og"); n["cmp"] = care(compare(r) or X.COMPARE_NEED.get(n["id"]), [n["id"], r], n["chart"] and n["chart"]["v"], unit, n["trend"]); FLAG[n["id"]] = (n["cmp"] or {}).get("level")
    if n["cmp"] and n["cmp"].get("base"): n["chart"]["base"] = n["cmp"]["base"]
    n["v26"] = n["chart"]["v"][-1] if n["chart"] else None
    if "goal" in y: n["law"] = True
    for k in ("body", "vary", "note"): n[k] = facts(n[k])
    if n["cmp"]: n["cmp"] = dict(n["cmp"], note=facts(n["cmp"]["note"]))
    n["name"] = L.NEEDS[n["id"]]
    need.append(n)
def pair(r, a=None):
    if isinstance(r, tuple): return dict(y=r[0], then=r[1], now=r[2], ytd=None, flag=FLAG.get(a))
    ann, now = lookup[r]; y = min(k for k in ann if k >= base(r))
    return dict(y=y, then=ann[y], now=ann[2026], ytd=now, flag=(X.COMPARE.get(r) or {}).get("level") or FLAG.get(a))
charts = dict(days=[dict(label=l, a=a, span=p, **pair(r, a)) for l, a, r, p in N.DAYS], shares=[dict(label=l, a=a, span=p, **pair(r, a)) for l, a, r, p in N.SHARES],
    keep=[dict(label=l, a=a, parts=[[round(100 * x / sum(q for q, _ in ps), 1), c] for x, c in ps], end=e) for l, a, ps, e in N.KEEP],
    build=[dict(label=l, a=a, months=round(lookup[r][0][2026] / (1 if r == "PARK" else 30.4) if isinstance(r, str) else r, 1), say=s or f"{fmt(lookup[r][0][2026])} {'months' if r == 'PARK' else 'days'}", span=p) for l, a, r, s, p in N.BUILD],
    spread=[dict(label=l, a=a, parts=[[round(x, 1), c] for x, c in ps], end=e) for l, a, ps, e in P.charts(val, sr, FOILROW)])
for c in charts["spread"] + charts["keep"]: assert abs(sum(x for x, _ in c["parts"]) - 100) < .3 and all(x > 0 for x, _ in c["parts"]), c

# --- plain names for the consolidated list
NAMES = [("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'), ("NYCHA waitlist", "Housing Authority's list"), ("a NYCHA", "a Housing Authority"), ("NYCHA", "Housing Authority"),
    ("HPD's", "Housing department's"), ("at HPD", "at the housing department"), ("HPD", "Housing department"), ("a DOT", "a Transportation Department"), ("TLC driver", "taxi or app driver"),
    ("an FDNY", "a Fire Department"), ("OATH trial decision", "City administrative trial decision"), ("CCRB completing", "Civilian Complaint Review Board completing"),
    ("HRA calls", "Human Resources Administration calls"), ("IDNYC cards", "City ID cards (IDNYC)"), ("NYC Health + Hospitals", "the public hospitals"), ("needing ID", "needing identification")]
AG = {"Health And Hospitals Corp": "Public hospitals", "Fire Department of New York": "Fire Department", "New York City Housing Authority": "Housing Authority", "New York City Police Department": "Police Department",
    "Housing Preservation and Development": "Housing Preservation and Development", "Human Resources Administration": "Human Resources Administration"}
def plain(t):
    for a, b in NAMES: t = t.replace(a, b) if t else t
    return t[:1].upper() + t[1:] if t else t
for x in out + ontime:
    for k in ("label", "who", "note"):
        if k in x: x[k] = plain(x[k])
    x["agency"] = AG.get(x["agency"], x["agency"])
for x in out + ontime:
    if x["id"] not in used: x["label"] = L.LIST[x["id"]]
for x in sr: x["end"] = L.SR_END[x["label"]]; x["odd"] = x["label"] in ("Street light out", "Rat sighting"); x["label"] = L.SR[x["label"]]
FULL = {"DOT": "Department of Transportation", "DSNY": "Department of Sanitation", "DEP": "Department of Environmental Protection", "DOHMH": "Department of Health and Mental Hygiene", "DPR": "Parks Department",
    "Housing Preservation and Development": H.HPD, "Human Resources Administration": H.HRA, "Parks": "Parks Department", "Sanitation": "Department of Sanitation", "Transportation": "Department of Transportation", "Health and Mental Hygiene": "Department of Health and Mental Hygiene", "311": "Office of Technology and Innovation, which runs 311"}
def the(x):  # "The Department of Finance", but "NYC Health + Hospitals" and "State courts"
    n = x[0]
    if n == "Federal court": n = "A federal court"
    elif n == "Federal monitor": n = "The federal monitor"
    elif not n.startswith(("NYC", "Citizenship", "Each", "State ", "Fire, ", "The ", "A ", "An ", "311")) or n == "State Legislature" or n.startswith(("State Education", "State Liquor")): n = "The " + n
    return [n, x[1]]
def by(d, lead=None):
    return dict(city=([the([lead, "handles it"])] if lead else []) + [the(x) for x in d.get("city", [])], state=[the(x) for x in d.get("state", [])], fed=[the(x) for x in d.get("fed", [])])
for x in out + ontime: x["by"] = by(H.LIST.get(x["id"], {}), FULL.get(x["agency"], x["agency"]))
for x in sr: x["by"] = by(H.SR.get(x["label"], {}), FULL[x["agency"]])
for n in need: n["by"] = by(H.NEEDS[n["id"]])
small = [x for x in out if x["id"] not in used]; smallot = [x for x in ontime if x["id"] not in used]
city = [x for x in out + ontime if not x.get("pending")]
tr = [x["trend"]["d"] for x in city if x["trend"]["d"] != "none"]
hit = [(x["v"][-1] >= x["goal"]) if "unit" not in x else (x["v"][-1] <= x["goal"]) for x in city if x["goal"]]
cityneeds = [n for n in need if n["g"] != "other"]
counts = dict(needs=len(cityneeds), other=len(need) - len(cityneeds), goals=len(hit), hit=sum(hit), tr=len(tr), same=tr.count("same"), small=len(small), ontime=len(smallot), sr=len(sr), longer=tr.count("longer"), shorter=tr.count("shorter"))
latest = max(x["ytd"][0] for x in out if x["ytd"])
res = dict(meta=dict(years=YEARS, latest=latest, built=dt.date.today().isoformat(), last311=last311, sections=S.SECTIONS, groups=N.GROUPS, counts=counts),
    needs=need, charts=charts, waits=small, ontime=smallot, sr=sr, gaps=[[a, fill(b)] for a, b in N.GAPS], nuance=[[a, fill(b), c] for a, b, c in N.NUANCE])
txt = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(OUT, "tracker.json"), "w").write(txt)
open(os.path.join(OUT, "tracker.js"), "w").write("window.TRACKER=" + txt + ";\n")  # so the page opens straight from the folder
print(len(out), "waits;", len(ontime), "on-time rates;", len(sr), "311 types; latest month", latest)
for b in sorted(BADCLOCK): print("DROPPED impossible clock value", b)
print("\n".join("CHECK " + p for p in problems) or "no mismatches with the printed report")
