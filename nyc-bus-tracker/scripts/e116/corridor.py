#!/usr/bin/env python3
"""Bus speeds along 116th Street, by stretch, from the tracker's GPS extracts.

Same rules as the Flatbush spotlight (scripts/flatbush/corridor.py):
- reference line = 116th Street centerline through the intersections in CUTS
  (Manhattan Av in the west to Pleasant Av in the east); 116th is a straight street
- each fix is projected onto that line; fixes more than LAT_TOL metres off it are ignored,
  so buses on the cross avenues only count while they sit on 116th
- consecutive fixes of the same bus, 15-180 s apart by GPS timestamp, form a pair;
  the pair's along-line distance and time are split across stretches in proportion to
  how much of the pair's span falls in each (a stationary pair goes to the stretch it sits in)
- speed for a stretch = total distance / total time (includes stops, lights and dwell)
- layover phases dropped
Output: corridor_pairs.csv with date, hour (Eastern), direction (E/W), stretch index, route, metres, seconds
"""
import csv, glob, gzip, math, os, collections
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('E116_WORK', HERE)
LAT_TOL = 35.0
NY = ZoneInfo('America/New_York')

# Intersections on 116th Street, west to east (lat, lon): midpoints of the M116 stop pairs
CUTS = [
    ('Manhattan Av', 40.80481, -73.95698),
    ('Malcolm X Blvd', 40.80202, -73.94962),
    ('Fifth Av', 40.80065, -73.94647),
    ('Lexington Av', 40.79854, -73.94148),
    ('Second Av', 40.79712, -73.93805),
    ('First Av', 40.79615, -73.93513),
    ('Pleasant Av', 40.79520, -73.93320),
]
STRETCH = [f'{CUTS[i][0]} to {CUTS[i+1][0]}' for i in range(len(CUTS) - 1)]
REBUILT = [False, False, True, True, True, True]   # bus lanes run Fifth Av to Pleasant Av

R = 6371000.0
LAT0 = math.radians(40.80)


def xy(lat, lon):
    return (math.radians(lon) * R * math.cos(LAT0), math.radians(lat) * R)


P = [xy(la, lo) for _, la, lo in CUTS]
CUM = [0.0]
for i in range(1, len(P)):
    CUM.append(CUM[-1] + math.dist(P[i - 1], P[i]))
CUT_S = CUM[:]   # the cut points are the polyline's vertices


def project(lat, lon):
    x, y = xy(lat, lon)
    best = None
    for i in range(len(P) - 1):
        (x1, y1), (x2, y2) = P[i], P[i + 1]
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = ((x - x1) * dx + (y - y1) * dy) / L2
        # allow a short overrun past either end so buses at the end intersections still count
        lo = -60 / math.sqrt(L2) if i == 0 else 0.0
        hi = 1 + 60 / math.sqrt(L2) if i == len(P) - 2 else 1.0
        t = max(lo, min(hi, t))
        px, py = x1 + t * dx, y1 + t * dy
        d = math.hypot(x - px, y - py)
        if best is None or d < best[0]:
            best = (d, CUM[i] + t * math.sqrt(L2))
    if best is None or best[0] > LAT_TOL:
        return None
    return best[1]


def main():
    out = open(os.path.join(WORK, 'corridor_pairs.csv'), 'w', newline='')
    w = csv.writer(out)
    w.writerow(['date', 'hour', 'dir', 'stretch', 'route', 'm', 's'])
    for f in sorted(glob.glob(os.path.join(WORK, 'extracts/*.csv.gz'))):
        date = os.path.basename(f)[:10]
        fixes = collections.defaultdict(list)
        with gzip.open(f, 'rt') as fh:
            for r in csv.DictReader(fh):
                if 'LAYOVER' in r['phase'].upper():
                    continue
                s = project(float(r['lat']), float(r['lon']))
                if s is None or s < CUT_S[0] - 40 or s > CUT_S[-1] + 40:
                    continue
                fixes[r['vid']].append((int(r['t']), s, r['route']))
        acc = collections.defaultdict(lambda: [0.0, 0.0])
        for vid, fx in fixes.items():
            fx = sorted(set(fx))
            pairs = []
            for (t1, s1, r1), (t2, s2, r2) in zip(fx, fx[1:]):
                dt = t2 - t1
                if dt < 15 or dt > 180 or r1 != r2:
                    pairs.append(None)
                    continue
                ds = s2 - s1
                if abs(ds) / dt > 22:   # >49 mph: GPS jump
                    pairs.append(None)
                    continue
                d = 'E' if ds > 5 else ('W' if ds < -5 else None)
                pairs.append([t1, s1, s2, dt, d, r1])
            # stationary pairs take the direction of the nearest moving pair of the same run
            last = None
            for p in pairs:
                if p is None:
                    last = None
                    continue
                if p[4] is None:
                    p[4] = last
                else:
                    last = p[4]
            nxt = None
            for p in reversed(pairs):
                if p is None:
                    nxt = None
                    continue
                if p[4] is None:
                    p[4] = nxt
                else:
                    nxt = p[4]
            for p in pairs:
                if p is None or p[4] is None:
                    continue
                t1, s1, s2, dt, direction, r1 = p
                lo, hi = min(s1, s2), max(s1, s2)
                hr = datetime.fromtimestamp(t1, NY).hour
                for k in range(len(STRETCH)):
                    a, b = CUT_S[k], CUT_S[k + 1]
                    if k == 0:
                        a -= 40
                    if k == len(STRETCH) - 1:
                        b += 40
                    if hi - lo <= 5:
                        if a <= (lo + hi) / 2 < b:
                            acc[(hr, direction, k, r1)][0] += hi - lo
                            acc[(hr, direction, k, r1)][1] += dt
                        continue
                    ov = min(hi, b) - max(lo, a)
                    if ov <= 0:
                        continue
                    frac = ov / (hi - lo)
                    acc[(hr, direction, k, r1)][0] += ov
                    acc[(hr, direction, k, r1)][1] += dt * frac
        for (hr, d, k, route), (m, s) in acc.items():
            w.writerow([date, hr, d, k, route, round(m, 1), round(s, 1)])
        print(date, len(fixes), flush=True)
    out.close()


if __name__ == '__main__':
    for n, s in zip(STRETCH, [CUT_S[i + 1] - CUT_S[i] for i in range(len(STRETCH))]):
        print(f'{n}: {s / 1609.34:.2f} mi')
    main()
