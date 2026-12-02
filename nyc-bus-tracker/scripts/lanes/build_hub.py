#!/usr/bin/env python3
"""Build data/spotlight/lanes.json: every 2026 bus project, what the city said, and what the speeds show.

Inputs
  projects.json (this folder)        project facts, sources, corridors, comparison windows, policies
  $LANES_WORK/corridor_daily.csv     measure.py
  $LANES_WORK/corridors.json         corridors.py
  $LANES_WORK/mta/routes_monthly_raw.json   MTA Bus Speeds (data.ny.gov r6db-kkzj), weekday 7 a.m.-7 p.m., by route and month
  data/summary/days.json, data/route-history/*.json, data/spotlight/other-lanes.json (this project)

Rules
- Only weekdays the tracker marks as ordinary weekdays (no holidays, no school-closed days).
- A period's speed is the mean of its days' speeds (each day: 7 a.m. to 7 p.m., each hour equal).
- A period needs at least MIN_DAYS days; weekly points need at least 3.
- "Latest" is the last 20 usable weekdays.
- 90% ranges: 500 resamples of the days in each period (day-to-day noise only).
- Bus speeds swing with the seasons (faster in July and August, when schools are out), so every change is set
  against two yardsticks, both over the same weeks:
  1. Usual swing: the same street's change between the same weeks in 2023, 2024 and 2025, from MTA segment
     speeds (seasonal.py). Each period's months are weighted by how many of its weekdays fall in each month.
  2. Untouched streets: the change, over the same days and measured the same way, on every corridor in this
     list where nothing was built, opened or under construction during either period (corridors of at least
     MIN_MILES_UNTOUCHED miles).
- Reading: "faster than normal swings" when the low end of the street's 90% range is above every yardstick
  value (each of the three earlier years and each untouched street); "slower" when the high end is below
  every one; otherwise "within normal swings".
usage: LANES_WORK=<folder> python3 build_hub.py ../../data/spotlight/lanes.json
"""
import csv, collections, datetime as dt, glob, json, math, os, random, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)
PROJECT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'lanes.json')
MIN_DAYS = 8
MIN_MILES_UNTOUCHED = 0.4   # shorter corridors get too few readings a day to anchor a comparison
LATEST_N = 20
GROUP = {'Bronx': 'Bx', 'Manhattan': 'M', 'Brooklyn': 'B', 'Queens': 'Q', 'Staten Island': 'S'}
R = lambda v, n=2: None if v is None else round(v, n)

P = json.load(open(os.path.join(HERE, 'projects.json')))
COR = json.load(open(os.path.join(WORK, 'corridors.json')))
days = {d['date']: d for d in json.load(open(os.path.join(PROJECT, 'data/summary/days.json')))['days']}
ok_day = lambda d: days.get(d, {}).get('dayType') == 'weekday'

daily = collections.defaultdict(dict)   # (corridor, dir) -> {date: mph}
for r in csv.DictReader(open(os.path.join(WORK, 'corridor_daily.csv'))):
    if ok_day(r['date']):
        daily[(r['project'], r['dir'])][r['date']] = float(r['mph'])
all_dates = sorted({d for v in daily.values() for d in v})
ALL_OK = [d for d in days if ok_day(d)]
LAST = all_dates[-1]


def compass(line, fwd=True):
    (lo1, la1), (lo2, la2) = line[0], line[-1]
    dx, dy = (lo2 - lo1) * 84000, (la2 - la1) * 111000
    if not fwd:
        dx, dy = -dx, -dy
    return ('Eastbound' if dx > 0 else 'Westbound') if abs(dx) > abs(dy) else ('Northbound' if dy > 0 else 'Southbound')


def window(v, a, b):
    return sorted(d for d in v if a <= d <= (b or LAST))


def mean_of(v, ds):
    return statistics.mean(v[d] for d in ds) if ds else None


def boot(v, a, b, n=500):
    """90% range of the change in mph and in percent."""
    rnd = random.Random(7)
    d, p = [], []
    for _ in range(n):
        x = statistics.mean(v[rnd.choice(a)] for _ in a)
        y = statistics.mean(v[rnd.choice(b)] for _ in b)
        d.append(y - x)
        p.append((y / x - 1) * 100)
    d.sort(); p.sort()
    lo, hi = int(0.05 * n), int(0.95 * n)
    return [R(d[lo]), R(d[hi])], [R(p[lo], 1), R(p[hi], 1)]


# ── usual seasonal swing, from MTA segment speeds (seasonal.py) ──
MTA = json.load(open(os.path.join(WORK, 'mta_monthly.json'))) if os.path.exists(os.path.join(WORK, 'mta_monthly.json')) else {}
YEARS = (2023, 2024, 2025)


def month_weights(ds):
    w = collections.Counter(int(d[5:7]) for d in ds)
    return w


def wmean(months, w, year):
    vals = [(months.get(f'{year}-{m:02d}'), n) for m, n in w.items()]
    if any(v is None for v, _ in vals):
        return None
    return sum(v * n for v, n in vals) / sum(n for _, n in vals)


