#!/usr/bin/env python3
"""Build data/spotlight/e116.json for the 116th Street spotlight page (e116.html).

Inputs, all in the working folder ($E116_WORK, default this folder):
  corridor_pairs.csv        corridor.py (tracker GPS, 116th Street stretches)
  days.json                 copy of data/summary/days.json (holidays, school-closed weekdays)
  mta/M116.csv              mta_seg.py M116 (MTA Bus Route Segment Speeds, weekdays)
  mta/manhattan_routes.json mta_routes.py (MTA monthly speed of every Manhattan local route)
And from this project: data/ridership/routes-monthly.json (MTA rider estimates by route).
Every figure on the page comes out of this file; print() lines echo the key ones.

usage: E116_WORK=<folder> python3 build_e116.py <output json>
"""
import csv, collections, json, math, os, random, statistics, sys
from datetime import date
from corridor import STRETCH, CUT_S, CUTS

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('E116_WORK', HERE)
PROJECT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'e116.json')
W = lambda p: os.path.join(WORK, p)

rows = list(csv.DictReader(open(W('corridor_pairs.csv'))))
days = {d['date']: d for d in json.load(open(W('days.json')))['days']}
HRS = list(range(7, 19))
MPH = 2.23694
R = lambda v, n=2: None if v is None else round(v, n)

# M116 only from here on (the other routes get their own table below)
cube = collections.defaultdict(lambda: [0.0, 0.0])
for r in rows:
    if r['route'] == 'M116':
        k = (r['date'], int(r['hour']), r['dir'], int(r['stretch']))
        cube[k][0] += float(r['m']); cube[k][1] += float(r['s'])

# days with at least 10 of the 12 daytime hours caught on 116th
cov = collections.defaultdict(set)
for (d, hr, _, _) in cube:
    if hr in HRS:
        cov[d].add(hr)
good = sorted(d for d in cov if days.get(d, {}).get('dayType') == 'weekday' and len(cov[d]) >= 10)

EAST = {'E': [2, 3, 4], 'W': [2, 3, 4, 5]}    # Fifth Av to First Av eastbound (buses turn up First), to Pleasant westbound
WEST = {'E': [0, 1], 'W': [0, 1]}             # Manhattan Av to Fifth Av
ALL = {'E': [0, 1, 2, 3, 4], 'W': [0, 1, 2, 3, 4, 5]}
miles = [round((CUT_S[k + 1] - CUT_S[k]) / 1609.34, 2) for k in range(len(STRETCH))]

# The archive caught too few hours of most days before July, so the before period is the summer.
PERIODS = [
    ('summer', '2026-07-01', '2026-08-28', 'Summer, before construction'),
    ('fall', '2026-09-14', '2026-10-30', 'Construction, Sept. 14 to Oct. 30'),
    ('latest', '2026-11-02', max(good), 'Latest four weeks'),
]
pdays = {k: [d for d in good if a <= d <= b] for k, a, b, _ in PERIODS}
for k, a, b, _ in PERIODS:
    print(f'{k:7} {a}..{b}: {len(pdays[k])} weekdays')


def hour_equal(dates, d, ks, min_hours=10, hours=HRS):
    """Average the daytime hours equally (by time per mile), so a period that caught
    more rush hours than another still compares fairly."""
    h = collections.defaultdict(lambda: [0.0, 0.0])
    for dd in dates:
        for hr in hours:
            for k in ks:
                c = cube.get((dd, hr, d, k))
                if c:
                    h[hr][0] += c[0]; h[hr][1] += c[1]
    sp = [h[x][0] / h[x][1] * MPH for x in hours if h[x][1] > 60 and h[x][0] > 0]
    if len(sp) < min_hours:
        return None
    return len(sp) / sum(1 / s for s in sp)


def boot(d, ks, a_days, b_days, n=500):
    rnd = random.Random(7)
    out = []
    for _ in range(n):
        b = hour_equal([rnd.choice(a_days) for _ in a_days], d, ks)
        a = hour_equal([rnd.choice(b_days) for _ in b_days], d, ks)
        if a and b:
            out.append(a - b)
    out.sort()
    return [round(out[int(0.05 * len(out))], 2), round(out[int(0.95 * len(out))], 2)]


def block(d, ks):
    x = {k: R(hour_equal(pdays[k], d, ks)) for k, *_ in PERIODS}
    x['change'] = R(x['latest'] - x['summer']) if x['latest'] and x['summer'] else None
    x['pct'] = R((x['latest'] / x['summer'] - 1) * 100, 1) if x['latest'] and x['summer'] else None
    x['ci90'] = boot(d, ks, pdays['summer'], pdays['latest'])
    return x


