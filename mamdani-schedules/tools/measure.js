// Paste once into a Chrome tab open on any https://s3.documentcloud.org/... page image.
// Defines window.DC. Then:
//   await DC.measure('mar', 31)   -> measures pages 1..31, returns compact time table
//   await DC.show('mar', 31)      -> shows page 31 with numbered event labels (scroll + screenshot to read)
window.DC = (() => {
  const DOCS = { mar: [28944972, 'mamdani-schedule-march-2026'], apr: [28944971, 'mamdani-schedule-april-2026'],
                 may: [28944970, 'mamdani-schedule-may-2026'], jun: [28944973, 'mamdani-schedule-june-2026'] };
  const cache = {};
  const url = (m, p) => `https://s3.documentcloud.org/documents/${DOCS[m][0]}/pages/${DOCS[m][1]}-p${p}-xlarge.gif`;
  async function loadCanvas(m, p) {
    const blob = await fetch(url(m, p)).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.blob(); });
    const bm = await createImageBitmap(blob);
    const c = document.createElement('canvas'); c.width = bm.width; c.height = bm.height;
    c.getContext('2d').drawImage(bm, 0, 0); return c;
  }
  function analyze(c) {
    const W = c.width, H = c.height, g = c.getContext('2d');
    const D = g.getImageData(0, 0, W, H).data;
    const P = (x, y) => { const i = 4 * (y * W + x); return [D[i], D[i + 1], D[i + 2]]; };
    const cls = (x, y) => { const [r, gg, b] = P(x, y); const sat = Math.max(r, gg, b) - Math.min(r, gg, b);
      if (sat > 40) return 'C'; if (r > 250 && gg > 250 && b > 250) return 'W'; if (r > 235) return 'bg'; if (r < 120) return 'K'; return 'g'; };
    // hour rules in the time column
    const lines = [];
    for (let y = 300; y < H - 100; y++) { const [r] = P(205, y);
      if (r < 110) { if (!lines.length || y - lines[lines.length - 1].end > 3) lines.push({ start: y, end: y }); else lines[lines.length - 1].end = y; } }
    const ys = lines.map(l => Math.round((l.start + l.end) / 2));
    let best = [];
    // hour height varies page to page (it depends on how long the after-hours list is), so
    // look for the longest run of evenly spaced rules, 90-200px apart
    for (let i = 0; i < ys.length; i++) for (let j0 = i + 1; j0 < ys.length; j0++) {
      const ref = ys[j0] - ys[i]; if (ref < 90 || ref > 200) continue;
      const chain = [ys[i], ys[j0]];
      for (let j = j0 + 1; j < ys.length; j++) { const d = ys[j] - chain[chain.length - 1]; if (Math.abs(d - ref) <= 4) chain.push(ys[j]); else if (d > ref + 4) break; }
      if (chain.length > best.length) best = chain; }
    let grid = best;
    for (let k = 0; k < best.length - 1; k++) { const mid = (best[k] + best[k + 1]) / 2;
      if (ys.some(y => Math.abs(y - mid) < 12)) { grid = best.slice(0, k + 1); break; } }
    // left edge of the event area: the dark vertical rule just right of the time column
    let xLine = 213, darkest = 999;
    for (let x = 200; x < 232; x++) { const q = P(x, grid[0] + 20); const v = q[0] + q[1] + q[2]; if (v < darkest) { darkest = v; xLine = x; } }
    const xL = xLine + 1, xR = 1879;
    const lum = q => 0.3 * q[0] + 0.59 * q[1] + 0.11 * q[2];
    const dist = (a, b) => Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]));
    const sat = q => Math.max(...q) - Math.min(...q);
    // A free/busy strip row: a uniform saturated band 13-18px wide, bounded by a different
    // colour on both sides, with light (non-text) pixels just outside it.
    const pts = [];
    for (let y = grid[0] + 1; y < grid[grid.length - 1]; y++) for (let x = xL; x < xR - 20; x++) {
      const ref = P(x + 3, y); if (sat(ref) < 40) continue;
      if (dist(P(x, y), ref) > 14) continue;
      const l1 = P(x - 1, y); if (dist(l1, ref) <= 20 || lum(l1) < 100) continue;
      if (x - 2 > xLine && lum(P(x - 2, y)) < 100) continue;
      let w = 1; while (w < 22 && dist(P(x + w, y), ref) <= 14) w++;
      if (w < 13 || w > 18) continue;
      const r1 = P(x + w, y), r2 = P(x + w + 1, y);
      if (dist(r1, ref) <= 14 || lum(r1) < 120 || lum(r2) < 120) continue;
      pts.push({ x, y, col: ref }); x += w;
    }
    const strips = [];
    for (const p of pts) { const s = strips.find(s => Math.abs(s.x - p.x) <= 1 && p.y - s.y1 <= 1 && p.y > s.y1 && dist(s.col, p.col) <= 16);
      if (s) s.y1 = p.y; else strips.push({ x: p.x, y0: p.y, y1: p.y, col: p.col }); }
    // Re-join pieces of one strip broken by a few rows that failed the band test, but only
    // when the strip colour itself is unbroken (back-to-back events have a border row between).
    strips.sort((a, b) => a.x - b.x || a.y0 - b.y0);
    for (let i = 0; i < strips.length - 1; i++) {
      const a = strips[i], b = strips[i + 1];
      if (Math.abs(a.x - b.x) <= 1 && b.y0 - a.y1 <= 6 && b.y0 > a.y1 && dist(a.col, b.col) <= 8) {
        let cont = true; for (let y = a.y1 + 1; y < b.y0; y++) if (dist(P(a.x + 5, y), a.col) > 8) { cont = false; break; }
        if (cont) { a.y1 = b.y1; strips.splice(i + 1, 1); i--; }
      }
    }
    const real = strips.filter(s => s.y1 - s.y0 >= 8).sort((a, b) => a.y0 - b.y0 || a.x - b.x);
    return { grid, real };
  }
  const fmt = m => { const r = Math.round(m / 5) * 5; let h = Math.floor(r / 60), mm = r % 60; const ap = h >= 12 && h < 24 ? 'pm' : 'am'; h = h % 12 || 12; return h + ':' + String(mm).padStart(2, '0') + ap; };
  function times(grid, real, startHour = 7) {
    const toMin = y => { let k = 0; while (k < grid.length - 2 && y >= grid[k + 1]) k++; return (startHour + k) * 60 + (y - grid[k]) / (grid[k + 1] - grid[k]) * 60; };
    const off = v => Math.abs(v - Math.round(v / 5) * 5);
    return real.map((s, i) => { const m0 = toMin(s.y0), m1 = toMin(s.y1 + 1);
      const flags = [off(m0) > 1.6 ? 'start?' : '', off(m1) > 1.6 ? 'end?' : '', s.y0 <= grid[0] + 4 ? 'TOP' : '', s.y1 >= grid[grid.length - 1] - 4 ? 'BOTTOM' : ''].filter(Boolean);
      return { id: i + 1, x: s.x, y0: s.y0, start: fmt(m0), end: fmt(m1), m0: +m0.toFixed(1), m1: +m1.toFixed(1), color: '#' + s.col.map(v => v.toString(16).padStart(2, '0')).join(''), flags }; });
  }
  async function measure(m, p, startHour = 7) {
    const c = await loadCanvas(m, p); const { grid, real } = analyze(c);
    const ev = times(grid, real, startHour);
    cache[m + p] = { c, grid, ev };
    return { m, p, gridRules: grid.length, gridTop: grid[0], gridBottom: grid[grid.length - 1], events: ev };
  }
  async function show(m, p, startHour = 7) {
    if (!cache[m + p]) await measure(m, p, startHour);
    const { c, ev } = cache[m + p];
    const v = document.createElement('canvas'); v.width = c.width; v.height = c.height;
    const g = v.getContext('2d'); g.drawImage(c, 0, 0);
    g.font = 'bold 30px sans-serif'; g.textBaseline = 'top';
    for (const e of ev) { g.fillStyle = 'rgba(220,0,0,0.92)'; g.fillRect(e.x - 36, e.y0, 34, 30);
      g.fillStyle = '#fff'; g.fillText(String(e.id), e.x - 34 + (e.id < 10 ? 8 : 0), e.y0 + 1); }
    v.style.width = '1500px'; v.style.display = 'block'; v.style.margin = '0 auto';
    document.body.innerHTML = ''; document.body.style.margin = '0'; document.body.style.background = '#fff'; document.body.appendChild(v);
    window.scrollTo(0, 0);
    return ev.map(e => `${e.id} ${e.start}-${e.end} ${e.color}${e.flags.length ? ' [' + e.flags.join(',') + ']' : ''}`).join(' | ');
  }
  return { measure, show, url, cache };
})();
'DC ready';