def seasonal(key, a, b):
    m = MTA.get(key)
    if not m:
        return None
    wa, wb = month_weights(a), month_weights(b)
    yrs = {}
    for y in YEARS:
        x, z = wmean(m['months'], wa, y), wmean(m['months'], wb, y)
        if x and z:
            yrs[y] = R((z / x - 1) * 100, 1)
    if len(yrs) < 2:
        return None
    out = {'years': yrs, 'mean': R(statistics.mean(yrs.values()), 1), 'min': min(yrs.values()), 'max': max(yrs.values()),
           'segments': m['segments'], 'ends': m['ends'], 'segMiles': m['segMiles'], 'share': m['share']}
    # the MTA's own 2026 reading, for whole months inside each period (MTA data runs a month or two behind)
    def full(ds, mo):   # at least 80% of the month's usable weekdays fall inside the period
        md = [d for d in ALL_OK if d.startswith(f'2026-{mo:02d}')]
        return sum(1 for d in md if ds[0] <= d <= ds[-1]) >= 0.8 * len(md)
    ma = sorted({int(d[5:7]) for d in a if full(a, int(d[5:7])) and f'2026-{d[5:7]}' in m['months']})
    mb = sorted({int(d[5:7]) for d in b if full(b, int(d[5:7])) and f'2026-{d[5:7]}' in m['months']})
    if ma and mb:
        f = lambda y, ms: statistics.mean(m['months'][f'{y}-{mo:02d}'] for mo in ms)
        try:
            out['mta2026'] = {'before': ma, 'after': mb, 'pct': R((f(2026, mb) / f(2026, ma) - 1) * 100, 1),
                              'prior': {y: R((f(y, mb) / f(y, ma) - 1) * 100, 1) for y in YEARS}}
        except KeyError:
            pass
    return out


# ── untouched streets: corridors where nothing was built, opened or under way during a comparison ──
def end_of(d):
    return d + '-31' if d and len(d) == 7 else d


def touched(p, start, end):
    d = p.get('dates', {})
    c, o = d.get('construction'), end_of(d.get('opened'))
    if c and c <= end and (not o or o >= start):
        return True
    if o and start <= o <= end:
        return True
    return p['status'] == 'building' and not c


def untouched(pid, a, b):
    out = []
    for p in P['projects']:
        if p['id'] == pid or touched(p, a[0], b[-1]):
            continue
        for c in p.get('corridors', []):
            cid = f"{p['id']}-{c['key']}"
            if COR[cid]['miles'] < MIN_MILES_UNTOUCHED:
                continue
            for d in (['fwd'] if c.get('oneWay') else ['fwd', 'back']):
                v = daily.get((cid, d), {})
                x, y = [v[k] for k in a if k in v], [v[k] for k in b if k in v]
                if len(x) >= MIN_DAYS and len(y) >= MIN_DAYS:
                    out.append({'name': p['name'], 'pct': R((statistics.mean(y) / statistics.mean(x) - 1) * 100, 1)})
    if len(out) < 5:
        return None
    vals = [o['pct'] for o in out]
    return {'n': len(out), 'streets': len({o['name'] for o in out}), 'median': R(statistics.median(vals), 1),
            'min': min(vals), 'max': max(vals), 'list': out}


def reading(ci, *yardsticks):
    vals = [x for ys in yardsticks if ys for x in ys]
    if not vals:
        return None
    if ci[0] > max(vals):
        return 'faster'
    if ci[1] < min(vals):
        return 'slower'
    return 'within'


def weekly(v):
    wk = collections.defaultdict(list)
    for d, x in v.items():
        day = dt.date.fromisoformat(d)
        wk[(day - dt.timedelta(days=day.weekday())).isoformat()].append(x)
    return [{'d': k, 'v': R(statistics.mean(x)), 'n': len(x)} for k, x in sorted(wk.items()) if len(x) >= 3]


def compare(v, a_win, b_win, pid, key):
    a = window(v, *a_win)
    b = window(v, *b_win) if b_win else sorted(v)[-LATEST_N:]
    if len(a) < MIN_DAYS or len(b) < MIN_DAYS:
        return None
    x, y = mean_of(v, a), mean_of(v, b)
    pct = (y / x - 1) * 100
    ci, cip = boot(v, a, b)
    se = seasonal(key, a, b)
    un = untouched(pid, a, b)
    out = {'before': R(x), 'after': R(y), 'change': R(y - x), 'pct': R(pct, 1), 'ci90': ci, 'ci90pct': cip,
           'beforeDays': len(a), 'afterDays': len(b), 'beforeRange': [a[0], a[-1]], 'afterRange': [b[0], b[-1]],
           'seasonal': se, 'untouched': un,
           'beyondUsual': R(pct - se['mean'], 1) if se else None,
           'beyondUntouched': R(pct - un['median'], 1) if un else None,
           'reading': reading(cip, list(se['years'].values()) if se else None, [o['pct'] for o in un['list']] if un else None)}
    if se:   # where the street would be had it followed its usual seasonal pattern from the before period
        base = {yy: wmean(MTA[key]['months'], month_weights(a), yy) for yy in se['years']}
        path = []
        start = (dt.date.fromisoformat(a[0]) - dt.timedelta(days=6)).isoformat()
        for w in weekly(v):
            if w['d'] < start:
                continue
            mo = int((dt.date.fromisoformat(w['d']) + dt.timedelta(days=2)).isoformat()[5:7])
            r = [MTA[key]['months'].get(f'{yy}-{mo:02d}') for yy in base]
            if all(r):
                path.append({'d': w['d'], 'v': R(x * statistics.mean(q / base[yy] for q, yy in zip(r, base)))})
        out['usualPath'] = path
    return out