# ── stretch table ──
stretches = []
for k, name in enumerate(STRETCH):
    item = {'name': name, 'from': CUTS[k][0], 'to': CUTS[k + 1][0], 'miles': miles[k], 'half': 'west' if k < 2 else 'east'}
    for d in 'EW':
        item[d] = None if (d == 'E' and k == 5) else block(d, [k])
    stretches.append(item)
    print(f"{name:30} E {item['E'] and [item['E'][p] for p, *_ in PERIODS]}  W {[item['W'][p] for p, *_ in PERIODS]}")

groups = {}
for key, ks in (('west', WEST), ('east', EAST), ('all', ALL)):
    groups[key] = {'milesE': round(sum(miles[k] for k in ks['E']), 2), 'milesW': round(sum(miles[k] for k in ks['W']), 2)}
    for d in 'EW':
        groups[key][d] = block(d, ks[d])
    print(key, {d: groups[key][d] for d in 'EW'})

# whole run along 116th, minutes
trip = {}
for d in 'EW':
    trip[d] = {}
    for p, *_ in PERIODS:
        mins = sum(miles[k] / hour_equal(pdays[p], d, [k]) * 60 for k in ALL[d])
        trip[d][p] = round(mins, 1)
print('minutes on 116th', trip)

# slowest stretch and how often it is under 4 mph, hour by hour, before construction
before = pdays['summer']
hourly = {}
HOURS_ALL = list(range(6, 23))
for d in 'EW':
    hourly[d] = {}
    for label, dd in (('before', before), ('latest', pdays['latest'])):
        hourly[d][label] = {}
        for hr in HOURS_ALL:
            v = hour_equal(dd, d, EAST[d], 1, [hr])
            if v:
                hourly[d][label][hr] = R(v)
under4 = {d: [hr for hr in HRS if hourly[d]['before'].get(hr, 99) < 4] for d in 'EW'}
print('east 116th hours under 4 mph before construction', under4)

# weekly series: weeks with at least 3 qualifying weekdays
wk = collections.defaultdict(list)
for d in good:
    y, w, _ = date.fromisoformat(d).isocalendar()
    wk[(y, w)].append(d)
weekly = []
for (y, w), dd in sorted(wk.items()):
    if len(dd) < 3:
        continue
    mon = date.fromisocalendar(y, w, 1).isoformat()
    rec = {'d': mon, 'n': len(dd)}
    for g, ks in (('east', EAST), ('west', WEST)):
        for d in 'EW':
            rec[f'{g}{d}'] = R(hour_equal(dd, d, ks[d], 9))
    weekly.append(rec)

# ── background: every other Manhattan local route in the tracker, same weekdays ──
def route_change(f):
    d = json.load(open(f))
    if d.get('group') != 'M' or d.get('kind') not in ('local', 'limited', 'sbs') or d['route'] in TOUCH:
        return None
    fi = d['dailyFields']
    v = {r[fi.index('date')]: r[fi.index('all')] for r in d['daily']}
    a = [v[x] for x in pdays['summer'] if v.get(x)]
    b = [v[x] for x in pdays['latest'] if v.get(x)]
    if len(a) < 0.8 * len(pdays['summer']) or len(b) < 0.8 * len(pdays['latest']):
        return None
    return (statistics.mean(b) / statistics.mean(a) - 1) * 100


import glob
TOUCH = {'M116', 'M3', 'M7', 'M102'}
rc = [c for c in (route_change(f) for f in glob.glob(os.path.join(PROJECT, 'data/route-history/*.json'))) if c is not None]
trk_ctrl = {'n': len(rc), 'median': R(statistics.median(rc), 1),
            'p25': R(statistics.quantiles(rc, n=4)[0], 1), 'p75': R(statistics.quantiles(rc, n=4)[2], 1)}
print('other Manhattan routes in the tracker, summer -> latest, % (whole day, 6 a.m. to 11 p.m.)', trk_ctrl)

# ── MTA segment speeds, M116 on 116th ──
def nm(s):
    return (s.replace('FRED DOUGLASS BL', 'FREDERICK DOUGLASS BLVD').replace('MALCOLM X BL', 'MALCOLM X BLVD')
             .replace('BLVDVD', 'BLVD'))


