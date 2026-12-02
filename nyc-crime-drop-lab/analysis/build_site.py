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

# ---- assemble ---------------------------------------------------------------
html = rd('site_template.html')
subs = {'__MAINTABLE__': main_table, '__CDCTABLE__': cdc_table,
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
