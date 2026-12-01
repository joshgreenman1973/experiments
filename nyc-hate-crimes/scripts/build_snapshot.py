"""Save a snapshot of NYPD Hate Crimes (bqiq-cu78) for the dashboard.

The page asks NYC Open Data for the live table first and falls back to this
file if that request fails. Rows are kept exactly as published, one row per
complaint-and-arrest pair; the page does the de-duplication.

Usage: python3 build_snapshot.py <out.json>
Standard library only. Retries 403/429, which Socrata returns when the
anonymous pool is throttled.
"""
import json
import sys
import time
import urllib.request

FIELDS = [
    "full_complaint_id", "record_create_date", "complaint_year_number", "month_number",
    "complaint_precinct_code", "county", "law_code_category_description",
    "offense_description", "pd_code_description", "bias_motive_description",
    "offense_category", "arrest_id", "arrest_date",
]
URL = ("https://data.cityofnewyork.us/resource/bqiq-cu78.json?$limit=50000&$order=full_complaint_id"
       "&$select=" + ",".join(FIELDS))
META = "https://data.cityofnewyork.us/api/views/bqiq-cu78.json"


def get(url):
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and attempt < 5:
                time.sleep(5 * (attempt + 1))
                continue
            raise


def main():
    rows = get(URL)
    if not rows:
        sys.exit("FAIL: Socrata returned zero rows")
    meta = get(META)
    out = {
        "fields": FIELDS,
        "rows": [[r.get(f) for f in FIELDS] for r in rows],
        "fetched": time.strftime("%Y-%m-%d"),
        "rowsUpdatedAt": meta.get("rowsUpdatedAt"),
    }
    with open(sys.argv[1], "w") as fh:
        json.dump(out, fh, separators=(",", ":"))
    print(f"{len(rows)} rows saved")


if __name__ == "__main__":
    main()
