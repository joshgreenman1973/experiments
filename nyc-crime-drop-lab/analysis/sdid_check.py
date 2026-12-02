"""To-do 2: check our SDID against azcausal (a Python port of the R synthdid package, with its sparsify step,
Frank-Wolfe solver and n-1 noise SD), on the Prop 99 benchmark and on the NYC panels, including exhaustive placebo SEs."""
import sys, os, json, warnings; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings('ignore')
from infer import *
from azcausal.core.panel import CausalPanel
from azcausal.estimators.panel.sdid import SDID
from azcausal.util import to_panels
from azcausal.data import CaliforniaProp99

def az_sdid(Y, treated, T0):
    L = Y.stack().rename('y').reset_index(); L.columns = ['unit', 'time', 'y']
    L['treated'] = ((L.unit == treated) & (L.time >= T0)).astype(int)
    pn = CausalPanel(to_panels(L, 'time', 'unit', ['y', 'treated'])).setup(outcome='y', intervention='treated')
    r = SDID().fit(pn)
    om = r.effect['omega']
    return float(r.effect.value), om

def sdid_r(Y, treated, T0):
    """Our SDID with R's choices: n-1 SD for noise, and sparsify (zero weights <= max/4, renormalize, refit from there)."""
    yrs = Y.columns; pre = np.array(yrs < T0); post = ~pre
    y1 = Y.loc[treated].values; Y0 = Y.drop(treated).values
    N0, Tpre, Tpost = Y0.shape[0], pre.sum(), post.sum()
    sigma = np.std(np.diff(Y0[:, pre], axis=1), ddof=1); zeta = Tpost ** 0.25 * sigma
    w = simplex_ls(Y0[:, pre].T, y1[pre], ridge=zeta ** 2 * Tpre, intercept=True)
    keep = w > w.max() / 4
    w2 = np.zeros_like(w); w2[keep] = simplex_ls(Y0[keep][:, pre].T, y1[pre], ridge=zeta ** 2 * Tpre, intercept=True)
    lam = simplex_ls(Y0[:, pre], Y0[:, post].mean(1), ridge=1e-6 * sigma ** 2 * N0, intercept=True)
    lk = lam > lam.max() / 4; l2 = np.zeros_like(lam); l2[lk] = simplex_ls(Y0[:, pre][:, lk], Y0[:, post].mean(1), ridge=1e-6 * sigma ** 2 * N0, intercept=True)
    gap = (y1 - w2 @ Y0) - (l2 @ y1[pre] - l2 @ (w2 @ Y0[:, pre]))
    return float(gap[post].mean())

out = {}
df = CaliforniaProp99().df(); Yp = df.pivot(index='State', columns='Year', values='PacksPerCapita')
out['prop99'] = dict(R_published=-15.604, azcausal=az_sdid(Yp, 'California', 1989)[0], ours=float(sdid(Yp, 'California', 1989)[1]), ours_Rstyle=sdid_r(Yp, 'California', 1989))
print('Prop 99:', out['prop99'], flush=True)
PAN, p90 = make_panels(end=2001)
for k in ('hom', 'rob', 'vio'):
    Y = PAN[k]
    for T0 in (1991, 1994):
        rec = {}
        for nm, f in (('ours', lambda Y, c: float(sdid(Y, c, T0)[1])), ('ours_Rstyle', lambda Y, c: sdid_r(Y, c, T0)), ('azcausal', lambda Y, c: az_sdid(Y, c, T0)[0])):
            eff = {NY: f(Y, NY)}; Yd = Y.drop(NY)
            for c in Yd.index: eff[c] = f(Yd, c)
            e = pd.Series(eff); se = e.drop(NY).std(ddof=1); tau = e[NY]
            rec[nm] = dict(tau=round(tau, 4), pct=round(100 * (np.exp(tau) - 1), 1), se=round(se, 4), rank=int((e <= tau).sum()),
                           ci_pct=(round(100 * (np.exp(tau - 1.96 * se) - 1), 1), round(100 * (np.exp(tau + 1.96 * se) - 1), 1)))
        _, om = az_sdid(Y, NY, T0); rec['az_top_weights'] = {k2: round(float(v), 3) for k2, v in om.sort_values(ascending=False).head(6).items()}
        out[f'{k}|{T0}'] = rec
        print(k, T0, json.dumps(rec), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'sdid_check.json'), 'w'), indent=1)