SEG = {
    ('E', 'W 116 ST/FREDERICK DOUGLASS BLVD', 'W 116 ST/MALCOLM X BLVD'): ('west', 'Frederick Douglass Blvd to Malcolm X Blvd'),
    ('E', 'W 116 ST/MALCOLM X BLVD', 'E 116 ST/MADISON AV'): ('west', 'Malcolm X Blvd to Madison Av'),
    ('E', 'E 116 ST/MADISON AV', '1 AV/E 116 ST'): ('east', 'Madison Av to First Av'),
    ('W', 'E 116 ST/PLEASANT AV', 'E 116 ST/MADISON AV'): ('east', 'Pleasant Av to Madison Av'),
    ('W', 'E 116 ST/MADISON AV', 'W 116 ST/MALCOLM X BLVD'): ('west', 'Madison Av to Malcolm X Blvd'),
    ('W', 'W 116 ST/MALCOLM X BLVD', 'W 116 ST/FREDERICK DOUGLASS BLVD'): ('west', 'Malcolm X Blvd to Frederick Douglass Blvd'),
}
segm = collections.defaultdict(lambda: [0.0, 0.0])
seglen = collections.defaultdict(set)
mta_hour = collections.defaultdict(lambda: [0.0, 0.0])
for r in csv.DictReader(open(W('mta/M116.csv'))):
    key = (r['direction'], nm(r['timepoint_stop_name']), nm(r['next_timepoint_stop_name']))
    if key not in SEG:
        continue
    try:
        dm, tt, n = float(r['road_distance']), float(r['average_travel_time']), float(r['bus_trip_count'])
    except ValueError:
        continue
    if tt <= 0 or n <= 0:
        continue
    ym = f"{int(r['year'])}-{int(r['month']):02d}"
    h = int(r['hour_of_day'])
    if h in HRS:
        segm[(key, ym)][0] += dm * n; segm[(key, ym)][1] += tt * n / 60
        seglen[key].add(round(dm, 2))
    if key == ('E', 'E 116 ST/MADISON AV', '1 AV/E 116 ST') and '2025-09' <= ym <= '2026-06':
        mta_hour[h][0] += dm * n; mta_hour[h][1] += tt * n / 60
print('MTA segment lengths', {SEG[k][1]: sorted(v) for k, v in seglen.items()})
months = sorted({ym for (_, ym) in segm if ym >= '2024-09'})


def mta_speed(keys, ms):
    a = [sum(segm[(k, m)][0] for k in keys for m in ms), sum(segm[(k, m)][1] for k in keys for m in ms)]
    return a[0] / a[1] if a[1] else None


mta_series = {}
for half in ('east', 'west'):
    for d in 'EW':
        keys = [k for k, v in SEG.items() if k[0] == d and v[0] == half]
        mta_series[f'{half}{d}'] = [{'m': m, 'v': R(mta_speed(keys, [m]))} for m in months]
A, B = ['2025-09', '2025-10'], ['2026-09', '2026-10']
yoy = []
for k, (half, label) in SEG.items():
    a, b = mta_speed([k], A), mta_speed([k], B)
    yoy.append({'dir': k[0], 'half': half, 'segment': label, 'miles': sorted(seglen[k])[-1], 'before': R(a), 'after': R(b), 'pct': R((b / a - 1) * 100, 1)})
    print('MTA yoy', k[0], label, R(a), '->', R(b))
yoy_half = {}
for half in ('east', 'west'):
    for d in 'EW':
        keys = [k for k, v in SEG.items() if k[0] == d and v[0] == half]
        a, b = mta_speed(keys, A), mta_speed(keys, B)
        yoy_half[f'{half}{d}'] = {'before': R(a), 'after': R(b), 'pct': R((b / a - 1) * 100, 1)}
print('MTA yoy by half', yoy_half)
mta_hour_east = {h: R(v[0] / v[1]) for h, v in sorted(mta_hour.items()) if v[1] and 6 <= h <= 22}

routes_mta = json.load(open(W('mta/manhattan_routes.json')))


def ch(rt):
    v = routes_mta[rt]
    if not all(m in v for m in A + B):
        return None
    return ((v[B[0]] + v[B[1]]) / (v[A[0]] + v[A[1]]) - 1) * 100


others = [ch(r) for r in routes_mta if r not in TOUCH and ch(r) is not None]
ctrl = {'n': len(others), 'median': R(statistics.median(others), 1),
        'p25': R(statistics.quantiles(others, n=4)[0], 1), 'p75': R(statistics.quantiles(others, n=4)[2], 1),
        'm116': R(ch('M116'), 1)}
print('other Manhattan local routes, Sept-Oct 2025 -> 2026', ctrl)
last_m = max(m for m in routes_mta['M116'])
rank = sorted((v[last_m], r) for r, v in routes_mta.items() if last_m in v)
m116_rank = {'month': last_m, 'rank': [r for _, r in rank].index('M116') + 1, 'of': len(rank),
             'mph': routes_mta['M116'][last_m], 'slowest': [{'route': r, 'mph': round(v, 2)} for v, r in rank[:5]]}
