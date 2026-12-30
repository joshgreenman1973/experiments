#!/usr/bin/env python3
"""Build nyc.json: New York City's top five names by year, 2011 to 2026.

2011-2020: NYC Open Data 25th-nujf (counts by mother's ethnicity, summed here).
2021-2026: ranked lists in the Health Department's annual releases (typed in below).
Usage: python3 build_nyc.py [saved.json]   (fetches the dataset if no file is given)
"""
import collections, json, sys, urllib.request
SRC = 'https://data.cityofnewyork.us/resource/25th-nujf.json?$limit=100000'
R = 'https://www.nyc.gov/site/doh/about/press/'
RELEASES = {
  2021: (R + 'pr2022/health-department-announces-top-baby-names-in-nyc.page', 'Emma Olivia Mia Sophia Leah', 'Liam Noah Ethan Lucas Jacob'),
  2022: (R + 'pr2023/health-department-announces-top-baby-names-2023.page', 'Emma Mia Olivia Sophia Leah', 'Liam Noah Ethan Lucas David'),
  2023: (R + 'pr2024/health-department-announces-top-baby-names-in-new-york-city-2024.page', 'Emma Mia Sophia Olivia Isabella', 'Liam Noah David Lucas Jacob'),
  2024: (R + 'pr2025/mia-noah-top-list-most-popular-baby-names-in-nyc.page', 'Mia Emma Sophia Leah Isabella', 'Noah Liam Ethan David Lucas'),
  2025: (R + 'pr2026/leah-noah-lead-names-of-2026-newest-new-yorkers.page', 'Mia Emma Leah Sophia Olivia', 'Noah Liam Ethan David Jacob'),
  2026: (R + 'pr2026/leah-noah-lead-names-of-2026-newest-new-yorkers.page', 'Leah Mia Emma Esther Sophia', 'Noah Liam David Jacob James'),
}
COUNTS = {  # from the Dec. 30, 2026, release
  2025: {'girls': [376, 350, 345, 295, 290], 'boys': [695, 678, 374, 372, 344]},
  2026: {'girls': [321, 318, 292, 283, 277], 'boys': [592, 537, 298, 289, 283]},
}
rows = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else urllib.request.urlopen(SRC))
if len(rows) < 20000: sys.exit('Only %d rows: dataset looks incomplete' % len(rows))
cell = {}  # the 2011-2014 rows are repeated in the file, some under a shortened ethnicity label
for r in rows:
    k = (int(r['brth_yr']), r['gndr'], r['ethcty'][:5], r['nm'].strip().title())
    cell[k] = max(cell.get(k, 0), int(r['cnt']))
tot = collections.defaultdict(collections.Counter)
for (y, g, _, n), c in cell.items(): tot[y, g][n] += c
def top(y, g): return sorted(tot[y, g].items(), key=lambda t: (-t[1], t[0]))
out = {'years': list(range(2011, 2027)), 'girls': [], 'boys': [], 'counts': COUNTS, 'releases': {y: v[0] for y, v in RELEASES.items()}}
for y in out['years']:
    for i, (sx, g) in enumerate((('girls', 'FEMALE'), ('boys', 'MALE'))):
        if y in RELEASES: out[sx].append(RELEASES[y][i + 1].split())
        else: out[sx].append([n for n, _ in top(y, g)[:5]])
        assert len(out[sx][-1]) == 5, (y, sx)
for i, g in ((1, 'FEMALE'), (2, 'MALE')):  # check: the summed 2021 file against the 2021 release
    print('2021 check', [n for n, _ in top(2021, g)[:5]], RELEASES[2021][i].split())
for y in range(2011, 2021):  # where fifth and sixth place, or neighbours in the top five, are within 10 babies
    for g in ('FEMALE', 'MALE'):
        t = top(y, g)[:6]; close = [f'{a[0]} {a[1]}/{b[0]} {b[1]}' for a, b in zip(t, t[1:]) if a[1] - b[1] < 10]
        if close: print(y, g, close)
json.dump(out, open('nyc.json', 'w'), separators=(',', ':'))
