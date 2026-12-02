#!/usr/bin/env python3
"""Download MTA Bus Route Segment Speeds for each project's routes, inside each project's area.

data.ny.gov 58t6-89vi (2023-24) and kufs-yh3x (2025 on): average travel time between timepoint stops,
by route, direction, month, weekday and hour. Kept: weekdays, hours 7 a.m. to 6 p.m. (7-18), every segment of
each project's routes. Timepoints can be a mile or more apart, so the segment that covers a corridor often starts
and ends outside it; seasonal.py matches segments to corridors along the route's GTFS shape.
usage: LANES_WORK=<folder> python3 mta_seg.py   -> $LANES_WORK/mta/seg_<project>.csv
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)
SETS = ['58t6-89vi', 'kufs-yh3x']
COLS = ['year', 'month', 'day_of_week', 'hour_of_day', 'route_id', 'direction', 'timepoint_stop_name',
        'next_timepoint_stop_name', 'timepoint_stop_latitude', 'timepoint_stop_longitude',
        'next_timepoint_stop_latitude', 'next_timepoint_stop_longitude', 'road_distance',
        'average_travel_time', 'bus_trip_count']


def get(ds, where, offset):
    q = {'$select': ','.join(COLS), '$where': where, '$limit': 50000, '$offset': offset,
         '$order': 'year,month,route_id,direction,timepoint_stop_name,day_of_week,hour_of_day'}
    url = f'https://data.ny.gov/resource/{ds}.json?' + urllib.parse.urlencode(q)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return json.load(r)
        except Exception as e:
            print('retry', ds, offset, e, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f'failed {ds} {offset}')


def main():
    P = json.load(open(os.path.join(HERE, 'projects.json')))
    cor = json.load(open(os.path.join(WORK, 'corridors.json')))
    os.makedirs(os.path.join(WORK, 'mta'), exist_ok=True)
    only = set(sys.argv[1:])
    for p in P['projects']:
        keys = [k for k in cor if k.startswith(p['id'] + '-')]
        if not keys or (only and p['id'] not in only):
            continue
        dst = os.path.join(WORK, 'mta', f"seg_{p['id']}.csv")
        if os.path.exists(dst) and not only:
            continue
        routes = sorted({r for k in keys for r in cor[k]['routes']})
        where = (f"route_id in ({','.join(repr(r) for r in routes)}) and hour_of_day between 7 and 18 and "
                 "day_of_week in ('Monday','Tuesday','Wednesday','Thursday','Friday')")
        rows = []
        for ds in SETS:
            off = 0
            while True:
                b = get(ds, where, off)
                rows += b
                if len(b) < 50000:
                    break
                off += 50000
        with open(dst, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=COLS)
            w.writeheader()
            for r in rows:
                w.writerow({k: r.get(k, '') for k in COLS})
        print(p['id'], routes, len(rows), flush=True)


if __name__ == '__main__':
    main()
