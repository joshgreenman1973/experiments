import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from infer import *; from cdc_panel import *
PAN, p90 = make_panels(end=2001)
res = {}
specs = {'cdc_main': make_cdc_panel(),
         'cdc_strict': make_cdc_panel(drop=DROP_STRICT),
         'cdc_nosmooth': make_cdc_panel(interp=False)}
U = PAN['hom'].loc[:, PAN['hom'].columns >= 1979]
specs['ucr_same_cities_1979'] = U.loc[specs['cdc_main'].index]
specs['ucr_all_1979'] = U
for name, Y in specs.items():
    for T0 in (1991, 1994):
        for m in ('scm', 'dscm', 'sdid'):
            G = placebo_set(Y, T0, m)
            s = summarize(G, T0); res[f'{name}|{T0}|{m}'] = s
            # 1993 gap rank (timing), only for T0=1991
            if T0 == 1991:
                g93 = G[1993]; s['rank1993'] = int((g93 <= g93[NY]).sum()); s['gap1993'] = round(float(g93[NY]), 3)
            print(f"{name:22s} {T0} {m:4s} N={len(Y)} {s['pct']:6.1f}% rank {s['rank']:2d}/{s['n']} p_ratio {s['p_ratio']:.3f} SE-CI {s['ci_se']} inv-ratio {s['ci_ratio_inv']} inv-mean {s['ci_mean_inv']} pre {s['pre_rmspe']:.3f} r93 {s.get('rank1993')}", flush=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'cdc_results.json'), 'w'), indent=1)
