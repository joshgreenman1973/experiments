"""Twins for gun homicide, non-gun homicide and homicides of victims aged 15 to 24, on death certificates.

Run from the project folder, after cdc_split.py:  python3 analysis/run_cdc_split.py   (writes analysis/results/cdc_split_results.json)

Same design as run_cdc.py's main specification: cities of 250,000 or more in 1990 (51 after the linkage drops),
rates per 100,000 residents of all ages, populations smoothed 1991-99, fitted 1979 to the year before the start,
gaps averaged through 2001, in-space placebos and test-inversion intervals from infer.py. Rates for ages 15 to 24
are per resident of all ages, because the panel has no population by age.
"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from infer import *; from cdc_panel import *
res = {}
for col in ('gun', 'nongun', 'age15_24'):
    Y = make_cdc_panel(col=col)
    for T0 in (1991, 1994):
        for m in ('scm', 'dscm', 'sdid'):
            G = placebo_set(Y, T0, m)
            s = summarize(G, T0); res[f'{col}|{T0}|{m}'] = s
            print(f"{col:9s} {T0} {m:4s} N={len(Y)} {s['pct']:6.1f}% rank {s['rank']:2d}/{s['n']} inv-mean {s['ci_mean_inv']} pre {s['pre_rmspe']:.3f}", flush=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'cdc_split_results.json'), 'w'), indent=1)
