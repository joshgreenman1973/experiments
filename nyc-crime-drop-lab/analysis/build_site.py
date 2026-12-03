"""Build index.html from site_template.html, the page data, the specification data and the results files.

Run from the project folder:  python3 analysis/build_site.py
Every number in the two results tables is read from analysis/results/*.json, and the figures
quoted in the page's prose are checked against the same files before the page is written.
"""
import json, math, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
main = json.loads(rd('analysis/results/main_results.json'))['results']
cdc = json.loads(rd('analysis/results/cdc_results.json'))
joint = json.loads(rd('analysis/results/joint_test.json'))

MINUS = '−'
pct = lambda x: (MINUS if x < 0 else '+') + f'{abs(x):.0f}%'
logpct = lambda t: (math.exp(t) - 1) * 100
def interval(v):
    lo, hi = logpct(v['ci_mean_inv'][0]), logpct(v['ci_mean_inv'][1])
    f = lambda x: '0%' if abs(x) < 0.5 else pct(x)
    return f'{f(lo)} to {f(hi)}', hi

CRIME = {'hom': 'Homicide', 'rob': 'Robbery', 'vio': 'Violent crime'}
METHOD = [('scm', 'Synthetic control'), ('dscm', 'Demeaned synthetic control'), ('sdid', 'Synthetic difference-in-differences')]

# ---- main estimates table -------------------------------------------------
rows, his, pcts, ranks = [], [], {1991: [], 1994: []}, []
for o in CRIME:
    for t in (1991, 1994):
        cells = []
        for m, _ in METHOD:
            v = main[f'250k|{o}|{t}|{m}']
            iv, hi = interval(v); his.append(hi); pcts[t].append(v['pct']); ranks.append(v['rank'])
            cells.append(f"<td>{pct(v['pct'])} <span>rank {v['rank']}; {iv}</span></td>")
        rows.append(f"<tr><td>{CRIME[o]}, from {t}</td>{''.join(cells)}</tr>")