projects = []
for p in P['projects']:
    out = {k: p[k] for k in p if k not in ('corridors', 'measure')}
    m = p.get('measure', {})
    series = []
    for c in p.get('corridors', []):
        cid = f"{p['id']}-{c['key']}"
        line = COR[cid]['line']
        dirs = ['fwd'] if c.get('oneWay') else ['fwd', 'back']
        for d in dirs:
            v = daily.get((cid, d), {})
            span = c['label'].split(',')[0]
            if d == 'back' and ' to ' in span:   # "A to B" read the other way
                span = ' to '.join(reversed(span.split(' to ', 1)))
            label = c['label'] if c.get('oneWay') else f"{compass(line, d == 'fwd')}, {span}"
            s = {'corridor': cid, 'dir': d, 'label': label, 'miles': COR[cid]['miles'], 'days': len(v),
                 'weekly': weekly(v)}
            latest = sorted(v)[-LATEST_N:]
            s['latest'] = {'mph': R(mean_of(v, latest)), 'days': len(latest),
                           'range': [latest[0], latest[-1]] if latest else None} if len(latest) >= MIN_DAYS else None
            if m.get('before'):
                s['compare'] = compare(v, m['before'], m.get('after'), p['id'], f'{cid}|{d}')
            series.append(s)
    out['series'] = series
    out['compareLabel'] = m.get('label')
    out['compareKind'] = m.get('kind')
    if m.get('before'):
        out['window'] = {'before': m['before'], 'after': m.get('after')}
    ok = [s['compare'] for s in series if s.get('compare')]
    if ok:
        out['summary'] = {'pct': R(statistics.mean(c['pct'] for c in ok), 1), 'dirs': len(ok),
                          'readings': sorted({c['reading'] for c in ok if c['reading']})}
    lat = [s['latest']['mph'] for s in series if s.get('latest')]
    if lat:
        out['nowMph'] = R(statistics.mean(lat))
    projects.append(out)
    print(f"{p['id']:10} {p['status']:9}", ' | '.join(
        f"{s['label'][:28]}: now {s['latest']['mph'] if s.get('latest') else '-'}"
        + (f", {s['compare']['before']}->{s['compare']['after']} ({s['compare']['pct']:+}% {s['compare']['ci90pct']}; usual {s['compare']['seasonal']['years'] if s['compare']['seasonal'] else '-'}; untouched {(s['compare']['untouched'] or {}).get('median')} [{(s['compare']['untouched'] or {}).get('min')},{(s['compare']['untouched'] or {}).get('max')}] n={(s['compare']['untouched'] or {}).get('n')}; {s['compare']['reading']}; mta26 {(s['compare']['seasonal'] or {}).get('mta2026')})" if s.get('compare') else '')
        for s in series))

# ── the network as a whole: MTA weekday speeds, 7 a.m. to 7 p.m., local, limited and Select Bus routes ──
raw = json.load(open(os.path.join(WORK, 'mta/routes_monthly_raw.json')))
net = collections.defaultdict(lambda: [0.0, 0.0])
for r in raw:
    if r['route_type'] in ('Local', 'Limited', 'SBS'):
        a = net[r['month'][:7]]
        a[0] += float(r['mi'])
        a[1] += float(r['hrs'])
months = sorted(net)
network = []
for mo in months:
    v = net[mo][0] / net[mo][1]
    prev = f'{int(mo[:4]) - 1}{mo[4:]}'
    yoy = (v / (net[prev][0] / net[prev][1]) - 1) * 100 if prev in net else None
    network.append({'m': mo, 'mph': R(v, 3), 'yoy': R(yoy, 1)})
print('network', network[-4:])

other = json.load(open(os.path.join(PROJECT, 'data/spotlight/other-lanes.json')))

json.dump({'built': dt.date.today().isoformat(), 'asOf': P['asOf'], 'lastDay': LAST, 'firstDay': all_dates[0],
           'projects': projects, 'policies': P.get('policies', []), 'plan': P.get('plan'),
           'network': network, 'earlier': other['projects'], 'earlierCopy': other.get('copy')},
          open(OUT, 'w'), separators=(',', ':'))
print('wrote', OUT)
