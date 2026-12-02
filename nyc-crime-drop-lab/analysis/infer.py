"""Shared inference: placebo ranks, Abadie ratio p, SDID placebo-SE intervals, test-inversion intervals."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *

def fit(Y, unit, T0, m):
    """Gap path (pd.Series) for one unit using method m in scm|dscm|sdid."""
    if m == 'sdid': return sdid(Y, unit, T0)[0]
    return scm(Y, unit, T0, demean=(m == 'dscm'))[0]

def placebo_set(Y, T0, m, treated=NY):
    """Gap paths for NYC (all donors) and each donor treated in turn with NYC removed."""
    out = {treated: fit(Y, treated, T0, m)}
    Yd = Y.drop(treated)
    for c in Yd.index: out[c] = fit(Yd, c, T0, m)
    return pd.DataFrame(out).T   # rows = units, cols = years

def summarize(G, T0, treated=NY, alpha=0.05, grid=np.arange(-1.5, 0.801, 0.005)):
    yrs = G.columns; pre = np.array(yrs < T0); post = ~pre
    eff = G.loc[:, post].mean(1)
    rmspe = lambda g, p: np.sqrt((g[:, p] ** 2).mean(1))
    ratio = pd.Series(rmspe(G.values, post) / rmspe(G.values, pre), index=G.index)
    n = len(G); tau = eff[treated]
    rank = int((eff <= tau).sum())                          # 1 = most negative
    p_rank = rank / n                                        # one-sided
    p_ratio = float((ratio >= ratio[treated]).mean())        # Abadie
    se = float(eff.drop(treated).std(ddof=1))
    # test inversion (Firpo-Possebom style): shift NYC post gap by theta, recompute NYC ratio vs fixed placebo ratios
    g1 = G.loc[treated].values; pre_r = np.sqrt((g1[pre] ** 2).mean()); pl = ratio.drop(treated).values
    acc = []
    for th in grid:
        r1 = np.sqrt(((g1[post] - th) ** 2).mean()) / pre_r
        p = (1 + (pl >= r1).sum()) / n
        if p > alpha: acc.append(th)
    # also a mean-effect version: two-sided, compares |tau - theta| with |placebo effects|
    acc2 = []
    pe = np.abs(eff.drop(treated).values)
    for th in grid:
        p = (1 + (pe >= abs(tau - th)).sum()) / n
        if p > alpha: acc2.append(th)
    rng = lambda a: (round(float(min(a)), 3), round(float(max(a)), 3), bool(np.all(np.diff(a) < 0.0051))) if a else None
    return dict(tau=round(float(tau), 4), pct=round(100 * (np.exp(tau) - 1), 1), rank=rank, n=n, p_rank=round(p_rank, 4),
                p_ratio=round(p_ratio, 4), se=round(se, 4), ci_se=(round(tau - 1.96 * se, 3), round(tau + 1.96 * se, 3)),
                ci_ratio_inv=rng(acc), ci_mean_inv=rng(acc2), pre_rmspe=round(float(rmspe(G.values, pre)[list(G.index).index(treated)]), 4))

def holm(ps):
    """Holm step-down adjusted p-values for a dict name->p."""
    items = sorted(ps.items(), key=lambda kv: kv[1]); m = len(items); out = {}; run = 0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1, (m - i) * p)); out[k] = round(run, 4)
    return out
