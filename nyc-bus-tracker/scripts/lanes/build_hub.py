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
- Background: median change, over the same two periods, of every other local, limited and Select Bus route in
  the same borough in the tracker (whole-day speed from data/route-history). "Net" = corridor change minus that.
- 90% ranges: 500 resamples of the days in each period.
usage: LANES_WORK=<folder> python3 build_hub.py ../../data/spotlight/lanes.json
"""
import csv, collections, datetime as dt, glob, json, math, os, random, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)
PROJECT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'lanes.json')
MIN_DAYS = 8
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
    rnd = random.Random(7)
    out = sorted(statistics.mean(v[rnd.choice(b)] for _ in b) - statistics.mean(v[rnd.choice(a)] for _ in a) for _ in range(n))
    return [R(out[int(0.05 * n)]), R(out[int(0.95 * n)])]


# ── background change by borough, from the tracker's route histories ──
HIST = {}
for f in glob.glob(os.path.join(PROJECT, 'data/route-history/*.json')):
    d = json.load(open(f))
    if d.get('kind') in ('local', 'limited', 'sbs') and d.get('group'):
        fi = d['dailyFields']
        HIST[d['route']] = (d['group'], {r[fi.index('date')]: r[fi.index('all')] for r in d['daily'] if r[fi.index('all')]})


def background(borough, exclude, a_days, b_days):
    ch = []
    for route, (g, v) in HIST.items():
        if g != GROUP[borough] or route in exclude:
            continue
        a = [v[x] for x in a_days if x in v]
        b = [v[x] for x in b_days if x in v]
        if len(a) >= 0.8 * len(a_days) and len(b) >= 0.8 * len(b_days):
            ch.append((statistics.mean(b) / statistics.mean(a) - 1) * 100)
    return {'n': len(ch), 'median': R(statistics.median(ch), 1)} if len(ch) >= 5 else None


def weekly(v):
    wk = collections.defaultdict(list)
    for d, x in v.items():
        day = dt.date.fromisoformat(d)
        wk[(day - dt.timedelta(days=day.weekday())).isoformat()].append(x)
    return [{'d': k, 'v': R(statistics.mean(x)), 'n': len(x)} for k, x in sorted(wk.items()) if len(x) >= 3]


def compare(v, a_win, b_win, borough, routes):
    a = window(v, *a_win)
    b = window(v, *b_win) if b_win else sorted(v)[-LATEST_N:]
    if len(a) < MIN_DAYS or len(b) < MIN_DAYS:
        return None
    x, y = mean_of(v, a), mean_of(v, b)
    bg = background(borough, set(routes), a, b)
    pct = (y / x - 1) * 100
    return {'before': R(x), 'after': R(y), 'change': R(y - x), 'pct': R(pct, 1), 'ci90': boot(v, a, b),
            'beforeDays': len(a), 'afterDays': len(b), 'beforeRange': [a[0], a[-1]], 'afterRange': [b[0], b[-1]],
            'background': bg, 'net': R(pct - bg['median'], 1) if bg else None}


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
                s['compare'] = compare(v, m['before'], m.get('after'), p['borough'], p['routes'])
            series.append(s)
    out['series'] = series
    out['compareLabel'] = m.get('label')
    if m.get('before'):
        out['window'] = {'before': m['before'], 'after': m.get('after')}
    ok = [s['compare'] for s in series if s.get('compare')]
    if ok:
        out['summary'] = {'pct': R(statistics.mean(c['pct'] for c in ok), 1),
                          'net': R(statistics.mean(c['net'] for c in ok if c['net'] is not None), 1) if all(c['net'] is not None for c in ok) else None,
                          'dirs': len(ok)}
    lat = [s['latest']['mph'] for s in series if s.get('latest')]
    if lat:
        out['nowMph'] = R(statistics.mean(lat))
    projects.append(out)
    print(f"{p['id']:10} {p['status']:9}", ' | '.join(
        f"{s['label'][:28]}: now {s['latest']['mph'] if s.get('latest') else '-'}"
        + (f", {s['compare']['before']}->{s['compare']['after']} ({s['compare']['pct']:+}%, bg {s['compare']['background']['median'] if s['compare']['background'] else '-'}%)" if s.get('compare') else '')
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
