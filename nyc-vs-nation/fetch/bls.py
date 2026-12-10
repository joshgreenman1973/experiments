"""Pull every series the page uses, New York City and national, in ONE BLS API request.

Both sides of every comparison come from the same request, so they are the same
vintage: no chance of a revised national number sitting beside an unrevised city one.

Writes data/raw/bls.json. Fails (exit 1, nothing written) if any series is missing or
empty, has a gap other than October 2025, or ends earlier or holds fewer months than the
saved copy. If nothing changed it leaves the saved copy, and its pull date, alone.

    python3 fetch/bls.py
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "bls.json"
API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"  # keyless: 25 series, 10 years a request
END = int(time.strftime("%Y"))
START = END - 9  # the keyless API serves at most ten years a request; older months come from the saved copy

# (key, NYC series, US series, label). Each pair is the same program, the same
# definition and the same seasonal treatment. See methodology.html for why each pair matches.
PAIRS = [
    ("jobs",       "SMU36935610000000001", "CEU0000000001",  "Payroll jobs, total nonfarm (thousands, not seasonally adjusted)"),
    ("finance",    "SMU36935615552000001", "CEU5552000001",  "Finance and insurance jobs"),
    ("health",     "SMU36935616562000001", "CEU6562000001",  "Health care and social assistance jobs"),
    ("profbiz",    "SMU36935616000000001", "CEU6000000001",  "Professional and business services jobs"),
    ("leisure",    "SMU36935617000000001", "CEU7000000001",  "Leisure and hospitality jobs"),
    ("info",       "SMU36935615000000001", "CEU5000000001",  "Information jobs"),
    ("govt",       "SMU36935619000000001", "CEU9000000001",  "Government jobs"),
    ("unemp",      "LASCT365100000000003", "LNS14000000",    "Unemployment rate (percent, seasonally adjusted)"),
    ("ahe",        "SMU36935610500000003", "CEU0500000003",  "Average hourly earnings, private employees (dollars, not seasonally adjusted)"),
    ("cpi",        "CUURS12ASA0",          "CUUR0000SA0",    "Consumer prices, all items (CPI-U, not seasonally adjusted)"),
    ("core",       "CUURS12ASA0L1E",       "CUUR0000SA0L1E", "Consumer prices excluding food and energy"),
    ("shelter",    "CUURS12ASAH1",         "CUUR0000SAH1",   "Consumer prices, shelter"),
]
# Months BLS never published: the October 2025 household survey and CPI collection lapsed
# during the federal shutdown. These may be blank; nothing else may be.
KNOWN_GAPS = {"2025-10"}


class FetchError(Exception):
    pass


def post(ids, tries=3):
    body = json.dumps({"seriesid": ids, "startyear": str(START), "endyear": str(END)}).encode()
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                resp = json.load(r)
            if resp.get("status") != "REQUEST_SUCCEEDED":
                raise FetchError(f"BLS said {resp.get('status')}: {resp.get('message')}")
            return resp
        except Exception as e:  # network errors and BLS throttling both retry, then raise
            last = e
            time.sleep(5 * (i + 1))
    raise FetchError(f"BLS request failed after {tries} tries: {last}")


def main():
    ids = [s for _, a, b, _ in PAIRS for s in (a, b)]
    assert len(ids) <= 25, "keyless API takes 25 series a request"
    resp = post(ids)
    series = {}
    for s in resp["Results"]["series"]:
        obs, gaps = {}, []
        for d in s["data"]:
            if not d["period"].startswith("M") or d["period"] == "M13":
                continue
            ym = f"{d['year']}-{d['period'][1:]}"
            if d["value"] in ("-", ""):
                gaps.append(ym)
                continue
            obs[ym] = float(d["value"])
        series[s["seriesID"]] = {"obs": dict(sorted(obs.items())), "blank": sorted(gaps)}

    prev = json.loads(OUT.read_text()) if OUT.exists() else None
    if prev:  # keep months older than this request's window from the saved copy
        for sid, s in series.items():
            old = prev["series"].get(sid, {}).get("obs", {})
            early = {m: v for m, v in old.items() if m < f"{START}-01"}
            s["obs"] = dict(sorted({**early, **s["obs"]}.items()))
    problems = []
    for sid in ids:
        s = series.get(sid)
        if not s or not s["obs"]:
            problems.append(f"{sid}: no data")
            continue
        first, last = min(s["obs"]), max(s["obs"])
        if first > "2018-01":
            problems.append(f"{sid}: starts {first}; the page needs 2018 onward")
        if prev and sid in prev["series"]:
            old = prev["series"][sid]["obs"]
            if last < max(old):
                problems.append(f"{sid}: now ends {last}, the saved copy ended {max(old)}")
            if len(s["obs"]) < len(old):
                problems.append(f"{sid}: {len(s['obs'])} months, the saved copy had {len(old)}")
        # every month between first and last must be present, except the known gap
        y, m = map(int, first.split("-"))
        while f"{y}-{m:02d}" <= last:
            ym = f"{y}-{m:02d}"
            if ym not in s["obs"] and ym not in KNOWN_GAPS:
                problems.append(f"{sid}: missing {ym}")
            m += 1
            if m == 13:
                y, m = y + 1, 1
    if problems:
        sys.exit("not writing; problems:\n  " + "\n  ".join(problems))

    if prev and prev["series"] == series:
        print("unchanged: BLS has published nothing new; saved copy kept")
        return
    out = {"fetched": time.strftime("%Y-%m-%d"), "api": API, "request_years": [START, END],
           "pairs": [{"key": k, "nyc": a, "us": b, "label": l} for k, a, b, l in PAIRS],
           "series": series}
    text = json.dumps(out, indent=1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(text)
    tmp.replace(OUT)
    print(f"ok: {len(series)} series, sha256 {hashlib.sha256(text.encode()).hexdigest()[:12]}")
    for k, a, b, _ in PAIRS:
        print(f"  {k:9s} NYC to {max(series[a]['obs'])}  US to {max(series[b]['obs'])}")


if __name__ == "__main__":
    try:
        main()
    except FetchError as e:
        sys.exit(str(e))
