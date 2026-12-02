"""To-dos 4-6: permutation (test-inversion) intervals, Holm adjustment, and the 100k+ donor pool, for SCM / demeaned SCM / SDID.
Main spec: logs, smoothed population, 1975-2001."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from infer import *
res = {}
for pool, minpop in (('250k', 250000), ('100k', 100000)):
    PAN, p90 = make_panels(minpop=minpop, end=2001)
    for k in ('hom', 'rob', 'vio'):
        Y = PAN[k]
        for T0 in (1991, 1994):
            for m in ('scm', 'dscm', 'sdid'):
                G = placebo_set(Y, T0, m); s = summarize(G, T0)
                if T0 == 1991:
                    g93 = G[1993]; s['rank1993'] = int((g93 <= g93[NY]).sum())
                res[f'{pool}|{k}|{T0}|{m}'] = s
                print(f"{pool} {k} {T0} {m:4s} {s['pct']:6.1f}% rank {s['rank']:2d}/{s['n']} p_rank {s['p_rank']:.3f} p_ratio {s['p_ratio']:.3f} SE-CI {tuple(float(x) for x in s['ci_se'])} inv-ratio {s['ci_ratio_inv']} inv-mean {s['ci_mean_inv']} pre {s['pre_rmspe']:.3f} r93 {s.get('rank1993')}", flush=True)
# Holm across 3 outcomes x 2 start years, per pool x estimator x p-value type
holm_out = {}
for pool in ('250k', '100k'):
    for m in ('scm', 'dscm', 'sdid'):
        for pt in ('p_rank', 'p_ratio'):
            ps = {f'{k}|{T0}': res[f'{pool}|{k}|{T0}|{m}'][pt] for k in ('hom', 'rob', 'vio') for T0 in (1991, 1994)}
            holm_out[f'{pool}|{m}|{pt}'] = dict(raw=ps, holm=holm(ps))
            print(pool, m, pt, 'raw', ps, '\n   holm', holm(ps))
json.dump(dict(results=res, holm=holm_out), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'main_results.json'), 'w'), indent=1, default=float)
