"""Build index.html and methodology.html from data/raw/bls.json.

No number in the page copy is typed by hand. Every figure is a {{token}} in a template,
filled here from the BLS data, and the build fails if a template uses a token that has no
value, so copy and data cannot drift apart.

    python3 build/build.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = json.loads((ROOT / "data" / "raw" / "bls.json").read_text())
S = {k: v["obs"] for k, v in RAW["series"].items()}
PAIRS = {p["key"]: p for p in RAW["pairs"]}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

JOB_KEYS = ["jobs", "finance", "health", "profbiz", "leisure", "info", "govt"]
INDUSTRY_NAMES = {
    "finance": "Finance and insurance",
    "health": "Health care and social assistance",
    "profbiz": "Professional and business services",
    "leisure": "Leisure and hospitality",
    "info": "Information",
    "govt": "Government",
}
PRICE_KEYS = ["cpi", "core", "shelter"]


def shift(ym, months):
    y, m = map(int, ym.split("-"))
    m += months
    while m < 1:
        y, m = y - 1, m + 12
    while m > 12:
        y, m = y + 1, m - 12
    return f"{y}-{m:02d}"


def mname(ym, year=True):
    y, m = ym.split("-")
    return f"{MONTHS[int(m) - 1]} {y}" if year else MONTHS[int(m) - 1]


def span(first, last):
    """'August to October 2026' or 'November 2025 to January 2026'."""
    if first[:4] == last[:4]:
        return f"{mname(first, False)} to {mname(last)}"
    return f"{mname(first)} to {mname(last)}"


def common_last(a, b):
    return min(max(S[a]), max(S[b]))


def need(sid, ym):
    if ym not in S[sid]:
        sys.exit(f"build stopped: {sid} has no value for {ym}")
    return S[sid][ym]


def window_change(sid, months, back):
    """Percent change in the summed months against the same months `back` months earlier."""
    now = sum(need(sid, m) for m in months)
    then = sum(need(sid, shift(m, -back)) for m in months)
    return 100 * (now / then - 1)


def pct(x):
    return f"{abs(x):.1f}%"


def signed_word(x, up, down, flat="no change"):
    r = round(x, 1)
    return flat if r == 0 else (up if r > 0 else down)


# ---- jobs -------------------------------------------------------------------
tok = {}
jobs = PAIRS["jobs"]
last = common_last(jobs["nyc"], jobs["us"])
win = [shift(last, -2), shift(last, -1), last]
back19 = (int(last[:4]) - 2019) * 12
tok["jobs.span"] = span(win[0], win[2])
tok["jobs.span19"] = span(shift(win[0], -back19), shift(win[2], -back19))
tok["jobs.span_prev"] = span(shift(win[0], -12), shift(win[2], -12))
tok["jobs.last"] = mname(last)
tok["jobs.nyc_level"] = f"{need(jobs['nyc'], last) / 1000:.2f} million"
tok["jobs.nyc_share"] = pct(100 * need(jobs["nyc"], last) / need(jobs["us"], last))
fin = PAIRS["finance"]
tok["finance.nyc_share"] = pct(100 * need(fin["nyc"], last) / need(fin["us"], last))

job_stats = {}
for k in JOB_KEYS:
    p = PAIRS[k]
    if common_last(p["nyc"], p["us"]) < last:
        sys.exit(f"build stopped: {k} ends before {last}")
    st = {side: {"vs19": window_change(p[side], win, back19), "yoy": window_change(p[side], win, 12)}
          for side in ("nyc", "us")}
    job_stats[k] = st
    for side in ("nyc", "us"):
        for m in ("vs19", "yoy"):
            v = st[side][m]
            tok[f"{k}.{side}.{m}"] = pct(v)
            tok[f"{k}.{side}.{m}.more"] = signed_word(v, "more", "fewer", "more")
            tok[f"{k}.{side}.{m}.rose"] = signed_word(v, "rose", "fell", "rose")
            tok[f"{k}.{side}.{m}.signed"] = ("+" if round(v, 1) > 0 else "−" if round(v, 1) < 0 else "") + pct(v)

d = round(job_stats["jobs"]["nyc"]["yoy"], 1) - round(job_stats["jobs"]["us"]["yoy"], 1)
tok["jobs.yoy.verdict"] = ("the city added jobs faster than the nation" if d > 0 else
                           "the city added jobs more slowly than the nation" if d < 0 else
                           "the city and the nation added jobs at the same pace")
g = PAIRS["govt"]["nyc"]
gy = last[:4] if last[5:] >= "09" else str(int(last[:4]) - 1)
summer = (need(g, f"{gy}-07") + need(g, f"{gy}-08")) / 2 - need(g, f"{gy}-06")
tok["govt.summer"] = f"{round(summer):,},000"
tok["govt.summer.year"] = gy

# ---- unemployment -------------------------------------------------------------
u = PAIRS["unemp"]
ulast = common_last(u["nyc"], u["us"])
u19 = f"2019-{ulast[5:]}"
tok["unemp.last"] = mname(ulast)
tok["unemp.m19"] = mname(u19)
for side in ("nyc", "us"):
    tok[f"unemp.{side}"] = f"{need(u[side], ulast):.1f}%"
    tok[f"unemp.{side}.19"] = f"{need(u[side], u19):.1f}%"
gap_now = need(u["nyc"], ulast) - need(u["us"], ulast)
gap_19 = need(u["nyc"], u19) - need(u["us"], u19)
tok["unemp.gap"] = f"{abs(gap_now):.1f} percentage points"
tok["unemp.gap.dir"] = "above" if gap_now > 0 else "below"
tok["unemp.gap19"] = f"{abs(gap_19):.1f} percentage points"
tok["unemp.gap19.dir"] = "above" if gap_19 > 0 else "below"

# ---- prices -------------------------------------------------------------------
c = PAIRS["cpi"]
plast = common_last(c["nyc"], c["us"])
p19 = f"2019-{plast[5:]}"
tok["prices.last"] = mname(plast)
tok["prices.prev"] = mname(shift(plast, -12))
tok["prices.m19"] = mname(p19)
for k in PRICE_KEYS:
    p = PAIRS[k]
    if common_last(p["nyc"], p["us"]) < plast:
        sys.exit(f"build stopped: {k} ends before {plast}")
    for side in ("nyc", "us"):
        yoy = 100 * (need(p[side], plast) / need(p[side], shift(plast, -12)) - 1)
        since = 100 * (need(p[side], plast) / need(p[side], p19) - 1)
        tok[f"{k}.{side}.yoy"] = pct(yoy)
        tok[f"{k}.{side}.yoy.rose"] = signed_word(yoy, "rose", "fell", "rose")
        tok[f"{k}.{side}.since19"] = pct(since)

tok["fetched"] = RAW["fetched"]
tok["range"] = f"2019 to {mname(max(plast, last))}"


# ---- chart series -------------------------------------------------------------
def months_between(a, b):
    out, m = [], a
    while m <= b:
        out.append(m)
        m = shift(m, 1)
    return out


def vs_same_month_2019(sid, end):
    rows = []
    for m in months_between("2020-01", end):
        base = f"2019-{m[5:]}"
        v = S[sid].get(m)
        rows.append(None if v is None else round(100 * (v / S[sid][base] - 1), 2))
    return rows


def yoy_series(sid, start, end):
    rows = []
    for m in months_between(start, end):
        a, b = S[sid].get(m), S[sid].get(shift(m, -12))
        rows.append(None if a is None or b is None else round(100 * (a / b - 1), 2))
    return rows


def level_series(sid, start, end):
    return [S[sid].get(m) for m in months_between(start, end)]


charts = {
    "jobs": {"months": months_between("2020-01", last),
             "series": {k: {"nyc": vs_same_month_2019(PAIRS[k]["nyc"], last),
                            "us": vs_same_month_2019(PAIRS[k]["us"], last)} for k in JOB_KEYS}},
    "unemp": {"months": months_between("2019-01", ulast),
              "nyc": level_series(u["nyc"], "2019-01", ulast),
              "us": level_series(u["us"], "2019-01", ulast)},
    "prices": {"months": months_between("2019-01", plast),
               "series": {k: {"nyc": yoy_series(PAIRS[k]["nyc"], "2019-01", plast),
                              "us": yoy_series(PAIRS[k]["us"], "2019-01", plast)} for k in PRICE_KEYS}},
    "names": INDUSTRY_NAMES,
    "order": sorted(INDUSTRY_NAMES, key=lambda k: -(job_stats[k]["nyc"]["vs19"] - job_stats[k]["us"]["vs19"])),
    "stats": {k: {side: {m: round(v, 2) for m, v in st[side].items()} for side in st} for k, st in job_stats.items()},
    "window": {"span": tok["jobs.span"], "span19": tok["jobs.span19"], "span_prev": tok["jobs.span_prev"]},
}
tok["DATA"] = json.dumps(charts, separators=(",", ":"))

# The series table on the methods page, written from the same pair list the fetch used.
rows = []
for p in RAW["pairs"]:
    if p["key"] == "ahe":
        continue
    rows.append(f'<tr><td>{p["label"]}</td><td><a href="https://data.bls.gov/timeseries/{p["nyc"]}">{p["nyc"]}</a></td>'
                f'<td><a href="https://data.bls.gov/timeseries/{p["us"]}">{p["us"]}</a></td>'
                f'<td>{mname(max(S[p["nyc"]]))}</td><td>{mname(max(S[p["us"]]))}</td></tr>')
tok["SERIES_ROWS"] = "\n".join(rows)
a = PAIRS["ahe"]
ahe_yoy = yoy_series(a["nyc"], shift(last, -11), last)
tok["ahe.min"] = pct(min(ahe_yoy))
tok["ahe.max"] = pct(max(ahe_yoy))
tok["ahe.span"] = span(shift(last, -11), last)
ahe_us = yoy_series(a["us"], shift(last, -11), last)
tok["ahe.us.min"] = pct(min(ahe_us))
tok["ahe.us.max"] = pct(max(ahe_us))


# ---- render -------------------------------------------------------------------
def render(name):
    text = (ROOT / "build" / f"{name}.template.html").read_text()
    used = set(re.findall(r"\{\{([^}]+)\}\}", text))
    missing = sorted(used - tok.keys())
    if missing:
        sys.exit(f"build stopped: {name} uses tokens with no value: {missing}")
    out = re.sub(r"\{\{([^}]+)\}\}", lambda m: tok[m.group(1)], text)
    (ROOT / f"{name}.html").write_text(out)
    return used


used = render("index") | render("methodology")
print(f"ok: jobs through {last}, unemployment through {ulast}, prices through {plast}; {len(used)} tokens")
