#!/usr/bin/env python3
"""Download DSNY mechanical-broom GPS visits (SweepNYC Street Cleaning, NYC Open Data c23c-uwsm)
and boil them down to one row per street segment per day: the first and last time a broom's GPS
touched the segment. Writes tools/cache/visits.json as
  {"pulled": ..., "from": ..., "to": ..., "seg": {physical_id: [[yyyymmdd, first_min, last_min], ...]}}
Times in the dataset are New York local clock times.

  python3 tools/fetch_visits.py [months=6]
"""
import json, os, sys, time, urllib.parse, urllib.request
from datetime import date, timedelta

API = "https://data.cityofnewyork.us/resource/c23c-uwsm.json"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "visits.json")
UA = {"User-Agent": "Sweep-build/1.0"}


def get(params):
    q = urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(f"{API}?{q}", headers=UA), timeout=300))
        except Exception as e:
            print("  retry", attempt, e, flush=True); time.sleep(10 * (attempt + 1))
    sys.exit("download failed")


def main():
    months = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    last = get({"$select": "max(date_visited) as m"})[0]["m"][:10]
    to = date.fromisoformat(last)
    frm = to - timedelta(days=round(months * 30.4))
    print(f"visits {frm} .. {to}", flush=True)
    seg = {}
    rows = 0
    # one month at a time keeps each grouped query small enough for the portal
    d = frm
    while d <= to:
        e = min(to, d + timedelta(days=30))
        off = 0
        while True:
            page = get({"$select": "physical_id, date_trunc_ymd(date_visited) as d, min(date_visited) as a, max(date_visited) as b",
                        "$where": f"date_visited >= '{d}T00:00:00' and date_visited < '{e + timedelta(days=1)}T00:00:00'",
                        "$group": "physical_id, d", "$order": "physical_id, d", "$limit": 50000, "$offset": off})
            for r in page:
                a, b = r["a"], r["b"]
                seg.setdefault(r["physical_id"], []).append([int(r["d"][:10].replace("-", "")),
                                                             int(a[11:13]) * 60 + int(a[14:16]), int(b[11:13]) * 60 + int(b[14:16])])
            rows += len(page); off += len(page)
            print(f"  {d}..{e}: {off}", flush=True)
            if len(page) < 50000:
                break
        d = e + timedelta(days=1)
    if rows < 100000:
        sys.exit(f"only {rows} segment-days came back; refusing to write")
    for v in seg.values():
        v.sort()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"pulled": date.today().isoformat(), "from": frm.isoformat(), "to": to.isoformat(), "seg": seg}, open(OUT, "w"))
    print(f"{rows} segment-days, {len(seg)} segments -> {OUT}")


if __name__ == "__main__":
    main()
