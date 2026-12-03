"""Start-year scan: in which year does New York City's gap first become unusual?

Run from the project folder:  python3 analysis/start_scan.py   (writes analysis/results/start_scan.json)

For each start year from 1987 to 1997 the twin is fitted from 1975 through the year before, for New York City and,
as placebos, for every other city of 250,000 or more. The gap is averaged over the start year and the three years
after it, so every start year is judged on the same four-year window, and cities are ranked on that average
(1 = furthest below its twin). Police counts for homicide, robbery and violent crime, and death-certificate homicide
(fitted from 1979). Estimators: synthetic control and synthetic difference-in-differences.
"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from infer import *; from cdc_panel import make_cdc_panel
PAN, p90 = make_panels(minpop=250000, end=2001)
panels = {'hom': PAN['hom'], 'rob': PAN['rob'], 'vio': PAN['vio'], 'cdc': make_cdc_panel()}
out = {}
for k, Y in panels.items():
    for m in ('scm', 'sdid'):
        rows = []
        for T0 in range(1987, 1998):
            G = placebo_set(Y, T0, m)
            w = G[[y for y in G.columns if T0 <= y <= T0 + 3]].mean(axis=1)
            rank = int((w <= w[NY]).sum())
            rows.append(dict(t0=T0, pct=round(100 * (np.exp(float(w[NY])) - 1), 1), rank=rank, n=len(w),
                             median_pct=round(100 * (np.exp(float(w.drop(NY).median())) - 1), 1)))
        out[f'{k}|{m}'] = rows
        print(k, m, ' '.join(f"{r['t0']}:{r['pct']:+.0f}%/r{r['rank']}" for r in rows), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'start_scan.json'), 'w'), indent=1)
