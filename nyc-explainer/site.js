// New York City Explainer: hover cards for sources, charts, board filter, glossary search.
(function () {
  var FACTS = window.FACTS || {};

  // ---- source hover card ----
  var card = document.createElement('div');
  card.className = 'fcard';
  document.body.appendChild(card);
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function showCard(a) {
    var f = FACTS[a.getAttribute('data-k')];
    if (!f) return;
    card.innerHTML = '<b>' + esc(f.p) + (f.a ? ', ' + esc(f.a) : '') + '</b>' +
      (f.t ? '<span>' + esc(f.t) + '</span>' : '') +
      (f.q ? '<q>' + esc(f.q) + '</q>' : '');
    card.style.display = 'block';
    var r = a.getBoundingClientRect();
    var w = card.offsetWidth;
    var left = Math.min(window.scrollX + r.left, window.scrollX + document.documentElement.clientWidth - w - 16);
    card.style.left = Math.max(16, left) + 'px';
    card.style.top = (window.scrollY + r.bottom + 8) + 'px';
  }
  document.addEventListener('mouseover', function (e) {
    var a = e.target.closest && e.target.closest('a.f');
    if (a) showCard(a);
  });
  document.addEventListener('mouseout', function (e) {
    var a = e.target.closest && e.target.closest('a.f');
    if (a) card.style.display = 'none';
  });
  document.addEventListener('focusin', function (e) { if (e.target.matches && e.target.matches('a.f')) showCard(e.target); });
  document.addEventListener('focusout', function () { card.style.display = 'none'; });

  // ---- charts ----
  function tok(el, n) { return getComputedStyle(el).getPropertyValue('--' + n).trim(); }
  function fmt(v, unit) {
    var u = (unit || '').toLowerCase();
    var a = Math.abs(v), s;
    if (a >= 1e9) s = (v / 1e9).toFixed(a >= 1e10 ? 0 : 1) + 'B';
    else if (a >= 1e6) s = (v / 1e6).toFixed(a >= 1e7 ? 1 : 2).replace(/\.?0+$/, '') + 'M';
    else if (a >= 1e4) s = Math.round(v).toLocaleString('en-US');
    else if (a >= 100) s = Math.round(v).toLocaleString('en-US');
    else s = (Math.round(v * 100) / 100).toString();
    if (u.indexOf('percent') === 0) s += '%';
    if (u.indexOf('dollar') === 0) s = '$' + s;
    return s;
  }
  var INKS = ['accent', 'cobalt', 'sun', 'mint', 'lilac', 'cyan'];
  function drawChart(box) {
    var spec = JSON.parse(box.querySelector('script').textContent);
    var W = Math.max(320, box.clientWidth), H = Math.round(Math.min(420, Math.max(260, W * 0.42)));
    var m = { l: 62, r: 18, t: 16, b: 34 };
    var xs = [], ys = [];
    spec.series.forEach(function (s) { s.points.forEach(function (p) { xs.push(p[0]); ys.push(p[1]); }); });
    var xmin = Math.min.apply(null, xs), xmax = Math.max.apply(null, xs);
    var ymax = Math.max.apply(null, ys), ymin = Math.min(0, Math.min.apply(null, ys));
    var step = Math.pow(10, Math.floor(Math.log10((ymax - ymin) || 1)));
    [1, 2, 2.5, 5, 10].some(function (k) { if ((ymax - ymin) / (step * k) <= 6) { step *= k; return true; } return false; });
    ymax = Math.ceil(ymax / step) * step;
    var isBar = spec.kind === 'bar', nxs = xs.filter(function (v, i) { return xs.indexOf(v) === i; }).length;
    var pad = isBar ? (W - m.l - m.r) / nxs / 2 : 0;
    function X(x) { return m.l + pad + (xmax === xmin ? 0.5 : (x - xmin) / (xmax - xmin)) * (W - m.l - m.r - 2 * pad); }
    function Y(y) { return m.t + (1 - (y - ymin) / (ymax - ymin || 1)) * (H - m.t - m.b); }
    var svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(spec.title) + '">';
    for (var v = ymin; v <= ymax + 1e-9; v += step) {
      svg += '<line class="gl" x1="' + m.l + '" x2="' + (W - m.r) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/>';
      svg += '<text x="' + (m.l - 8) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + fmt(v, spec.unit) + '</text>';
    }
    var span = xmax - xmin, every = span > 40 ? 10 : span > 16 ? 5 : span > 8 ? 2 : 1;
    var isYear = xmin > 1800 && xmax < 2100;
    if (isYear) {
      for (var x = Math.ceil(xmin / every) * every; x <= xmax; x += every)
        svg += '<text x="' + X(x) + '" y="' + (H - 10) + '" text-anchor="middle">' + x + '</text>';
    }
    var bar = spec.kind === 'bar';
    var nx = xs.filter(function (v, i) { return xs.indexOf(v) === i; }).length;
    spec.series.forEach(function (s, i) {
      var col = tok(box, INKS[i % INKS.length]);
      if (bar) {
        var bw = Math.max(2, (W - m.l - m.r) / nx * 0.72);
        s.points.forEach(function (p) {
          var y0 = Y(Math.max(0, ymin)), y1 = Y(p[1]);
          svg += '<rect x="' + (X(p[0]) - bw / 2) + '" y="' + Math.min(y0, y1) + '" width="' + bw + '" height="' + Math.abs(y0 - y1) + '" fill="' + col + '"/>';
        });
      } else {
        var d = s.points.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join('');
        svg += '<path class="ln" d="' + d + '" stroke="' + col + '"/>';
      }
    });
    svg += '<line class="hov" y1="' + m.t + '" y2="' + (H - m.b) + '" x1="-9" x2="-9"/>';
    svg += '</svg>';
    var plot = box.querySelector('.plot');
    plot.innerHTML = svg;
    var out = box.querySelector('.readout');
    var keys = [];
    spec.series.forEach(function (s) { s.points.forEach(function (p) { if (keys.indexOf(p[0]) < 0) keys.push(p[0]); }); });
    keys.sort(function (a, b) { return a - b; });
    function at(k) {
      var line = plot.querySelector('.hov');
      line.setAttribute('x1', X(k)); line.setAttribute('x2', X(k));
      var lab = k;
      spec.series.forEach(function (s) { s.points.forEach(function (q) { if (q[0] === k && q[2]) lab = q[2]; }); });
      out.innerHTML = '<b>' + esc(lab) + '</b> ' + spec.series.map(function (s) {
        var p = s.points.filter(function (q) { return q[0] === k; })[0];
        return p ? (spec.series.length > 1 ? esc(s.label) + ': ' : '') + fmt(p[1], spec.unit) : '';
      }).filter(Boolean).join(' · ');
    }
    plot.onmousemove = function (e) {
      var r = plot.getBoundingClientRect(), px = (e.clientX - r.left) * W / r.width;
      var best = keys[0];
      keys.forEach(function (k) { if (Math.abs(X(k) - px) < Math.abs(X(best) - px)) best = k; });
      at(best);
    };
    at(keys[keys.length - 1]);
  }
  // latest value and change, under each chart
  function stats(box) {
    var st = box.parentNode.querySelector('.stats');
    if (!st || st.dataset.done) return;
    var spec = JSON.parse(box.querySelector('script').textContent);
    var s = spec.series[0], pts = s.points.filter(function (p) { return p[1] != null; });
    if (pts.length < 3) return;
    var last = pts[pts.length - 1], lab = function (p) { return p[2] || p[0]; };
    var pct = (spec.unit || '').toLowerCase().indexOf('percent') === 0;
    function chg(p) {
      if (pct) { var d = last[1] - p[1]; return (d > 0 ? '+' : d < 0 ? '−' : '') + (Math.round(Math.abs(d) * 10) / 10) + ' pts'; }
      if (!p[1]) return '';
      var r = (last[1] - p[1]) / Math.abs(p[1]) * 100;
      return (r > 0 ? '+' : r < 0 ? '−' : '') + Math.abs(r).toFixed(Math.abs(r) < 10 ? 1 : 0) + '%';
    }
    var out = '<div>' + (spec.series.length > 1 ? esc(s.label) + ', ' : '') + 'latest (' + esc(lab(last)) + ')<b>' + fmt(last[1], spec.unit) + '</b></div>';
    var prev = pts[pts.length - 2];
    out += '<div>Change since ' + esc(lab(prev)) + '<b>' + chg(prev) + '</b></div>';
    var yearly = !last[2] && last[0] > 1800;
    [5, 10, 20].forEach(function (n) {
      var t = yearly ? pts.filter(function (p) { return p[0] === last[0] - n; })[0] : null;
      if (t) out += '<div>Since ' + esc(lab(t)) + '<b>' + chg(t) + '</b></div>';
    });
    var first = pts[0];
    if (yearly && last[0] - first[0] > 20) out += '<div>Since ' + esc(lab(first)) + '<b>' + chg(first) + '</b></div>';
    st.innerHTML = out;
    st.dataset.done = 1;
  }
  var charts = [].slice.call(document.querySelectorAll('.chart'));
  function visible(c) { return c.offsetParent !== null; }
  charts.forEach(function (c) { if (visible(c)) { drawChart(c); stats(c); } });
  var rt;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { charts.filter(visible).forEach(drawChart); }, 150); });

  // measure picker
  document.querySelectorAll('.mpick').forEach(function (mp) {
    var tabs = [].slice.call(mp.querySelectorAll('button'));
    tabs.forEach(function (t) {
      t.addEventListener('click', function () {
        tabs.forEach(function (x) {
          var on = x === t, pane = document.getElementById(x.getAttribute('aria-controls'));
          x.setAttribute('aria-selected', on ? 'true' : 'false');
          pane.hidden = !on;
          if (on) { var c = pane.querySelector('.chart'); drawChart(c); stats(c); }
        });
      });
    });
  });

  // benchmarks table: sort by a column
  var bt = document.getElementById('bench');
  if (bt) bt.querySelectorAll('th.sort button').forEach(function (b) {
    b.addEventListener('click', function () {
      var th = b.parentNode, col = +th.dataset.col, body = bt.tBodies[0];
      var desc = !(th.classList.contains('on') && th.dataset.dir === 'd');
      bt.querySelectorAll('th.sort').forEach(function (x) { x.classList.remove('on'); });
      th.classList.add('on'); th.dataset.dir = desc ? 'd' : 'a';
      var rows = [].slice.call(body.rows);
      rows.sort(function (r1, r2) {
        var a = r1.cells[col].dataset.v, c = r2.cells[col].dataset.v;
        if (a === '') return 1; if (c === '') return -1;
        return desc ? c - a : a - c;
      });
      rows.forEach(function (r) { body.appendChild(r); });
    });
  });

  // ---- board: highlight one holder ----
  var board = document.querySelector('.board');
  document.querySelectorAll('[data-holder]').forEach(function (b) {
    b.addEventListener('click', function (e) {
      if (!board) return;
      var h = b.getAttribute('data-holder');
      var on = !b.classList.contains('on');
      document.querySelectorAll('[data-holder]').forEach(function (x) { x.classList.remove('on'); });
      board.classList.toggle('dim', on);
      board.querySelectorAll('.lv').forEach(function (lv) {
        lv.classList.toggle('lit', on && (' ' + lv.getAttribute('data-h') + ' ').indexOf(' ' + h + ' ') >= 0);
      });
      if (on) {
        document.querySelectorAll('[data-holder="' + h + '"]').forEach(function (x) { x.classList.add('on'); });
        if (b.tagName === 'A') { e.preventDefault(); board.scrollIntoView({ behavior: 'smooth' }); }
      } else if (b.tagName === 'A') e.preventDefault();
    });
  });

  // ---- board: find a lever by text ----
  var lq = document.getElementById('lq');
  if (lq && board) lq.addEventListener('input', function () {
    var q = lq.value.trim().toLowerCase();
    document.querySelectorAll('[data-holder]').forEach(function (x) { x.classList.remove('on'); });
    board.classList.toggle('dim', !!q);
    board.querySelectorAll('.lv').forEach(function (lv) {
      lv.classList.toggle('lit', !!q && lv.getAttribute('data-q').indexOf(q) >= 0);
    });
  });

  // ---- glossary filter ----
  var gq = document.getElementById('gq');
  if (gq) gq.addEventListener('input', function () {
    var q = gq.value.trim().toLowerCase();
    document.querySelectorAll('.gl > div').forEach(function (d) {
      d.style.display = !q || d.textContent.toLowerCase().indexOf(q) >= 0 ? '' : 'none';
    });
  });

  // ---- top bar: height for sticky offsets, and the phone menu
  var top = document.querySelector('.top');
  var mb = document.querySelector('.mbtn');
  function setTop() {
    if (top && !top.classList.contains('open')) document.documentElement.style.setProperty('--top-h', top.offsetHeight + 'px');
  }
  setTop();
  window.addEventListener('resize', setTop);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(setTop);
  function menu(on) {
    top.classList.toggle('open', on);
    mb.setAttribute('aria-expanded', on ? 'true' : 'false');
    mb.textContent = on ? 'Close' : 'Issues and more';
  }
  if (top && mb) {
    mb.addEventListener('click', function () { menu(!top.classList.contains('open')); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && top.classList.contains('open')) { menu(false); mb.focus(); } });
    document.addEventListener('click', function (e) { if (top.classList.contains('open') && !top.contains(e.target)) menu(false); });
    top.querySelectorAll('.inav a').forEach(function (a) { a.addEventListener('click', function () { menu(false); }); });
  }

  // ---- issue pages: mark where you are in the right-hand list
  var rl = [].slice.call(document.querySelectorAll('.railin a'));
  if (rl.length) {
    var targets = rl.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    var tick = false;
    function spy() {
      tick = false;
      var line = (top ? top.offsetHeight : 0) + 60, cur = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top <= line) cur = i; });
      rl.forEach(function (a, i) { a.classList.toggle('on', i === cur); });
    }
    window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(spy); } }, { passive: true });
    spy();
  }

  // ---- AI caution ----
  var cb = document.querySelector('.aic');
  if (cb) cb.addEventListener('click', function () {
    var t = document.querySelector('.aic-text');
    t.classList.toggle('on');
    cb.setAttribute('aria-expanded', t.classList.contains('on'));
  });
})();
