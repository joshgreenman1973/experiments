#!/usr/bin/env python3
"""MTA monthly bus speed for every Manhattan local, limited and Select Bus route,
weekdays 7 a.m. to 7 p.m., from MTA Bus Speeds (data.ny.gov r6db-kkzj).
Writes mta/manhattan_routes.json: {route: {YYYY-MM: mph}}, mph = route miles / route hours.
"""
import json, os, urllib.parse, urllib.request

WORK = os.environ.get('E116_WORK', os.path.dirname(os.path.abspath(__file__)))
q = ("SELECT month, route_id, sum(sum_mileage) AS mi, sum(sum_time) AS hrs "
     "WHERE day_type='Weekday' AND hour_of_day >= 7 AND hour_of_day <= 18 AND route_type != 'Express' "
     "AND starts_with(route_id, 'M') AND month >= '2024-09-01T00:00:00' GROUP BY month, route_id LIMIT 50000")
url = 'https://data.ny.gov/resource/r6db-kkzj.json?' + urllib.parse.urlencode({'$query': q})
rows = json.load(urllib.request.urlopen(url, timeout=180))
out = {}
for r in rows:
    if float(r['hrs']) > 0:
        out.setdefault(r['route_id'], {})[r['month'][:7]] = round(float(r['mi']) / float(r['hrs']), 3)
if len(out) < 35 or 'M116' not in out:
    raise SystemExit(f'implausible r6db-kkzj answer: {len(out)} routes')
os.makedirs(os.path.join(WORK, 'mta'), exist_ok=True)
json.dump(out, open(os.path.join(WORK, 'mta/manhattan_routes.json'), 'w'), indent=0)
print(len(rows), 'rows', len(out), 'routes')
