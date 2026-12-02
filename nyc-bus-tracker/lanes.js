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
      for (const s of cmp) {
        const c = s.compare;
        const bg = c.background ? ` Other ${p.borough} routes changed ${pctS(c.background.median)} over the same days, so the net change is <b>${pctS(c.net)}</b>.` : '';
        parts.push(`<p><b>${esc(s.label)}:</b> <span class="big">${mph(c.before)} to ${mph(c.after)}</span>, <span class="big ${upDown(c.pct)}">${pctS(c.pct)}</span> (90% range ${signed(c.ci90[0])} to ${signed(c.ci90[1])} mph).${bg}</p>`);
      }
      parts.push(`<p class="sub">Compares ${esc(p.compareLabel || 'the two periods')}: ${cmp[0].compare.beforeDays} and ${cmp[0].compare.afterDays} weekdays.</p>`);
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
      series: ser.map((s, i) => ({ label: s.label, color: DIRCOL[i], gapDays: 15, endLabel: !(close && i === 1),
        points: s.weekly.map(w => ({ d: w.d, v: w.v, note: `${esc(s.label)}, ${num(w.n)} weekdays` })) })),
    });
    const keys = ser.length === 2 ? ser.map((s, i) => `<span><i class="sw d${i}"></i><b>${esc(s.label)}</b></span>`) : [];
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
    const rows = ORDER.flatMap(st => D.projects.filter(p => p.status === st)).map(p => {
      const s = p.summary;
      const cmp = (p.series || []).filter(x => x.compare);
      const measured = s ? `<td class="num ${upDown(s.pct)}">${pctS(s.pct)}<small>${esc(shortWindow(p))}</small></td><td class="num ${upDown(s.net)}">${s.net == null ? '–' : pctS(s.net)}</td>`
        : `<td class="num">–<small>${p.nowMph != null ? `now ${mph(p.nowMph)}` : 'nothing to measure'}</small></td><td class="num">–</td>`;
      return `<tr><td class="nm"><a href="#p-${p.id}">${esc(p.name)}</a><small>${esc(p.borough)}</small></td>
        <td><span class="chip ${p.status}">${{ building: 'Building' }[p.status] || STATUS[p.status][0]}</span></td>
        <td class="num">${p.riders && p.riders.n ? commas(p.riders.n) : '–'}</td>${measured}</tr>`;
    }).join('');
    $('score').innerHTML = `<thead><tr><th>Project</th><th>Status</th><th>Riders (city)</th><th>Change</th><th>Net</th></tr></thead><tbody>${rows}</tbody>`;
  }
  const shortWindow = p => ({ e116: 'late construction vs. summer', flatbush: 'since opening vs. late construction', tremont: 'since opening vs. summer' }[p.id]
    || (p.status === 'building' ? 'during construction' : ''));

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
      title: 'Average weekday bus speed, every local, limited and Select Bus route', sub: 'mph, 7 a.m. to 7 p.m., MTA',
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
    const items = [
      [`${D.projects.length} projects, ${num(D.projects.filter(p => p.status === 'open').length)} finished`,
        `The mayor&rsquo;s office listed ${D.projects.length} bus projects it advanced in 2026. ${cap(num(D.projects.filter(p => p.status === 'open').length))} are open, ${num(D.projects.filter(p => p.status === 'building').length)} are under construction, ${num(D.projects.filter(p => p.status === 'stalled').length)} have stalled and ${num(D.projects.filter(p => p.status === 'planned').length)} are still plans.`],
      ['The busway works so far',
        tc.length === 2 ? `On the Tremont Avenue busway, the Bx36 went from ${mph(tc[0].before)} to ${mph(tc[0].after)} eastbound and from ${mph(tc[1].before)} to ${mph(tc[1].after)} westbound once it took effect on Sept. 19: ${absPct(tc[0].pct)} and ${absPct(tc[1].pct)} faster than before construction, while other Bronx routes slowed slightly. It is the one finished 2026 project with a clean before-and-after reading. ${tc[1].net >= 20 && tc[0].net < 20 ? 'Westbound beat the plan&rsquo;s 20% goal; eastbound fell short of it.' : ''}` : 'Tremont Avenue&rsquo;s busway has too few readings so far.'],
      ['Flatbush got faster at once',
        fc.length ? `Buses on Flatbush Avenue between Livingston Street and Grand Army Plaza ran ${fc.map(c => absPct(c.pct)).join(' and ')} faster, southbound and northbound, in the weeks after the center lanes opened than in the last four weeks of construction. That compares with a torn-up street, not with Flatbush before 2026.` : ''],
      ['Most results are not in',
        `Fordham Road, Bay Parkway and DeKalb Avenue are mid-construction; Ninth Avenue&rsquo;s finish has not been announced; 34th Street&rsquo;s busway has not started; Victory Boulevard&rsquo;s lanes were halted by a court. The plan promises performance data six to 12 months after each project is finished, and none has been published.`],
      ['The network has not moved',
        `Across every local, limited and Select Bus route, the MTA&rsquo;s average weekday speed was ${mph(last.mph)} in ${monthName(last.m)}, ${pctS(last.yoy)} from a year earlier. The plan&rsquo;s 20% goal applies to its 50 priority corridors; later city releases describe it as covering 175 routes.`],
      ['Free buses are off the table for now',
        'The state budget funded neither free buses nor a smaller pilot. Bus-mounted lane cameras are the plan&rsquo;s fastest-moving piece: 22 of the 25 routes promised for 2026 were running by October.'],
    ];
    $('learned').innerHTML = items.filter(([, b]) => b).map(([h, b]) => `<li><b>${h}</b>${b}</li>`).join('');
  }

  function method() {
    $('method').innerHTML = `
      <p><strong>The list.</strong> The ${D.projects.length} projects the mayor&rsquo;s office listed on ${ap('2026-12-02', true)} as advanced in 2026, counting Utica and Church avenues separately and Bay Parkway with Cropsey Avenue as one. Facts about each come from the city&rsquo;s releases and the Transportation Department&rsquo;s community board presentations, linked on each project. Where the city&rsquo;s own documents disagree (riders on Flatbush and Linden, the lanes&rsquo; extent on Broadway in Queens), both figures are given. Status is as of ${ap(D.asOf, true)}; a project counts as finished only when the city said so or a news report saw it in use.</p>
      <p><strong>Speeds.</strong> The tracker records the GPS position of every bus in the MTA BusTime feed about a dozen times in each of two six-minute bursts an hour. For each project, the treated street is traced from the MTA&rsquo;s route map (GTFS) between the project&rsquo;s end points, and every position of the listed routes within 35 meters of that line counts. Two positions of the same bus 15 seconds to 3 minutes apart give a reading: distance along the street over time. Stops and lights count. Each hour from 7 a.m. to 7 p.m. gets its own speed, a day needs at least 10 of the 12 hours, and each hour counts equally. Weekdays only, leaving out holidays and days public schools were closed. The archive is complete enough to use from July 1, 2026; readings run through ${ap(D.lastDay, true)}.</p>
      <p><strong>Comparisons.</strong> Where a project changed after July, its speed over a period before the change is set against a period after, as named on each project. The 90% range comes from resampling the days in each period 500 times; a range that crosses zero is within day-to-day noise. &ldquo;Net&rdquo; subtracts the median change, over the same days, for the borough&rsquo;s other local, limited and Select Bus routes in the tracker (whole-route, whole-day speeds). Construction-period comparisons describe a street mid-project, not a result.</p>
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

  fetch('data/spotlight/lanes.json?v=2').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
    D = d;
    $('edition').innerHTML = `City documents read <b>${ap(D.asOf, true)}</b>. Speeds through <b>${ap(D.lastDay, true)}</b>; MTA network speeds through <b>${monthName(D.network[D.network.length - 1].m)}</b>.`;
    render();
  }).catch(e => {
    $('learned').innerHTML = `<li>The data for this page didn&rsquo;t load (${esc(e.message)}). Try reloading.</li>`;
  });
})();