main_table = ('<table class="h est"><thead><tr><th>Crime and start year</th>'
              + ''.join(f'<th>{n}</th>' for _, n in METHOD) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')

# ---- death-certificate table ----------------------------------------------
rows = []
for t in (1991, 1994):
    for m, n in METHOD:
        u, c = cdc[f'ucr_same_cities_1979|{t}|{m}'], cdc[f'cdc_main|{t}|{m}']
        rows.append(f"<tr><td>{n}, from {t}</td><td>{pct(u['pct'])} <span>({u['rank']})</span></td>"
                    f"<td>{pct(c['pct'])} <span>({c['rank']})</span></td><td>{interval(c)[0]}</td></tr>")
cdc_table = ('<table class="h est fit"><thead><tr><th>Estimator and start year</th><th>Police counts</th>'
             '<th>Death certificates</th><th>95% interval, death certificates</th></tr></thead><tbody>'
             + ''.join(rows) + '</tbody></table>')

# ---- death certificates by weapon and age (cdc_split.py, run_cdc_split.py) -----
spl = json.loads(rd('analysis/results/cdc_split_results.json'))
SPL = {'gun': 'With a gun', 'nongun': 'Without a gun', 'age15_24': 'Victims aged 15 to 24'}
rows = []
for c, lab in SPL.items():
    for t in (1991, 1994):
        cells = []
        for m, _ in METHOD:
            v = spl[f'{c}|{t}|{m}']
            cells.append(f"<td>{pct(v['pct'])} <span>rank {v['rank']}; {interval(v)[0]}</span></td>")
        rows.append(f"<tr><td>{lab}, from {t}</td>{''.join(cells)}</tr>")
split_table = ('<table class="h est"><thead><tr><th>Homicides and start year</th>'
               + ''.join(f'<th>{n}</th>' for _, n in METHOD) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')
SP = __import__('pandas').read_csv(os.path.join(ROOT, 'data/cdc/city_homicides_split_1979_2001.csv'))
nys = SP[SP.city == 'New York City'].set_index('year').sort_index()
split_js = json.dumps({'years': [int(y) for y in nys.index], 'gun': [int(x) for x in nys.gun], 'nongun': [int(x) for x in nys.nongun]})

# ---- checks on figures quoted in the prose --------------------------------
r0 = lambda x: int(math.floor(abs(x) + 0.5))
assert (r0(max(pcts[1991])), r0(min(pcts[1991]))) == (37, 49), pcts[1991]
assert (r0(max(pcts[1994])), r0(min(pcts[1994]))) == (30, 43), pcts[1994]
assert (min(ranks), max(ranks)) == (1, 4)
assert sum(h <= -0.5 for h in his) == 8 and len(his) == 18          # intervals that exclude zero
c_p = [cdc[f'cdc_main|{t}|{m}']['pct'] for t in (1991, 1994) for m, _ in METHOD]
u_p = [cdc[f'ucr_same_cities_1979|{t}|{m}']['pct'] for t in (1991, 1994) for m, _ in METHOD]
assert (r0(max(c_p)), r0(min(c_p))) == (38, 46) and (r0(max(u_p)), r0(min(u_p))) == (37, 49)
assert max(abs(a - b) for a, b in zip(c_p, u_p)) <= 4.5
assert {cdc[f'cdc_main|{t}|{m}']['rank'] for t in (1991, 1994) for m, _ in METHOD} <= {1, 2}
assert all(cdc[f'cdc_main|{t}|{m}']['n'] == 51 for t in (1991, 1994) for m, _ in METHOD)
for m, worst, nxt in (('scm', 4, 9), ('dscm', 4, 8), ('sdid', 2, 10)):
    j = joint[f'250k|{m}']
    assert j['nyc_worst_rank'] == worst and j['closest'][0][1] == nxt and abs(j['p_worst'] - 1 / 54) < 1e-3
r93 = {o: [main[f'250k|{o}|1991|{m}']['rank1993'] for m, _ in METHOD] for o in CRIME}
assert r93 == {'hom': [7, 5, 14], 'rob': [4, 4, 5], 'vio': [4, 8, 5]}, r93
assert [cdc[f'cdc_main|1991|{m}']['rank1993'] for m, _ in METHOD] == [10, 8, 14]
sd = {o: interval(main[f'250k|{o}|{t}|sdid'])[0] for o in CRIME for t in (1991,)}
D = json.loads(rd('data/crime_data_v2.json'))
ny = next(c for c in D['cities'] if c['n'] == 'New York City'); yi = D['years'].index
assert (ny['cdc'][yi(1990)], ny['hom'][yi(1990)], ny['cdc'][yi(1998)], ny['hom'][yi(1998)]) == (2167, 2245, 655, 633)
assert (ny['pop'][yi(1990)], ny['pop'][yi(1999)], ny['pop'][yi(2000)]) == (7322564, 7429263, 8008278)
assert len(D['cities']) == 58 and sum(c['pop'][yi(1990)] >= 250000 for c in D['cities']) == 54
ch = next(c for c in D['cities'] if c['n'] == 'Chicago')
assert [round(ch['vio'][yi(y)] / ch['pop'][yi(y)] * 1e5) for y in (1982, 1984)] == [877, 2011]
assert (ch['hom'][yi(1982)], ch['hom'][yi(1984)]) == (668, 741)

# 1994 start: 7 of 9 intervals reach zero; 1991: 6 of 9 exclude it
his94 = [interval(main[f'250k|{o}|1994|{m}'])[1] for o in CRIME for m, _ in METHOD]
his91 = [interval(main[f'250k|{o}|1991|{m}'])[1] for o in CRIME for m, _ in METHOD]
assert sum(h > -0.5 for h in his94) == 7 and sum(h <= -0.5 for h in his91) == 6, (his94, his91)
# peak-aligned placebo test and leave-two-out (analysis/peak_pairs.py)
pp = json.loads(rd('analysis/results/peak_pairs.json'))
pa = pp['peak_aligned'].values()
assert {v['rank'] for v in pa} <= {2, 3, 4} and min(v['rank'] for v in pa) == 2 and max(v['rank'] for v in pa) == 4
assert (min(r0(v['median_other_pct']) for v in pa), max(r0(v['median_other_pct']) for v in pa)) == (1, 12)
assert (min(r0(v['nyc_pct']) for v in pa), max(r0(v['nyc_pct']) for v in pa)) == (32, 38)
assert {t[0] for t in pp['peak_aligned']['hom|scm']['top'][:2]} == {'Houston', 'Dallas'}
lt = pp['leave_two_out']
assert min(r0(v['max_pct']) for v in lt.values()) == 24
h91 = lt['hom|1991|scm']; h94 = lt['hom|1994|scm']
assert (r0(h91['base_pct']), r0(h91['without_new_orleans_dc_pct']), round(100 * h91['weight_new_orleans_dc'])) == (47, 29, 33)
assert h91['closest_pair'] == ['New Orleans', 'Washington, D.C.']
assert (r0(h94['max_pct']), r0(h94['min_pct'])) == (35, 46)
rate = lambda c, y: c['hom'][yi(y)] / c['pop'][yi(y)] * 1e5
city = lambda n: next(c for c in D['cities'] if c['n'] == n)
assert [round(100 * (1 - rate(city(n), 1993) / rate(city(n), 1990))) for n in ('Houston', 'Dallas', 'New York City')] == [26, 32, 14]
assert [round(rate(city(n), 1990)) for n in ('Virginia Beach, Va.', 'Washington, D.C.', 'New York City')] == [4, 78, 31]
for n, y in (('New Orleans', 1994), ('Washington, D.C.', 1991), ('New York City', 1990)):
    assert max(range(1985, 1998), key=lambda t: rate(city(n), t)) == y, n

# police headcount's share of the 1994 homicide gap at three elasticities; foreign-born share in 1990
g94 = main['250k|hom|1994|scm']['tau']; pol = math.log(1.135 / 1.048)
assert abs(main['250k|hom|1994|scm']['pct'] + 38.6) < 0.05 and abs(math.log(1 - 0.386) - g94) < 0.002
assert [round(100 * e * pol / g94) for e in (-0.5, -0.67, -0.84)] == [8, 11, 14]
assert round(100 * 2082931 / 7322564) == 28

# weapon and age split
assert (nys.gun[1985], nys.gun[1991], nys.nongun[1986], nys.nongun[1991], nys.gun[1998], nys.nongun[1998]) == (797, 1629, 591, 520, 393, 262)
assert (round(100 * (1629 - 393) / 1629), round(100 * (520 - 262) / 520)) == (76, 50)
assert (nys.hom == nys.gun + nys.nongun).all() and nys.hom[1990] == 2167
rng = lambda c: (r0(max(spl[f'{c}|{t}|{m}']['pct'] for t in (1991, 1994) for m, _ in METHOD)), r0(min(spl[f'{c}|{t}|{m}']['pct'] for t in (1991, 1994) for m, _ in METHOD)))
rk = lambda c: (min(spl[f'{c}|{t}|{m}']['rank'] for t in (1991, 1994) for m, _ in METHOD), max(spl[f'{c}|{t}|{m}']['rank'] for t in (1991, 1994) for m, _ in METHOD))
assert rng('gun') == (48, 57) and rk('gun') == (1, 2), (rng('gun'), rk('gun'))
assert rng('nongun') == (9, 19) and rk('nongun') == (11, 18), (rng('nongun'), rk('nongun'))
assert rng('age15_24') == (40, 49) and rk('age15_24') == (3, 6), (rng('age15_24'), rk('age15_24'))
assert all(spl[k]['n'] == (22 if k.startswith('big|') else 51) for k in spl)
excl = lambda c: sum(interval(spl[f'{c}|{t}|{m}'])[1] <= -0.5 for t in (1991, 1994) for m, _ in METHOD)
assert (excl('gun'), excl('nongun')) == (2, 0), (excl('gun'), excl('nongun'))
assert min(spl[k]['ci_mean_inv'][0] for k in spl if not k.startswith('big|')) >= -1.5 and round(logpct(-1.5)) == -78

# 500,000+ cities, gun share, coding checks (coding_checks.py)
big = lambda c, f: f(spl[f'big|{c}|{t}|{m}'][x] for t in (1991, 1994) for m, _ in METHOD for x in ('pct',))
bigr = lambda c: (min(spl[f'big|{c}|{t}|{m}']['rank'] for t in (1991, 1994) for m, _ in METHOD), max(spl[f'big|{c}|{t}|{m}']['rank'] for t in (1991, 1994) for m, _ in METHOD))
assert big('nongun', min) < 0 < big('nongun', max) and (r0(big('nongun', min)), r0(big('nongun', max))) == (6, 9), (big('nongun', min), big('nongun', max))
assert bigr('nongun') == (8, 17) and bigr('gun') == (1, 3), (bigr('nongun'), bigr('gun'))
assert round(100 * nys.gun[1990] / nys.hom[1990]) == 72
cc = json.loads(rd('analysis/results/coding_checks.json'))
assert cc['undetermined_1990_2001'] == [61, 111] and cc['unspec_1990_2001'] == [28, 69] and cc['undetermined_1979_1988'] == [239, 570]
assert cc['suicide_1987_1989'] == [197, 547] and (round(cc['decline_with_undetermined']), round(cc['decline_1990_1998'])) == (67, 70)
f = cc['fss']; assert (round(100 * f['nyc_early']), round(100 * f['nyc_late']), f['nyc_rank_of_fall'], f['n']) == (23, 19, 13, 55)

# start-year scan (start_scan.py)
ss = json.loads(rd('analysis/results/start_scan.json'))
first5 = lambda k: next(r['t0'] for r in ss[k] if r['rank'] <= 5)
assert [first5(f'{k}|{m}') for k in ('vio', 'rob', 'hom', 'cdc') for m in ('scm', 'sdid')] == [1990, 1990, 1991, 1991, 1991, 1993, 1993, 1993]
w90 = {k: sorted(r['rank'] for m in ('scm', 'sdid') for r in ss[f'{k}|{m}'] if r['t0'] == 1990) for k in ('vio', 'rob', 'hom')}
assert w90 == {'vio': [5, 5], 'rob': [7, 9], 'hom': [15, 25]}, w90
assert all(r['n'] == 54 for k in ('hom', 'rob', 'vio') for m in ('scm', 'sdid') for r in ss[f'{k}|{m}'])

# ---- assemble ---------------------------------------------------------------
html = rd('site_template.html')
subs = {'__MAINTABLE__': main_table, '__CDCTABLE__': cdc_table, '__SPLITTABLE__': split_table, '__SPLIT__': split_js,
        '__DATA__': rd('data/crime_data_v2.json').strip(), '__SPEC__': rd('data/spec_curve.json').strip(),
        '__EST__': rd('analysis/est_browser.js').rstrip()}
for k, v in subs.items():
    assert html.count(k) == 1, k
    html = html.replace(k, v)
assert not re.search(r'__[A-Z]+__', html)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html written,', len(html), 'bytes')
print('SDID intervals from 1991:', sd)
for o in CRIME:
    print(o, [interval(main[f'250k|{o}|{t}|sdid'])[0] for t in (1991, 1994)])
