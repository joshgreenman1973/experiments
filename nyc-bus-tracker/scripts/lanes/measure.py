#!/usr/bin/env python3
"""Daily bus speed on each project corridor, from the extracts -> corridor_daily.csv.

Same rules as the Flatbush and 116th Street spotlights:
- each position of a project's routes is projected onto the corridor line; positions more than
  LAT_TOL metres off it, or more than 40 m past either end, are ignored
- consecutive positions of the same bus on the same route, 15-180 s apart by GPS timestamp, form
  a pair; along-line distance / time is the pair's speed (stops, lights and dwell included)
- layover phases and pairs faster than 22 m/s (49 mph, a GPS jump) are dropped
- direction: "fwd" runs from the corridor's first point to its last, "back" the other way;
  pairs standing still take the direction of the nearest moving pair of the same run
- each hour's speed = distance / time; a day's speed = harmonic mean of hours 7 a.m. to 6 p.m.
  (each of the 12 hours counts equally); a day needs MIN_HOURS hours with at least MIN_SEC
  seconds of bus time on the corridor
Output columns: project, date, dir, mph, hours, busMinutes
"""
import csv, glob, gzip, json, math, os, collections
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)
LAT_TOL = 35.0
MIN_HOURS = 10
MIN_SEC = 60
NY = ZoneInfo('America/New_York')
R = 6371000.0
LAT0 = math.radians(40.72)


def xy(lat, lon):
    return (math.radians(lon) * R * math.cos(LAT0), math.radians(lat) * R)


class Line:
    def __init__(self, coords):
        self.P = [xy(la, lo) for lo, la in coords]
        self.cum = [0.0]
        for i in range(1, len(self.P)):
            self.cum.append(self.cum[-1] + math.dist(self.P[i - 1], self.P[i]))
        self.L = self.cum[-1]

    def project(self, lat, lon):
        x, y = xy(lat, lon)
        best = None
        n = len(self.P) - 1
        for i in range(n):
            (x1, y1), (x2, y2) = self.P[i], self.P[i + 1]
            dx, dy = x2 - x1, y2 - y1
            L2 = dx * dx + dy * dy
            if L2 == 0:
                continue
            L = math.sqrt(L2)
            t = ((x - x1) * dx + (y - y1) * dy) / L2
            lo = -40 / L if i == 0 else 0.0
            hi = 1 + 40 / L if i == n - 1 else 1.0
            t = max(lo, min(hi, t))
            d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
            if best is None or d < best[0]:
                best = (d, self.cum[i] + t * L)
        if best is None or best[0] > LAT_TOL:
            return None
        return best[1]


def main():
    cor = json.load(open(os.path.join(WORK, 'corridors.json')))
    lines = {k: Line(v['line']) for k, v in cor.items()}
    byroute = collections.defaultdict(list)
    for k, v in cor.items():
        for r in v['routes']:
            byroute[r].append(k)
    out = open(os.path.join(WORK, 'corridor_daily.csv'), 'w', newline='')
    w = csv.writer(out)
    w.writerow(['project', 'date', 'dir', 'mph', 'hours', 'busMinutes'])
    for f in sorted(glob.glob(os.path.join(WORK, 'extracts/*.csv.gz'))):
        date = os.path.basename(f)[:10]
        fixes = collections.defaultdict(list)   # (project, vid) -> [(t, s, route)]
        with gzip.open(f, 'rt') as fh:
            for r in csv.DictReader(fh):
                if 'LAYOVER' in r['phase'].upper():
                    continue
                for k in byroute.get(r['route'], ()):
                    s = lines[k].project(float(r['lat']), float(r['lon']))
                    if s is not None:
                        fixes[(k, r['vid'])].append((int(r['t']), s, r['route']))
        acc = collections.defaultdict(lambda: [0.0, 0.0])   # (project, hour, dir) -> [m, s]
        for (k, vid), fx in fixes.items():
            fx = sorted(set(fx))
            pairs = []
            for (t1, s1, r1), (t2, s2, r2) in zip(fx, fx[1:]):
                dt = t2 - t1
                if dt < 15 or dt > 180 or r1 != r2 or abs(s2 - s1) / dt > 22:
                    pairs.append(None)
                    continue
                ds = s2 - s1
                pairs.append([t1, ds, dt, 'fwd' if ds > 5 else ('back' if ds < -5 else None)])
            for seq in (pairs, list(reversed(pairs))):
                last = None
                for p in seq:
                    if p is None:
                        last = None
                    elif p[3] is None:
                        p[3] = last
                    else:
                        last = p[3]
            for p in pairs:
                if p is None or p[3] is None:
                    continue
                if cor[k]['oneWay'] and p[3] != 'fwd':
                    continue
                hr = datetime.fromtimestamp(p[0], NY).hour
                a = acc[(k, hr, p[3])]
                a[0] += abs(p[1])
                a[1] += p[2]
        days = collections.defaultdict(list)
        for (k, hr, d), (m, s) in acc.items():
            if 7 <= hr <= 18 and s >= MIN_SEC and m > 0:
                days[(k, d)].append((m / s, s))
        for (k, d), hs in sorted(days.items()):
            if len(hs) >= MIN_HOURS:
                v = len(hs) / sum(1 / x for x, _ in hs)
                w.writerow([k, date, d, round(v * 2.23694, 3), len(hs), round(sum(s for _, s in hs) / 60)])
        print(date, len(fixes), flush=True)
    out.close()


if __name__ == '__main__':
    main()
