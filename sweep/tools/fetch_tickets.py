#!/usr/bin/env python3
"""Download street-cleaning tickets (DOF violation code 21) from NYC Open Data's Parking Violations
Issued files and keep only what Sweep needs: where on the street, which day and what minute.
License plates and summons numbers are never requested.

Writes tools/cache/tickets.json as
  {"pulled", "from", "to", "rows": [[boro, street_code, house_number, "F"|"O", yyyymmdd, minute], ...]}

  python3 tools/fetch_tickets.py [months=12]

Each fiscal year (July to June) is its own dataset; add the new id to FILES every summer.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from collections import Counter
from datetime import date, timedelta

FILES = {"2026": ("9mwx-gamw", "violation_in_front_of_or"), "2027": ("pvqr-7yc4", "violation_in_front_of_or_opposite")}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "tickets.json")
UA = {"User-Agent": "Sweep-build/1.0"}
COUNTY = {"NY": "1", "MN": "1", "NEWY": "1", "NEW Y": "1", "BX": "2", "BRONX": "2", "K": "3", "BK": "3", "KINGS": "3",
          "KING": "3", "Q": "4", "QN": "4", "QNS": "4", "QUEEN": "4", "QUEENS": "4", "R": "5", "ST": "5", "RICH": "5", "RC": "5"}


def get(ds, params):
    q = urllib.parse.urlencode(params)
    for attempt in range(7):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://data.cityofnewyork.us/resource/{ds}.json?{q}", headers=UA), timeout=300))
        except Exception as e:
            print("  retry", attempt, e, flush=True); time.sleep(10 * (attempt + 1))
    sys.exit("download failed")


def minute(s):
    m = re.match(r"^(\d\d):?(\d\d)\s*([AP])", (s or "").upper())
    if not m or int(m[1]) > 12 or int(m[2]) > 59:
        return None
    return (int(m[1]) % 12 + (12 if m[3] == "P" else 0)) * 60 + int(m[2])


def main():
    months = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    today = date.today().isoformat()
    newest = max(FILES)
    last = get(FILES[newest][0], {"$select": "max(issue_date) as m", "$where": f"violation_code='21' and issue_date<='{today}'"})[0]["m"][:10]
    d1 = date.fromisoformat(last); d0 = d1 - timedelta(days=round(months * 30.44))
    print("tickets from", d0, "to", d1, flush=True)
    rows, drop, counties = [], Counter(), Counter()
    for fy, (ds, front) in FILES.items():
        where = f"violation_code='21' and issue_date between '{d0}' and '{d1}'"
        want = int(get(ds, {"$select": "count(*) as n", "$where": where})[0]["n"]); got = 0
        while got < want:
            page = get(ds, {"$select": f"violation_county as c,street_code1 as s,house_number as h,{front} as f,issue_date as d,violation_time as t",
                            "$where": where, "$order": ":id", "$limit": 50000, "$offset": got})
            if not page:
                break
            got += len(page)
            for r in page:
                b, t = COUNTY.get((r.get("c") or "").upper().strip()), minute(r.get("t"))
                counties[r.get("c")] += b is None
                f = (r.get("f") or "").upper()[:1]
                if b is None: drop["no borough"] += 1
                elif t is None: drop["no time"] += 1
                elif not r.get("h") or not (r.get("s") or "").strip("0"): drop["no address"] += 1
                elif f not in ("F", "O"): drop["no side"] += 1
                else: rows.append([b, r["s"].zfill(5), r["h"].strip().upper(), f, int(r["d"][:10].replace("-", "")), t])
            print(f"  FY{fy} {got}/{want}", flush=True)
        if got < want:
            sys.exit(f"FY{fy}: only {got} of {want} rows came back")
    if len(rows) < 100000 * months:
        sys.exit(f"only {len(rows)} usable tickets; expected well over {100000 * months}")
    json.dump({"pulled": today, "from": d0.isoformat(), "to": d1.isoformat(), "rows": rows}, open(OUT, "w"), separators=(",", ":"))
    print(len(rows), "kept; dropped", dict(drop), "unknown counties", counties.most_common(8))


if __name__ == "__main__":
    main()