print('M116 MTA rank', m116_rank)

# ── the release's 10 routes: riders and how much of 116th they use ──
rid = json.load(open(os.path.join(PROJECT, 'data/ridership/routes-monthly.json')))
RM = rid['months']
ROUTES10 = ['M116', 'M3', 'M7', 'M102', 'BXM1', 'BXM6', 'BXM7', 'BXM8', 'BXM9', 'BXM11']
use_days = [d for d in good if '2026-10-01' <= d <= '2026-11-25']
use = collections.defaultdict(lambda: collections.defaultdict(float))
for r in rows:
    if r['date'] in use_days and 6 <= int(r['hour']) <= 22:
        use[r['route']][(r['dir'], int(r['stretch']))] += float(r['m'])
rid_month = '2026-10' if '2026-10' in RM else RM[-1]
ri = RM.index(rid_month)
routes = []
for rt in ROUTES10:
    x = rid['routes'].get(rt, {})
    flagged = rid_month in (x.get('flags') or [])
    u = use.get(rt, {})
    used = sorted({k for (d, k), m in u.items() if m / 1609.34 / len(use_days) >= 0.3})
    span = f'{CUTS[used[0]][0]} to {CUTS[used[-1] + 1][0]}' if used else None
    dirs = sorted({d for (d, k), m in u.items() if m / 1609.34 / len(use_days) >= 0.3})
    routes.append({
        'route': rt.replace('BXM', 'BxM'),
        'riders': x.get('wdAvg', [None] * len(RM))[ri],
        'ridersFlagged': flagged,
        'milesPerWeekdayOn116': round(sum(u.values()) / 1609.34 / len(use_days), 1),
        'span': span,
        'dirs': dirs,
    })
total_riders = sum(r['riders'] or 0 for r in routes)
prior = '2025-10'
total_prior = sum((rid['routes'].get(rt, {}).get('wdAvg') or [0] * len(RM))[RM.index(prior)] or 0 for rt in ROUTES10)
bus_miles = sum(r['milesPerWeekdayOn116'] for r in routes)
print('routes', routes)
print('riders on the 10 routes', rid_month, total_riders, prior, total_prior, 'M116 share of bus-miles on 116th',
      round(routes[0]['milesPerWeekdayOn116'] / bus_miles * 100))

out = {
    'built': date.today().isoformat(),
    'complete': '2026-12-02',
    'groundbreaking': '2026-08-31',
    'trackerThrough': max(good),
    'periods': [{'key': k, 'start': a, 'end': b, 'label': lab, 'days': len(pdays[k])} for k, a, b, lab in PERIODS],
    'stretches': stretches,
    'groups': groups,
    'trip': trip,
    'trackerControl': trk_ctrl,
    'hourly': hourly,
    'under4': under4,
    'weekly': weekly,
    'mta': {'months': months, 'series': mta_series, 'yoy': yoy, 'yoyHalf': yoy_half, 'yoyMonths': [A, B], 'control': ctrl,
            'hourEastE': mta_hour_east, 'rank': m116_rank},
    'routes': routes,
    'ridersMonth': rid_month,
    'ridersTotal': total_riders,
    'ridersPriorMonth': prior,
    'ridersTotalPrior': total_prior,
    'routeDays': len(use_days),
    'm116SharePct': round(routes[0]['milesPerWeekdayOn116'] / bus_miles * 100),
    'riderClaims': [
        {'date': '2025-06', 'figure': '64,000+ daily bus passengers across 10 routes', 'source': 'Transportation Department presentation to Community Board 10',
         'url': 'https://www.nyc.gov/html/dot/downloads/pdf/116-st-morningside-ave-pleasant-ave-cb10-jun2025.pdf'},
        {'date': '2026-06', 'figure': '36,000+ daily bus passengers across 7 routes', 'source': 'Transportation Department presentation to Community Board 11',
         'url': 'https://www.nyc.gov/html/dot/downloads/pdf/116-st-morningside-ave-pleasant-ave-cb11-jun2026.pdf'},
        {'date': '2026-08-31', 'figure': 'more than 65,000 daily bus riders across 10 routes', 'source': 'Mayor&rsquo;s office, groundbreaking release',
         'url': 'https://www.nyc.gov/mayors-office/news/2026/08/fast-buses--mayor-mamdani-breaks-ground-on-116th-street-overhaul'},
        {'date': '2026-12-02', 'figure': 'more than 70,000 daily bus riders across 10 routes', 'source': 'Mayor&rsquo;s office, completion release', 'url': None},
    ],
}
json.dump(out, open(OUT, 'w'), indent=1)
print('wrote', OUT)
