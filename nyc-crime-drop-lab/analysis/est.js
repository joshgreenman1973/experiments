// Estimators for the NYC crime-decline explorer. Pure functions, no DOM.
const EST = (() => {
  // Euclidean projection onto the probability simplex (Duchi et al. 2008)
  function projSimplex(v) {
    const n = v.length, u = Array.from(v).sort((a, b) => b - a);
    let css = 0, rho = -1, theta = 0;
    for (let i = 0; i < n; i++) { css += u[i]; const t = (css - 1) / (i + 1); if (u[i] - t > 0) { rho = i; theta = t; } }
    const w = new Float64Array(n);
    for (let i = 0; i < n; i++) w[i] = Math.max(v[i] - theta, 0);
    return w;
  }
  // min ||A w - b||^2 + ridge ||w||^2 over the simplex; A given as m rows x n cols (array of Float64Array rows).
  // intercept=true adds a free constant (done by centring A's columns and b).
  function simplexLS(A, b, ridge = 0, intercept = false, maxIt = 20000, tol = 1e-12) {
    const m = A.length, n = A[0].length;
    let Ar = A, br = b;
    if (intercept) {
      const cm = new Float64Array(n); let bm = 0;
      for (let i = 0; i < m; i++) { bm += b[i]; for (let j = 0; j < n; j++) cm[j] += A[i][j]; }
      bm /= m; for (let j = 0; j < n; j++) cm[j] /= m;
      Ar = A.map(r => r.map((x, j) => x - cm[j])); br = b.map(x => x - bm);
    }
    // G = A'A, c = A'b
    const G = Array.from({ length: n }, () => new Float64Array(n)), c = new Float64Array(n);
    for (let i = 0; i < m; i++) { const r = Ar[i]; for (let j = 0; j < n; j++) { c[j] += r[j] * br[i]; const rj = r[j]; if (rj === 0) continue; const Gj = G[j]; for (let k = 0; k < n; k++) Gj[k] += rj * r[k]; } }
    // Lipschitz constant by power iteration
    let v = new Float64Array(n).fill(1 / Math.sqrt(n)), L = 0;
    for (let it = 0; it < 100; it++) { const z = new Float64Array(n); for (let j = 0; j < n; j++) { let s = 0; for (let k = 0; k < n; k++) s += G[j][k] * v[k]; z[j] = s; } let nz = Math.hypot(...z); if (nz === 0) break; L = nz; v = z.map(x => x / nz); }
    L = 2 * (L + ridge) * 1.01 + 1e-12;
    let w = new Float64Array(n).fill(1 / n), y = Float64Array.from(w), t = 1;
    const grad = (x) => { const g = new Float64Array(n); for (let j = 0; j < n; j++) { let s = 0; const Gj = G[j]; for (let k = 0; k < n; k++) s += Gj[k] * x[k]; g[j] = 2 * (s - c[j]) + 2 * ridge * x[j]; } return g; };
    for (let it = 0; it < maxIt; it++) {
      const g = grad(y), step = new Float64Array(n);
      for (let j = 0; j < n; j++) step[j] = y[j] - g[j] / L;
      const wn = projSimplex(step), tn = (1 + Math.sqrt(1 + 4 * t * t)) / 2;
      let diff = 0; for (let j = 0; j < n; j++) { const dj = wn[j] - w[j]; diff += dj * dj; y[j] = wn[j] + ((t - 1) / tn) * dj; }
      // restart if objective direction is bad (adaptive restart keeps FISTA monotone-ish)
      let dot = 0; for (let j = 0; j < n; j++) dot += (y[j] - wn[j]) * (wn[j] - w[j]);
      w = wn; t = tn; if (dot < 0) { y = Float64Array.from(w); t = 1; }
      if (diff < tol) break;
    }
    return w;
  }

  // Build an outcome panel. D: {years, cities:[{n,pop,hom,rob,vio,bad}]}
  // opt: {outcome:'hom'|'rob'|'vio', minPop, popInterp, y0, y1, transform:'log'|'level', keep:(name)=>bool}
  function buildPanel(D, opt) {
    const Y = D.years, i0 = Y.indexOf(opt.y0), i1 = Y.indexOf(opt.y1), i90 = Y.indexOf(1990), i00 = Y.indexOf(2000);
    const names = [], M = [];
    for (const c of D.cities) {
      if (c.pop[i90] < opt.minPop && c.n !== 'New York City') continue;
      if (opt.keep && !opt.keep(c.n)) continue;
      const pop = c.pop.slice();
      if (opt.popInterp && i90 >= 0 && i00 >= 0) for (let i = i90 + 1; i < i00; i++) pop[i] = c.pop[i90] + (c.pop[i00] - c.pop[i90]) * (i - i90) / (i00 - i90);
      const row = [];
      for (let i = i0; i <= i1; i++) {
        const cnt = c[opt.outcome][i];
        let r = (cnt == null || (opt.outcome !== 'cdc' && c.bad.includes(Y[i])) || !(pop[i] > 0)) ? NaN : cnt / pop[i] * 1e5;
        if (opt.transform === 'log') r = r > 0 ? Math.log(r) : NaN;
        row.push(r);
      }
      // linear interpolation over missing cells, nearest value at the edges
      const idx = row.map((x, i) => isNaN(x) ? -1 : i).filter(i => i >= 0);
      if (!idx.length) continue;
      for (let i = 0; i < row.length; i++) if (isNaN(row[i])) {
        const lo = idx.filter(j => j < i).pop(), hi = idx.find(j => j > i);
        row[i] = lo == null ? row[hi] : hi == null ? row[lo] : row[lo] + (row[hi] - row[lo]) * (i - lo) / (hi - lo);
      }
      names.push(c.n); M.push(Float64Array.from(row));
    }
    return { names, years: Y.slice(i0, i1 + 1), M };
  }

  const sd = a => { const m = a.reduce((s, x) => s + x, 0) / a.length; return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / a.length); };

  // P: panel; ti: treated row index; T0: first post year. method 'scm' | 'dscm' | 'sdid'
  function fit(P, ti, T0, method, maxIt = 20000) {
    const yrs = P.years, T = yrs.length, pre = yrs.map(y => y < T0), Tpre = pre.filter(Boolean).length, Tpost = T - Tpre;
    const y1 = P.M[ti], ctrl = P.M.filter((_, i) => i !== ti), cn = P.names.filter((_, i) => i !== ti), N0 = ctrl.length;
    const preIdx = [...Array(T).keys()].filter(t => pre[t]), postIdx = [...Array(T).keys()].filter(t => !pre[t]);
    // A: Tpre rows x N0 cols
    const A = preIdx.map(t => Float64Array.from(ctrl, r => r[t])), b = Float64Array.from(preIdx, t => y1[t]);
    let w, gap = new Float64Array(T), lam = null;
    if (method === 'sdid') {
      const diffs = []; for (const r of ctrl) for (let k = 1; k < preIdx.length; k++) diffs.push(r[preIdx[k]] - r[preIdx[k - 1]]);
      const sigma = sd(diffs), zeta = Math.pow(Tpost, 0.25) * sigma;
      w = simplexLS(A, b, zeta * zeta * Tpre, true, maxIt);
      // time weights: N0 rows x Tpre cols, target = control post means
      const At = ctrl.map(r => Float64Array.from(preIdx, t => r[t])), bt = Float64Array.from(ctrl, r => postIdx.reduce((s, t) => s + r[t], 0) / Tpost);
      lam = simplexLS(At, bt, 1e-6 * sigma * sigma * N0, true);
      const syn = t => ctrl.reduce((s, r, j) => s + w[j] * r[t], 0);
      let base = 0; preIdx.forEach((t, k) => base += lam[k] * (y1[t] - syn(t)));
      for (let t = 0; t < T; t++) gap[t] = y1[t] - syn(t) - base;
    } else {
      w = simplexLS(A, b, 0, method === 'dscm', maxIt);
      for (let t = 0; t < T; t++) gap[t] = y1[t] - ctrl.reduce((s, r, j) => s + w[j] * r[t], 0);
      if (method === 'dscm') { const m = preIdx.reduce((s, t) => s + gap[t], 0) / Tpre; for (let t = 0; t < T; t++) gap[t] -= m; }
    }
    const preRmspe = Math.sqrt(preIdx.reduce((s, t) => s + gap[t] ** 2, 0) / Tpre);
    const postMean = postIdx.reduce((s, t) => s + gap[t], 0) / Tpost;
    const postRmspe = Math.sqrt(postIdx.reduce((s, t) => s + gap[t] ** 2, 0) / Tpost);
    const weights = cn.map((n, j) => ({ n, w: w[j] })).sort((a, b) => b.w - a.w);
    return { gap: Array.from(gap), preRmspe, postMean, postRmspe, weights, lam };
  }

  return { projSimplex, simplexLS, buildPanel, fit };
})();
if (typeof module !== 'undefined') module.exports = EST;
