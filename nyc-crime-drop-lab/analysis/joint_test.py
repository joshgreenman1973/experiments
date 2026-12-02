"""Multiple testing, done the permutation way. Holm can't go below 6 x (1/54) = 0.11 with 54 cities and 6 tests.
A joint test: for every city, take its WORST rank (least negative) across the 6 tests (3 crimes x 2 start years).
The p-value is the share of cities whose worst rank is at least as good as NYC's. The permutation distribution
carries the tests' real correlation, so no Bonferroni/Holm penalty is needed. Also the mean rank as a second statistic."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from infer import *
from cdc_panel import make_cdc_panel
out = {}
for pool, minpop in (('250k', 250000), ('100k', 100000)):
    PAN, p90 = make_panels(minpop=minpop, end=2001)
    for m in ('scm', 'dscm', 'sdid'):
        R = {}
        for k in ('hom', 'rob', 'vio'):
            for T0 in (1991, 1994):
                G = placebo_set(PAN[k], T0, m); eff = G.loc[:, G.columns >= T0].mean(1)
                R[f'{k}|{T0}'] = eff.rank(method='max')       # 1 = most negative
        R = pd.DataFrame(R); worst = R.max(1); meanr = R.mean(1)
        p_worst = float((worst <= worst[NY]).mean()); p_mean = float((meanr <= meanr[NY]).mean())
        runner = worst.drop(NY).sort_values().head(3)
        out[f'{pool}|{m}'] = dict(nyc_worst_rank=int(worst[NY]), p_worst=round(p_worst, 4), nyc_mean_rank=round(float(meanr[NY]), 2), p_mean=round(p_mean, 4),
                                  closest=[(c, int(v)) for c, v in runner.items()], n=len(R))
        print(pool, m, out[f'{pool}|{m}'], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'joint_test.json'), 'w'), indent=1)
