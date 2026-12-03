"""Two checks on the 1991 start: a peak-aligned placebo test and leave-two-out over the twin's cities.

Run from the project folder:  python3 analysis/peak_pairs.py   (writes analysis/results/peak_pairs.json)

1. Peak-aligned placebo. New York City's crime peaked in 1990, so a comparison that starts in 1991 starts at its
   peak, while most other cities are compared from some other point in their own cycle. Here every city, New York
   City included, is compared from the year after its own peak. The peak is the year with the highest three-year
   centred average of the log rate between 1985 and 1995. The twin is fitted from 1975 through the peak year, using
   every other city of 250,000 or more (New York City is left out of the other cities' twins), and the gap is
   averaged over the eight years from the start. Cities are ranked on that average, 1 = furthest below its twin.
2. Leave-two-out. For each main estimate (3 crimes x 2 start years x 3 estimators, 1975 to 2001), every pair of
   cities carrying 2% or more of New York City's twin is left out together and the twin refitted. The file keeps the
   range of average gaps and the pair that moves the gap closest to zero, and the result with New Orleans and
   Washington, D.C., both left out.
"""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from infer import *

HERE = os.path.dirname(os.path.abspath(__file__))
pct = lambda g: round(100 * (np.exp(g) - 1), 1)
METHODS = ('scm', 'dscm', 'sdid')
PAIR = ('New Orleans', 'Washington, D.C.')

def weights(Y, T0, m):
    if m == 'sdid': return sdid(Y, NY, T0)[2]
    return scm(Y, NY, T0, demean=(m == 'dscm'))[1]

out = {'peak_aligned': {}, 'leave_two_out': {}, 'peaks': {}}

# ---- 1. peak-aligned placebo ------------------------------------------------
PAN, p90 = make_panels(minpop=250000, end=2005)
for k in ('hom', 'rob', 'vio'):
    Y = PAN[k]; yrs = list(Y.columns)
    sm = Y.T.rolling(3, center=True).mean().T
    peaks = {c: int(sm.loc[c, 1985:1995].idxmax()) for c in Y.index}
    out['peaks'][k] = {c: peaks[c] for c in (NY,) + PAIR + ('Houston', 'Dallas')}
    for m in METHODS:
        rows = []
        for c in Y.index:
            T0 = peaks[c] + 1
            Yc = Y if c == NY else Y.drop(NY)
            g = fit(Yc, c, T0, m)
            post = [y for y in yrs if T0 <= y < T0 + 8]
            rows.append((c, peaks[c], float(g[post].mean())))
        rows.sort(key=lambda r: r[2])
        rank = [r[0] for r in rows].index(NY) + 1
        others = np.array([r[2] for r in rows if r[0] != NY])
        out['peak_aligned'][f'{k}|{m}'] = dict(
            nyc_peak=peaks[NY], nyc_pct=pct(dict((r[0], r[2]) for r in rows)[NY]), rank=rank, n=len(rows),
            median_other_pct=pct(float(np.median(others))),
            top=[(r[0], r[1], pct(r[2])) for r in rows[:5]])
        print(f"peak-aligned {k} {m}: NYC peak {peaks[NY]}, gap {out['peak_aligned'][f'{k}|{m}']['nyc_pct']}%, rank {rank}/{len(rows)}, "
              f"median other {pct(float(np.median(others)))}%, top {[(r[0], pct(r[2])) for r in rows[:4]]}")

# ---- 2. leave-two-out --------------------------------------------------------
PAN, p90 = make_panels(minpop=250000, end=2001)
for k in ('hom', 'rob', 'vio'):
    Y = PAN[k]
    for T0 in (1991, 1994):
        for m in METHODS:
            base = float(fit(Y, NY, T0, m)[lambda s: s.index >= T0].mean())
            w = weights(Y, T0, m); big = list(w[w >= 0.02].sort_values(ascending=False).index)
            res = []
            for a, b in itertools.combinations(big, 2):
                g = float(fit(Y.drop([a, b]), NY, T0, m)[lambda s: s.index >= T0].mean())
                res.append((a, b, g))
            res.sort(key=lambda r: r[2])
            pair = float(fit(Y.drop(list(PAIR)), NY, T0, m)[lambda s: s.index >= T0].mean())
            out['leave_two_out'][f'{k}|{T0}|{m}'] = dict(
                base_pct=pct(base), n_cities=len(big), n_pairs=len(res),
                min_pct=pct(res[0][2]), max_pct=pct(res[-1][2]), closest_pair=[res[-1][0], res[-1][1]],
                weight_new_orleans_dc=round(float(w.get(PAIR[0], 0) + w.get(PAIR[1], 0)), 3),
                without_new_orleans_dc_pct=pct(pair))
            r = out['leave_two_out'][f'{k}|{T0}|{m}']
            print(f"leave-two-out {k} {T0} {m}: base {r['base_pct']}%, pairs {r['n_pairs']}, range {r['min_pct']}% to {r['max_pct']}% "
                  f"(closest to zero without {r['closest_pair']}); NO+DC weight {r['weight_new_orleans_dc']}, without them {r['without_new_orleans_dc_pct']}%")

json.dump(out, open(os.path.join(HERE, 'results', 'peak_pairs.json'), 'w'), indent=1)
print('wrote analysis/results/peak_pairs.json')
