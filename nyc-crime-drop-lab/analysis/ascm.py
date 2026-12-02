"""To-do 3: augmented synthetic control (Ben-Michael, Feller & Rothstein 2021), ridge outcome model, via pysyncon.AugSynth
(follows the R augsynth package, progfunc='Ridge', lambda by cross-validation). No covariates. Full placebo set."""
import sys, os, json, warnings, io, contextlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings('ignore')
from infer import *
from cdc_panel import make_cdc_panel
from pysyncon import Dataprep, AugSynth

def ascm_gap(Y, treated, T0):
    L = Y.stack().rename('y').reset_index(); L.columns = ['unit', 'time', 'y']
    pre = [t for t in Y.columns if t < T0]
    dp = Dataprep(foo=L, predictors=[], predictors_op='mean', dependent='y', unit_variable='unit', time_variable='time',
                  treatment_identifier=treated, controls_identifier=[c for c in Y.index if c != treated],
                  time_predictors_prior=pre, time_optimize_ssr=pre)
    a = AugSynth()
    with contextlib.redirect_stdout(io.StringIO()): a.fit(dp, use_covariates=False)
    W = pd.Series(np.asarray(a.W).ravel(), index=[c for c in Y.index if c != treated])
    syn = W @ Y.loc[W.index]
    return Y.loc[treated] - syn, W, a.lambda_

def placebo_ascm(Y, T0):
    out = {NY: ascm_gap(Y, NY, T0)[0]}; Yd = Y.drop(NY)
    for c in Yd.index: out[c] = ascm_gap(Yd, c, T0)[0]
    return pd.DataFrame(out).T

if __name__ == '__main__':
    PAN, p90 = make_panels(end=2001)
    panels = {'hom': PAN['hom'], 'rob': PAN['rob'], 'vio': PAN['vio'], 'cdc_hom': make_cdc_panel()}
    res = {}
    for k, Y in panels.items():
        for T0 in (1991, 1994):
            g, W, lam = ascm_gap(Y, NY, T0)
            G = placebo_ascm(Y, T0); s = summarize(G, T0)
            s['lambda'] = float(lam); s['neg_weight_sum'] = round(float(W[W < 0].sum()), 3)
            s['top'] = {c: round(float(v), 3) for c, v in W.reindex(W.abs().sort_values(ascending=False).index).head(6).items()}
            res[f'{k}|{T0}'] = s
            print(f"{k:8s} {T0} ASCM {s['pct']:6.1f}% rank {s['rank']}/{s['n']} p_ratio {s['p_ratio']} SE-CI {s['ci_se']} pre {s['pre_rmspe']} lam {lam:.3g} neg {s['neg_weight_sum']}", flush=True)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'ascm.json'), 'w'), indent=1, default=float)
