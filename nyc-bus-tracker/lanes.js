/* Open and Shut: every 2026 bus project in one place. Reads data/spotlight/lanes.json
 * (built by scripts/lanes/build_hub.py). Charts come from charts.js. */
(() => {
  'use strict';
  const BC = window.BusCharts;
  const css = getComputedStyle(document.documentElement);
  const C = n => css.getPropertyValue(n).trim();
  const DIRCOL = [C('--ours'), C('--b-Q')];
  const $ = id => document.getElementById(id);
  const mph = v => (v == null ? '–' : `${v.toFixed(1)} mph`);
  const pctS = v => (v == null ? '–' : `${v > 0.05 ? '+' : v < -0.05 ? '−' : ''}${Math.abs(v).toFixed(1)}%`);
  const absPct = v => `${Math.abs(v).toFixed(1)}%`;
  const ap = (s, y) => BC.apDate(s, y);
  const commas = n => Math.round(n).toLocaleString('en-US');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const quotes = s => esc(s).replace(/&quot;([^&]*?)&quot;/g, '&ldquo;$1&rdquo;').replace(/'/g, '&rsquo;');
  const WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];
  const num = n => (n < 10 ? WORDS[n] : String(n));
  const signed = v => `${v > 0.004 ? '+' : v < -0.004 ? '−' : ''}${Math.abs(v).toFixed(2)}`;
  const cap = w => w.charAt(0).toUpperCase() + w.slice(1);
  const MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const monthName = ym => { const [y, m] = ym.split('-').map(Number); return `${MONTH[m - 1]} ${y}`; };
  const STATUS = {
    open: ['Open', 'Finished', 'Lanes or busways the city says are in use.'],
    building: ['Under construction', 'Under construction', 'Work has begun; the city has not said the project is finished.'],
    stalled: ['Stalled', 'Stalled', 'Past the city&rsquo;s own deadline, or stopped by a court.'],
    planned: ['Planned', 'Planned', 'Announced or presented to community boards; no construction found.'],
  };
  const ORDER = ['open', 'building', 'stalled', 'planned'];
  const KIND = {
    effect: ['Before work vs. busway in effect', 'This is a result: the street before construction against the street with the busway running.'],
    lateConstruction: ['Before work vs. final weeks of work', 'Not yet a result. The city declared the lanes finished on Dec. 2, so the latest weeks are the end of construction.'],
    fromConstruction: ['Final weeks of work vs. lanes open', 'The tracker&rsquo;s archive starts after work began, so the baseline is a torn-up street. The gain overstates the improvement over the street before 2026.'],
    construction: ['Before work vs. during work', 'Not a result. This measures how construction has affected buses so far.'],
  };
  const READ = { faster: 'Faster than normal swings', within: 'Within normal swings', slower: 'Slower than normal swings' };
  const dirShort = l => l.split(',')[0].replace(/bound$/, '');
  const span = r => `${ap(r[0])} to ${ap(r[1])}`;
  const season = r => (r[1] <= `${r[1].slice(0, 4)}-08-31` ? 'summer' : r[0] >= `${r[0].slice(0, 4)}-09-01` ? (r[0] >= `${r[0].slice(0, 4)}-11-01` ? 'late fall' : 'fall') : 'summer into fall');
  const stopName = n => n.toLowerCase().replace(/\b([a-z])/g, c => c.toUpperCase()).replace(/\s*\/\s*/g, ' &amp; ').replace(/\bAv\b/g, 'Av').replace(/(\d)(St|Nd|Rd|Th)\b/g, (m, d, x) => d + x.toLowerCase());
  const pts = v => (v == null ? '–' : `${v > 0.05 ? '+' : v < -0.05 ? '−' : ''}${Math.abs(v).toFixed(1)} pts`);
  const rankTxt = c => (c.placeboRank ? `larger than ${c.placeboRank.above === c.placeboRank.of ? 'all' : c.placeboRank.above} of the ${c.placeboRank.of} untouched-street results on this page` : '');
  const margin = c => (c.reading === 'faster' ? c.beyondUsualCi[0] - c.untouched.adj.max : c.reading === 'slower' ? c.untouched.adj.min - c.beyondUsualCi[1] : null);
  const fs = v => `${absPct(v)} ${v < 0 ? 'slower' : 'faster'}`;
  const pair = (x, y) => ((x < 0) === (y < 0) ? `${absPct(x)} and ${absPct(y)} ${x < 0 ? 'slower' : 'faster'}` : `${fs(x)} and ${fs(y)}`);
  const yrsList = o => Object.entries(o).map(([y, v]) => `${pctS(v)} in ${y}`).join(', ');
  const zero = {};
  let D;

  const link = (p, key) => { const s = p.sources && p.sources[key]; return s ? ` <a class="s" href="${s.url}" target="_blank" rel="noopener">${esc(s.label)}</a>` : ''; };
  const upDown = v => (v > 0.05 ? 'up' : v < -0.05 ? 'down' : '');
  const byId = id => D.projects.find(p => p.id === id);

  function dates(p) {
    const d = p.dates || {}, out = [];
    if (d.announced) out.push(`Announced <b>${d.announced.length === 7 ? monthName(d.announced) : ap(d.announced, true)}</b>`);
    if (d.construction) out.push(`work began <b>${ap(d.construction, true)}</b>`);
    if (d.opened) out.push(`opened <b>${d.opened.length === 7 ? monthName(d.opened) : ap(d.opened, true)}</b>${d.openedNote ? ` (${esc(d.openedNote)})` : ''}`);
    else if (d.expected) out.push(`expected: ${quotes(d.expected)}`);
    return out.join(' &middot; ');
  }

  function resultHtml(p) {
    const ser = p.series || [];
    const cmp = ser.filter(s => s.compare);
    const parts = [];
    if (cmp.length) {
      const c0 = cmp[0].compare, k = KIND[p.compareKind] || ['', ''];
      parts.push(`<p><b>What&rsquo;s compared: ${esc(k[0].toLowerCase())}.</b> ${k[1]}</p>`);
      parts.push(`<p class="sub">Before: ${span(c0.beforeRange)} (${c0.beforeDays} weekdays, ${season(c0.beforeRange)}). After: ${span(c0.afterRange)} (${c0.afterDays} weekdays, ${season(c0.afterRange)}).${c0.afterDays < 20 ? ' An early reading: fewer than four weeks.' : ''}</p>`);
      const rows = cmp.map(s => {
        const c = s.compare, se = c.seasonal;
        return `<tr><td class="dir">${esc(dirShort(s.label))}</td><td class="num" data-l="mph">${c.before.toFixed(1)} to ${c.after.toFixed(1)}</td>
          <td class="num ${upDown(c.pct)}" data-l="On the street"><b>${pctS(c.pct)}</b><small>90% range ${pctS(c.ci90pct[0])} to ${pctS(c.ci90pct[1])}</small></td>
          <td class="num" data-l="Usual for those weeks">${se ? `${pctS(se.mean)}<small>${pctS(se.min)} to ${pctS(se.max)}</small>` : '–'}</td>
          <td class="num" data-l="After the usual swing">${c.beyondUsual != null ? `<b>${pts(c.beyondUsual)}</b><small>90% range ${pts(c.beyondUsualCi[0]).replace(' pts', '')} to ${pts(c.beyondUsualCi[1])}</small>` : '–'}</td>
          <td data-l="Reading">${c.reading ? `<span class="rd ${c.reading}">${READ[c.reading]}</span>${c.reading !== 'within' ? `<small>${rankTxt(c)}</small>` : ''}` : '–'}</td></tr>`;
      }).join('');
      parts.push(`<div class="scroll"><table class="mini"><thead><tr><th>Direction</th><th>mph</th><th>On the street</th><th>After the usual swing</th><th>Reading</th></tr></thead><tbody>${rows}</tbody></table></div>`);
      const se = c0.seasonal, un = c0.untouched;
      if (se) parts.push(`<p class="sub"><b>Usual for those weeks:</b> the average change between the same weeks of ${Object.keys(se.years).join(', ').replace(/, (?=[^,]*$)/, ' and ')}, before any of this work, from the MTA&rsquo;s segment speeds between ${se.ends.map(stopName).join(' and ')}: ${se.segMiles.toFixed(1)} miles of route${se.share < 0.9 ? `, of which this project is about ${Math.round(se.share * 100)}%` : ''}. The MTA times buses only between a few stops per route, so this is the nearest stretch it measures.</p>`);
      else parts.push('<p class="sub"><b>Usual for those weeks:</b> not available; the MTA&rsquo;s segment speeds don&rsquo;t cover this stretch in earlier years.</p>');
      if (un && un.adj) parts.push(`<p class="sub"><b>The bar to clear:</b> over the same days, the ${un.streets} other streets on this page where nothing was built or under way changed by ${pctS(un.min)} to ${pctS(un.max)}, measured the same way. After each one&rsquo;s own usual swing, they ran from ${pts(un.adj.min)} to ${pts(un.adj.max)} (median ${pts(un.adj.median)}). That spread is how much a street moves with nothing built, and it is what &ldquo;faster than normal swings&rdquo; has to beat.</p>`);
      const notes = cmp.map(s => {
        const c = s.compare, mg = margin(c), d = dirShort(s.label).toLowerCase();
        const out = [];
        if (mg != null && mg < 5) out.push(`${cap(d)}bound clears the bar by ${mg.toFixed(1)} points, a narrow margin.`);
        if (c.dependsOn && c.dependsOn.length) out.push(`${cap(d)}bound&rsquo;s reading would change if ${c.dependsOn.map(esc).join(' or ')} were left out of the comparison.`);
        return out.join(' ');
      }).filter(Boolean);
      if (notes.length) parts.push(`<p class="sub"><b>How firm:</b> ${notes.join(' ')}</p>`);
      const m26 = cmp.map(s => s.compare.seasonal && s.compare.seasonal.mta2026).filter(Boolean);
      if (m26.length && p.compareKind === 'effect') {
        const mo = x => x.map(n => MONTH[n - 1]).join(' and ');
        parts.push(`<p class="sub"><b>The MTA&rsquo;s own check:</b> on that wider stretch, MTA figures for ${mo(m26[0].after)} 2026 against ${mo(m26[0].before)} 2026 show ${cmp.filter(s => s.compare.seasonal && s.compare.seasonal.mta2026).map(s => `${pctS(s.compare.seasonal.mta2026.pct)} ${dirShort(s.label).toLowerCase()}bound (usually ${yrsList(s.compare.seasonal.mta2026.prior)})`).join('; ')}.</p>`);
      }
    } else if (ser.some(s => s.latest)) {
      const now = ser.filter(s => s.latest).map(s => `${esc(s.label)}, <b>${mph(s.latest.mph)}</b>`).join('; ');
      const why = p.status === 'open'
        ? 'It opened before the tracker&rsquo;s archive was complete enough for a before reading, so this shows only where speeds stand.'
        : p.status === 'building' ? 'Work began before July, when the tracker&rsquo;s archive becomes usable, so there is no clean before reading.'
          : 'This is the baseline the project will be measured against.';
      parts.push(`<p>Latest four weeks: ${now}.</p><p class="sub">${why}</p>`);
    }
    if (p.mtaResult) {
      const e = D.earlier.find(x => x.id === p.mtaResult);
      if (e && e.after_mph != null) parts.push(`<p>MTA segment speeds, ${e.months} months after opening against the same months a year earlier: ${e.before_mph.toFixed(2)} to ${e.after_mph.toFixed(2)} mph (${pctS(e.change_pct)}); net of the same routes elsewhere, <b>${signed(e.diff_in_diff_mph)} mph</b>.</p>`);
      else parts.push('<p class="sub">The MTA&rsquo;s segment speeds can&rsquo;t isolate this stretch: the segments that include it run mostly on other streets.</p>');
    }
    if (p.spotlight) parts.push(`<p class="sub">Block-by-block detail: <a href="${p.spotlight}">${p.spotlight === 'e116.html' ? 'Beep Beep Beep' : 'Up and Down'}</a>.</p>`);
    if (!parts.length) return '<div class="result none"><p>Nothing to measure yet: no design, routes or dates have been published.</p></div>';
    return `<div class="result">${parts.join('')}</div>`;
  }

  function card(p) {
    const facts = [];
    facts.push(['Routes', esc(p.routesLabel)]);
    if (p.riders) facts.push(['Riders (city)', `${quotes(p.riders.text)}${link(p, p.riders.src)}`]);
    if (p.before) facts.push(['Speed (city)', `${quotes(p.before.text)}${link(p, p.before.src)}${p.nowMph != null && p.status !== 'planned' ? '' : ''}`]);
    if (p.claim) facts.push(['Promised', `${quotes(p.claim.text)}${link(p, p.claim.src)}`]);
    facts.push(['Design', esc(p.treatment)]);
    const other = Object.keys(p.sources || {}).filter(k => ![p.riders && p.riders.src, p.before && p.before.src, p.claim && p.claim.src].includes(k));
    if (other.length) facts.push(['Also', other.map(k => link(p, k).trim()).join(' &middot; ')]);
    const charts = (p.series || []).some(s => s.weekly.length >= 3);
    return `<article class="card" id="p-${p.id}">
      <h3>${esc(p.name)}<span class="boro">${esc(p.borough)}</span></h3>
      <p class="ext">${esc(p.extent)}</p>
      <p class="when"><span class="chip ${p.status}">${STATUS[p.status][0]}</span> ${dates(p)}</p>
      ${p.statusNote ? `<p class="stnote">${quotes(p.statusNote)}</p>` : ''}
      <dl class="facts">${facts.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>
      ${resultHtml(p)}
      ${charts ? `<div class="chart" id="chart-${p.id}" data-h="190"></div>` : ''}
    </article>`;
  }

  function cardChart(p) {
    const host = $(`chart-${p.id}`);
    if (!host) return;
    const d = p.dates || {};
    const ser = p.series.filter(s => s.weekly.length).slice(0, 2);
    const lastV = s => s.weekly[s.weekly.length - 1].v;
    const close = ser.length === 2 && Math.abs(lastV(ser[0]) - lastV(ser[1])) < 0.35;
    const bands = [];
    if (d.construction && !(d.opened && d.opened < '2026-07-15')) bands.push({ start: d.construction < '2026-06-29' ? '2026-06-29' : d.construction, end: d.opened ? prevDay(d.opened) : D.lastDay });
    const events = d.opened && d.opened >= '2026-06-29' ? [{ date: d.opened, kind: 'network', label: 'Opened' }] : [];
    BC.timeChart(host, {
      title: ser.length === 2 ? 'Weekly speed, both directions' : `Weekly speed: ${ser[0].label}`,
      sub: 'mph, weekdays 7 a.m. to 7 p.m., every bus on the listed routes',
      fmt: (v, full) => (full ? `${v.toFixed(1)} mph` : v.toFixed(1)), zero: zero.cards,
      start: '2026-06-29', end: D.lastDay, bands, events,
      tipHead: pt => `Week of ${ap(pt.d)}`,
      series: [
        ...ser.filter(s => s.compare && s.compare.usualPath && s.compare.usualPath.length > 1).map(s => ({ color: DIRCOL[ser.indexOf(s)], dash: '4 4', width: 1.5, opacity: 0.75, marker: 'none', endLabel: false, gapDays: 15,
          points: s.compare.usualPath.map(w => ({ d: w.d, v: w.v, note: `${esc(dirShort(s.label))}: usual seasonal path` })) })),
        ...ser.map((s, i) => ({ label: s.label, color: DIRCOL[i], gapDays: 15, endLabel: !(close && i === 1),
          points: s.weekly.map(w => ({ d: w.d, v: w.v, note: `${esc(s.label)}, ${num(w.n)} weekdays` })) })),
      ],
    });
    const keys = ser.length === 2 ? ser.map((s, i) => `<span><i class="sw d${i}"></i><b>${esc(s.label)}</b></span>`) : [];
    if (ser.some(s => s.compare && s.compare.usualPath && s.compare.usualPath.length > 1)) keys.push('<span><i class="dash-key"></i><b>Usual seasonal path: the before speed, moved week by week as this street&rsquo;s speeds usually move (2023&ndash;25)</b></span>');
    if (bands.length) keys.push('<span><i class="band-key"></i><b>Construction</b></span>');
    if (events.length) keys.push(`<span><i class="ev-key ev-network"></i><b>Opened, ${ap(d.opened)}</b></span>`);
    if (keys.length) host.insertAdjacentHTML('beforeend', `<p class="legend">${keys.join('')}</p>`);
  }
  const prevDay = s => { const t = new Date(s + 'T12:00:00Z'); t.setUTCDate(t.getUTCDate() - 1); return t.toISOString().slice(0, 10); };

  function groups() {
    $('groups').innerHTML = ORDER.map(st => {
      const ps = D.projects.filter(p => p.status === st);
      if (!ps.length) return '';
      return `<section class="block"><div class="side"><span class="chip ${st}">${STATUS[st][0]}</span><h2>${STATUS[st][1]}</h2><p>${STATUS[st][2]}</p><p class="note">${ps.length} project${ps.length > 1 ? 's' : ''}: ${ps.map(p => `<a href="#p-${p.id}">${esc(p.name.replace(/ (bus lanes?|busway|offset.*|double.*|center.*|median.*|rapid bus corridor)$/i, ''))}</a>`).join(', ')}.</p></div>
        <div class="main cards">${ps.map(card).join('')}</div></section>`;
    }).join('');
    D.projects.forEach(cardChart);
  }

  function counts() {
    const n = st => D.projects.filter(p => p.status === st).length;
    $('counts').innerHTML = ORDER.map(st => `<span><b>${n(st)}</b>${STATUS[st][0].toLowerCase()}</span>`).join('');
  }

  function score() {
    const lines = (cmp, f) => cmp.map(x => `<span class="dl"><i>${esc(dirShort(x.label))}</i>${f(x.compare)}</span>`).join('');
    const rows = ORDER.flatMap(st => D.projects.filter(p => p.status === st)).map(p => {
      const cmp = (p.series || []).filter(x => x.compare);
      const name = `<td class="nm" data-l=""><a href="#p-${p.id}">${esc(p.name)}</a><small>${esc(p.borough)}</small><span class="chip ${p.status}">${{ building: 'Building' }[p.status] || STATUS[p.status][0]}</span></td>`;
      if (!cmp.length) {
        const why = p.nowMph == null ? 'Nothing to measure yet.'
          : p.status === 'open' ? `Opened before the archive starts; no before reading. Now ${mph(p.nowMph)}.`
            : p.status === 'building' ? `Work began before the archive starts; no before reading. Now ${mph(p.nowMph)}.`
              : `Nothing built yet. Now ${mph(p.nowMph)}.`;
        return `<tr class="none">${name}<td data-l="Compared" colspan="3" class="why">${why}</td></tr>`;
      }
      const c0 = cmp[0].compare, k = KIND[p.compareKind] || ['', ''];
      const rds = [...new Set(cmp.map(x => x.compare.reading).filter(Boolean))];
      return `<tr>${name}
        <td data-l="Compared">${esc(k[0])}<small>${span(c0.beforeRange)} (${season(c0.beforeRange)}) vs. ${span(c0.afterRange)} (${season(c0.afterRange)})</small></td>
        <td data-l="On the street" class="num">${lines(cmp, c => `<b class="${upDown(c.pct)}">${pctS(c.pct)}</b>`)}${cmp.every(x => x.compare.seasonal) ? `<small>Usual for those weeks: ${cmp.map(x => pctS(x.compare.seasonal.mean)).join(', ')}</small>` : ''}</td>
        <td data-l="After the usual swing" class="num">${lines(cmp, c => pts(c.beyondUsual))}${c0.untouched && c0.untouched.adj ? `<small>Untouched streets: ${pts(c0.untouched.adj.min)} to ${pts(c0.untouched.adj.max)}</small>` : ''}</td>
        <td data-l="Reading">${rds.length === 1 ? `<span class="rd ${rds[0]}">${READ[rds[0]]}</span>` : lines(cmp, c => (c.reading ? `<span class="rd ${c.reading}">${READ[c.reading]}</span>` : '–'))}</td></tr>`;
    }).join('');
    $('score').innerHTML = `<thead><tr><th>Project</th><th>What&rsquo;s compared</th><th>On the street</th><th>After the usual swing</th><th>Reading</th></tr></thead><tbody>${rows}</tbody>`;
  }

  function plan() {
    const pl = D.plan;
    $('plan-copy').innerHTML = `<a href="${pl.url}" target="_blank" rel="noopener">${esc(pl.name)}</a>, released ${ap(pl.date, true)} by ${esc(pl.by)}. ${quotes(pl.baseline)} <a class="s" href="${pl.release}" target="_blank" rel="noopener">Release</a>`;
    $('goals').innerHTML = pl.goals.map(g => `<li>${quotes(g.goal)}</li>`).join('');
  }

  function policies() {
    const POL = { open: 'In effect', building: 'In progress', stalled: 'Stalled', planned: 'Planned' };
    $('policies').innerHTML = D.policies.map(x => `<div class="pol"><h3>${esc(x.name)} <span class="chip ${x.status}">${POL[x.status]}</span></h3>
      <p>${quotes(x.what)}</p><p><b>Now:</b> ${quotes(x.now)}</p><p><b>Result:</b> ${quotes(x.result)}</p>
      <p class="src">${x.sources.map(s => `<a href="${s.url}" target="_blank" rel="noopener">${esc(s.label)}</a>`).join(' &middot; ')}</p></div>`).join('');
  }

  function network() {
    const n = D.network, last = n[n.length - 1];
    const pts = n.map(x => ({ d: `${x.m}-15`, v: x.mph, note: x.yoy == null ? '' : `${pctS(x.yoy)} from a year earlier` }));
    BC.timeChart($('chart-net'), {
      title: 'Weekday bus speed, whole network', sub: 'mph, 7 a.m. to 7 p.m., local, limited and Select Bus routes (MTA)',
      fmt: (v, full) => (full ? `${v.toFixed(2)} mph` : v.toFixed(1)), zero: zero.net,
      start: `${n[0].m}-15`, end: `${last.m}-15`, tipHead: p => monthName(p.d.slice(0, 7)),
      events: [{ date: '2026-07-08', kind: 'network', label: 'Next Stop plan' }],
      series: [{ label: 'Network', color: C('--mta'), points: pts, gapDays: 40 }],
    });
    const yr = n.filter(x => x.m.startsWith('2026-') && x.yoy != null);
    $('net-copy').innerHTML = `Across the network, buses averaged ${mph(last.mph)} on weekday daytimes in ${monthName(last.m)}, ${absPct(last.yoy)} ${last.yoy >= 0 ? 'faster' : 'slower'} than a year earlier. From January to ${MONTH[+last.m.slice(5) - 1]} 2026, monthly speeds ran between ${absPct(Math.min(...yr.map(x => x.yoy)))} ${Math.min(...yr.map(x => x.yoy)) < 0 ? 'slower' : 'faster'} and ${absPct(Math.max(...yr.map(x => x.yoy)))} faster than the same month of 2025. A 20% gain across the network would mean about ${(last.mph * 1.2).toFixed(1)} mph.`;
  }

  function earlier() {
    const rows = D.earlier.map(e => `<tr><td>${esc(e.name)}<small>${esc(e.borough)}</small></td><td>${esc(e.openedLabel)}</td>
      <td>${e.routes.join(', ')}</td>
      <td class="num">${e.before_mph != null ? `${e.before_mph.toFixed(2)} to ${e.after_mph.toFixed(2)}` : '–'}<small>${e.months} months</small></td>
      <td class="num ${upDown(e.change_pct)}">${pctS(e.change_pct)}</td>
      <td class="num ${upDown(e.diff_in_diff_mph)}">${signed(e.diff_in_diff_mph)} mph</td>
      <td>${e.cityClaim ? quotes(e.cityClaim) : ''}</td></tr>`).join('');
    $('earlier').innerHTML = `<thead><tr><th>Project</th><th>Opened</th><th>Routes measured</th><th>mph, before to after</th><th>Change</th><th>Net</th><th>City&rsquo;s claim</th></tr></thead><tbody>${rows}</tbody>`;
    $('earlier-copy').innerHTML = D.earlierCopy;
  }

  function learned() {
    const t = byId('tremont'), f = byId('flatbush'), fo = byId('fordham'), b6 = byId('baypkwy');
    const n = D.network, last = n[n.length - 1];
    const tc = t.series.filter(s => s.compare).map(s => s.compare);
    const fc = f.series.filter(s => s.compare).map(s => s.compare);
    const foc = fo.series.filter(s => s.compare).map(s => s.compare);
    const items = [
      [`${D.projects.length} projects, ${num(D.projects.filter(p => p.status === 'open').length)} finished`,
        `The mayor&rsquo;s office listed ${D.projects.length} bus projects it advanced in 2026. ${cap(num(D.projects.filter(p => p.status === 'open').length))} are open, ${num(D.projects.filter(p => p.status === 'building').length)} are under construction, ${num(D.projects.filter(p => p.status === 'stalled').length)} have stalled and ${num(D.projects.filter(p => p.status === 'planned').length)} are still plans.`],
      ['The busway is beating the season',
        tc.length === 2 ? `On the Tremont Avenue busway, the Bx36 went from ${mph(tc[0].before)} to ${mph(tc[0].after)} eastbound and from ${mph(tc[1].before)} to ${mph(tc[1].after)} westbound once it took effect on Sept. 19, compared with the summer before construction: ${pair(tc[0].pct, tc[1].pct)}. Summer is when buses run fastest${tc[0].seasonal ? `; in 2023&ndash;25, buses on this part of Tremont were usually ${pair(tc[0].seasonal.mean, tc[1].seasonal.mean)} over the same weeks` : ''}${tc[0].untouched ? `, and streets with no work this year were a median ${fs(tc[0].untouched.median)}` : ''}. ${tc.every(c => c.reading === 'faster') ? `After taking out each street&rsquo;s usual swing, westbound&rsquo;s gain is ${rankTxt(tc[1])}; eastbound&rsquo;s is larger than ${tc[0].placeboRank.above === tc[0].placeboRank.of ? 'all' : tc[0].placeboRank.above} of them${margin(tc[0]) < 5 ? ', and clears its own comparison by a narrow margin' : ''}.` : tc.some(c => c.reading === 'faster') ? `Only ${tc[0].reading === 'faster' ? 'eastbound' : 'westbound'} is clearly beyond normal swings.` : 'Neither direction is yet clearly beyond normal swings.'} It is the one finished 2026 project with a clean before-and-after reading.` : 'Tremont Avenue&rsquo;s busway has too few readings so far.'],
      ['Flatbush got faster at once, from a low base',
        fc.length ? `Buses on Flatbush Avenue between Livingston Street and Grand Army Plaza ran ${fc.map(c => absPct(c.pct)).join(' and ')} faster, southbound and northbound, in the ${num(fc[0].afterDays)} weekdays after the center lanes opened compared with the last four weeks of construction${fc[0].seasonal ? `, when buses there are usually ${pair(fc[0].seasonal.mean, fc[1] && fc[1].seasonal ? fc[1].seasonal.mean : fc[0].seasonal.mean)} over the same weeks` : ''}. ${fc.every(c => c.placeboRank && c.placeboRank.above === c.placeboRank.of) ? ' Both gains are larger than every untouched-street result on this page.' : ''} The baseline is a torn-up street, so the gain overstates the improvement over Flatbush before 2026.` : ''],
      ['Most results are not in',
        `Fordham Road, Bay Parkway and DeKalb Avenue are mid-construction${foc.length && ['fordham', 'baypkwy', 'dekalb'].every(id => byId(id).series.filter(x => x.compare).every(x => x.compare.reading === 'within')) ? `, and none has moved beyond normal swings. Fordham Road&rsquo;s buses are ${pair(foc[0].pct, foc[1].pct)}, eastbound and westbound, than before work began${foc[0].seasonal ? `, about what the same weeks usually bring (${pair(foc[0].seasonal.mean, foc[1].seasonal.mean)})` : ''}` : ''}. Ninth Avenue&rsquo;s finish has not been announced; 34th Street&rsquo;s busway has not started; Victory Boulevard&rsquo;s lanes were halted by a court. The plan promises performance data six to 12 months after each project is finished, and none has been published.`],
      ['The network has not moved',
        `Across every local, limited and Select Bus route, the MTA&rsquo;s average weekday speed was ${mph(last.mph)} in ${monthName(last.m)}, ${pctS(last.yoy)} from a year earlier. The plan&rsquo;s 20% goal applies to its 50 priority corridors; later city releases describe it as covering 175 routes.`],
      ['Free buses are off the table for now',
        'The state budget funded neither free buses nor a smaller pilot. Bus-mounted lane cameras are the plan&rsquo;s fastest-moving piece: 22 of the 25 routes promised for 2026 were running by October.'],
    ];
    $('learned').innerHTML = items.filter(([, b]) => b).map(([h, b]) => `<li><b>${h}</b>${b}</li>`).join('');
  }

  function checksText() {
    const k = D.checks || {}, out = [];
    if (k.level) out.push(`Against the MTA&rsquo;s own segment speeds, on the ${num(k.level.corridors)} corridors where the MTA&rsquo;s stretch is mostly the corridor itself, the tracker&rsquo;s monthly speeds for July to October 2026 ran a median ${absPct(k.level.medianDiff)} ${k.level.medianDiff < 0 ? 'slower' : 'faster'}; ${k.level.within10} of ${k.level.n} corridor-months were within 10%, and the widest gap was ${absPct(Math.max(Math.abs(k.level.min), Math.abs(k.level.max)))}. Steady gaps cancel out in a before-and-after; gaps that shift from month to month by a few points do not, which is one reason small changes read as within normal swings.`);
    if (k.proxy) out.push(`To test the MTA&rsquo;s longer stretches as a stand-in for each corridor&rsquo;s season, the ${k.proxy.n} untouched corridor-directions were measured from July and August to October 2026 both ways: the tracker&rsquo;s change and the MTA stretch&rsquo;s change moved together (correlation ${k.proxy.corr.toFixed(2)}) but differed by a median ${k.proxy.medianAbsGap.toFixed(1)} points. The usual swing is a guide to the season, not an exact one.`);
    if (k.falseAlarms) out.push(`Run on the untouched streets themselves, each tested against the others over every comparison on this page, the reading came out &ldquo;faster&rdquo; or &ldquo;slower&rdquo; ${num(k.falseAlarms.flagged)} times in ${k.falseAlarms.tests}, about one in ${num(Math.round(k.falseAlarms.tests / Math.max(1, k.falseAlarms.flagged)))}${k.falseAlarms.list.length ? ` (${[...new Set(k.falseAlarms.list.map(x => x.street))].map(esc).join(', ')})` : ''}. Some of those streets may have changed for reasons this page doesn&rsquo;t track, but a reading that clears the bar narrowly should be taken as likely, not settled.`);
    const dep = D.projects.flatMap(p => (p.series || []).filter(s => s.compare && s.compare.dependsOn && s.compare.dependsOn.length).map(s => `${esc(p.name)}, ${dirShort(s.label).toLowerCase()}bound`));
    out.push(dep.length ? `Leaving out each untouched street in turn changes ${dep.length === 1 ? 'one reading' : `${dep.length} readings`}: ${dep.join('; ')}.` : 'Leaving out any one untouched street changes no reading.');
    return out.join(' ');
  }

  function method() {
    $('method').innerHTML = `
      <p><strong>The list.</strong> The ${D.projects.length} projects the mayor&rsquo;s office listed on ${ap('2026-12-02', true)} as advanced in 2026, counting Utica and Church avenues separately and Bay Parkway with Cropsey Avenue as one. Facts about each come from the city&rsquo;s releases and the Transportation Department&rsquo;s community board presentations, linked on each project. Where the city&rsquo;s own documents disagree (riders on Flatbush and Linden, the lanes&rsquo; extent on Broadway in Queens), both figures are given. Status is as of ${ap(D.asOf, true)}; a project counts as finished only when the city said so or a news report saw it in use.</p>
      <p><strong>Speeds.</strong> The tracker records the GPS position of every bus in the MTA BusTime feed about a dozen times in each of two six-minute bursts an hour. For each project, the treated street is traced from the MTA&rsquo;s route map (GTFS) between the project&rsquo;s end points, and every position of the listed routes within 35 meters of that line counts. Two positions of the same bus 15 seconds to 3 minutes apart give a reading: distance along the street over time. Stops and lights count. Each hour from 7 a.m. to 7 p.m. gets its own speed, a day needs at least 10 of the 12 hours, and each hour counts equally. Weekdays only, leaving out holidays and days public schools were closed. The archive is complete enough to use from July 1, 2026; readings run through ${ap(D.lastDay, true)}.</p>
      <p><strong>Comparisons.</strong> Where a project changed after July, its speed over a period before the change is set against a period after, as named on each project. A period&rsquo;s speed is the average of its weekdays. The 90% range comes from resampling whole weeks of each period 500 times (a block bootstrap): days in the same week share weather, schedules and incidents, so resampling single days would make the range look tighter than it is. Comparisons during construction describe a street mid-project, not a result.</p>
      <p><strong>Seasons.</strong> Bus speeds rise and fall through the year: buses run fastest in July and August, when schools are out and traffic is lighter, and slow down in the fall. A project measured from summer into fall would look worse than it is; one measured from a slow stretch into a fast one would look better. Each change is handled in three steps. First, &ldquo;usual for those weeks&rdquo;: how the same stretch changed between the same weeks in 2023, 2024 and 2025, before any of this work, from the MTA&rsquo;s Bus Route Segment Speeds (data.ny.gov 58t6-89vi and kufs-yh3x), weekdays 7 a.m. to 7 p.m., with each period&rsquo;s months weighted by its weekdays. The MTA times buses only between a handful of &ldquo;timepoint&rdquo; stops per route, often a mile or more apart, so its stretch usually runs past the project; each project names the stretch used. Second, &ldquo;after the usual swing&rdquo;: the change minus that usual change, in percentage points. Third, a placebo test. Every other corridor on this page where nothing was built, opened or under way during either period (at least 0.4 miles long; shorter ones get too few readings) is put through the same two steps over the same days. The reading is &ldquo;faster than normal swings&rdquo; only when the low end of the project&rsquo;s 90% range, after its usual swing, is above every one of those untouched streets; &ldquo;slower&rdquo; when the high end is below every one; &ldquo;within normal swings&rdquo; otherwise. The season adjustment on its own is not trusted: on untouched streets it leaves a median of ${pts(D.checks.placebo.median)}, not zero, either because this fall was milder than 2023&ndash;25 or because the MTA&rsquo;s longer stretches swing more than the corridors. Comparing against untouched streets treated the same way cancels that shared error.</p>
      <p><strong>Checks.</strong> ${checksText()}</p>
      <p><strong>What this can&rsquo;t rule out.</strong> The MTA revises bus schedules several times a year; a change in service, route pattern or bus stops on a project&rsquo;s routes would show up in its speeds. Camera enforcement on new lanes often starts with a warning period, so early weeks may understate a project. Readings cover 7 a.m. to 7 p.m. as a whole, so a gain concentrated at rush hours is diluted. The MTA&rsquo;s monthly figures include holidays and school breaks that the tracker leaves out. Speeds include time at stops, so a change in how many people board moves them too. Only the treated stretch is measured, not whether delays moved elsewhere on the route, and nothing here measures riders, reliability or effects on other traffic. The archive began July 1, 2026, so projects that changed earlier get no before reading of their own.</p>
      <p><strong>Corridors measured.</strong> ${D.projects.flatMap(p => (p.series || []).filter(s => s.dir === 'fwd').map(s => `${esc(p.name)}: ${esc(s.label.replace(/^(North|South|East|West)bound, /, ''))} (${s.miles.toFixed(2)} mi)`)).join('; ')}. Sixth Avenue&rsquo;s line starts at Grand Street, a block north of Watts; Bay Parkway&rsquo;s at McDonald Avenue; Linden Boulevard&rsquo;s ends at 79th Street, near Conduit Avenue.</p>
      <p><strong>Earlier projects and the network.</strong> Earlier projects come from the MTA&rsquo;s Bus Route Segment Speeds (data.ny.gov 58t6-89vi and kufs-yh3x), as described on <a href="flatbush.html">Up and Down</a>. Network speeds come from MTA Bus Speeds (<a href="https://data.ny.gov/d/r6db-kkzj" target="_blank" rel="noopener">r6db-kkzj</a>).</p>
      <p><strong>Files.</strong> <a href="data/spotlight/lanes.json">lanes.json</a> holds every number on this page. The scripts and the project list with its sources are in <a href="https://github.com/joshgreenman1973/experiments/tree/main/nyc-bus-tracker/scripts/lanes" target="_blank" rel="noopener">scripts/lanes</a>.</p>`;
  }

  function charts() { D.projects.forEach(cardChart); network(); }
  function render() { counts(); learned(); score(); groups(); plan(); policies(); network(); earlier(); method(); }

  $('net-zero').addEventListener('change', e => { zero.net = e.target.checked; network(); });
  let rt;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (D) charts(); }, 150); });
  BC.caution();

  fetch('data/spotlight/lanes.json?v=8').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
    D = d;
    $('edition').innerHTML = `City documents read <b>${ap(D.asOf, true)}</b>. Speeds through <b>${ap(D.lastDay, true)}</b>; MTA network speeds through <b>${monthName(D.network[D.network.length - 1].m)}</b>.`;
    render();
  }).catch(e => {
    $('learned').innerHTML = `<li>The data for this page didn&rsquo;t load (${esc(e.message)}). Try reloading.</li>`;
  });
})();
