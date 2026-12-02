#!/usr/bin/env python3
"""Each corridor's monthly speed from MTA Bus Route Segment Speeds, 2023 on -> $LANES_WORK/mta_monthly.json.

Used for one thing: how much a street's buses normally speed up or slow down between two stretches of the
year, in years before any of the 2026 work. The tracker's own GPS archive starts July 1, 2026, so it cannot
answer that; the MTA's segment speeds go back to January 2023.

Matching. The MTA times buses between "timepoint" stops, often a mile or more apart. Both timepoints of a
segment are placed on the route's GTFS shape (the same shape the corridor was cut from, within 120 m), and
the segment is kept when it runs along the corridor: the stretch between its timepoints overlaps the corridor
by at least 30% of the corridor's length or 50% of the segment's, and the distance along the shape is within
30% of the MTA's road distance (so the bus really takes that street). A kept segment usually extends past the
corridor's ends; "share on corridor" in the output says how much of the measured distance is the corridor
itself (corridor length / length of route between the first and last matched timepoint). Direction: a segment whose second timepoint lies farther along the corridor is "fwd".

Speed. Per hour (7 a.m. to 6 p.m.): total distance / total time over kept segments, weighted by trips. A
month's speed is the harmonic mean of its hours (each hour counts equally), as in measure.py; a month needs
10 of the 12 hours.
usage: LANES_WORK=<folder> python3 seasonal.py
"""
import collections, csv, glob, json, os
import corridors as C

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)
TOL = 120.0


def main():
    P = json.load(open(os.path.join(HERE, 'projects.json')))
    cor = json.load(open(os.path.join(WORK, 'corridors.json')))
    feed = {f"{p['id']}-{c['key']}": c['feed'] for p in P['projects'] for c in p.get('corridors', [])}
    out = {}
    for f in sorted(glob.glob(os.path.join(WORK, 'mta', 'seg_*.csv'))):
        pid = os.path.basename(f)[4:-4]
        rows = list(csv.DictReader(open(f)))
        for cid in [k for k in cor if k.startswith(pid + '-')]:
            c = cor[cid]
            _, shapes = C.load(feed[cid])
            S = [C.xy(la, lo) for la, lo in shapes[c['shape']]]
            a = C.nearest(S, C.xy(c['line'][0][1], c['line'][0][0]))[3]
            b = C.nearest(S, C.xy(c['line'][-1][1], c['line'][-1][0]))[3]
            sign = 1 if b > a else -1
            lo, hi = min(a, b), max(a, b)
            clen = hi - lo
            pos = {}
            seg_info = {}
            acc = collections.defaultdict(lambda: [0.0, 0.0])   # (dir, ym, hour) -> [miles x trips, hours x trips]
            for r in rows:
                if r['route_id'] not in c['routes']:
                    continue
                key = (r['route_id'], r['direction'], r['timepoint_stop_name'], r['next_timepoint_stop_name'])
                if key not in seg_info:
                    seg_info[key] = None
                    p1 = pos.setdefault((r['timepoint_stop_latitude'], r['timepoint_stop_longitude']),
                                        C.nearest(S, C.xy(float(r['timepoint_stop_latitude']), float(r['timepoint_stop_longitude']))))
                    p2 = pos.setdefault((r['next_timepoint_stop_latitude'], r['next_timepoint_stop_longitude']),
                                        C.nearest(S, C.xy(float(r['next_timepoint_stop_latitude']), float(r['next_timepoint_stop_longitude']))))
                    if p1[0] <= TOL and p2[0] <= TOL:
                        s1, s2 = p1[3], p2[3]
                        along = abs(s2 - s1)
                        road = float(r['road_distance'] or 0) * 1609.34
                        ov = max(0.0, min(hi, max(s1, s2)) - max(lo, min(s1, s2)))
                        if road > 0 and 0.7 <= along / road <= 1.3 and (ov >= 0.3 * clen or ov >= 0.5 * along):
                            d = 'fwd' if (s2 - s1) * sign > 0 else 'back'
                            if not (c['oneWay'] and d == 'back'):
                                ends = sorted([(s1, r['timepoint_stop_name']), (s2, r['next_timepoint_stop_name'])])
                                seg_info[key] = (d, road, ov, ends[0][0], ends[1][0], ends[0][1], ends[1][1])
                info = seg_info[key]
                if not info:
                    continue
                try:
                    dm, tt, n = float(r['road_distance']), float(r['average_travel_time']), float(r['bus_trip_count'])
                except ValueError:
                    continue
                if tt <= 0 or n <= 0:
                    continue
                ym = f"{int(r['year'])}-{int(r['month']):02d}"
                x = acc[(info[0], ym, int(r['hour_of_day']))]
                x[0] += dm * n
                x[1] += tt / 60 * n
            for d in (['fwd'] if c['oneWay'] else ['fwd', 'back']):
                segs = {k: v for k, v in seg_info.items() if v and v[0] == d}
                if not segs:
                    continue
                hrs = collections.defaultdict(list)
                for (dd, ym, h), (m, t) in acc.items():
                    if dd == d and t > 0 and 7 <= h <= 18:
                        hrs[ym].append(m / t)
                months = {ym: round(len(v) / sum(1 / x for x in v), 3) for ym, v in sorted(hrs.items()) if len(v) >= 10}
                names = sorted({(k[2], k[3]) for k in segs})
                first = min(segs.values(), key=lambda v: v[3])
                last = max(segs.values(), key=lambda v: v[4])
                a0, a1 = first[3], last[4]
                span = a1 - a0   # stretch of the route the matched segments cover, along the shape
                share = min(1.0, clen / span) if span else 1.0
                out[f'{cid}|{d}'] = {'months': months, 'segments': [f'{x} to {y}' for x, y in names],
                                     'segMiles': round(span / 1609.34, 2), 'share': round(share, 2),
                                     'ends': [first[5], last[6]], 'routes': sorted({k[0] for k in segs})}
                print(f'{cid:16} {d:4} {len(names)} seg, covering {span / 1609.34:.2f} mi of route, corridor {share:.0%} of it,'
                      f' {len(months)} months', names[:2])
    json.dump(out, open(os.path.join(WORK, 'mta_monthly.json'), 'w'), indent=0)


if __name__ == '__main__':
    main()
