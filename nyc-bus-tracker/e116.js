/* Beep Beep Beep: 116th Street spotlight. Reads data/spotlight/e116.json
 * (built by scripts/e116/build_e116.py). Charts come from charts.js. */
(() => {
  'use strict';
  const BC = window.BusCharts;
  const css = getComputedStyle(document.documentElement);
  const C = n => css.getPropertyValue(n).trim();
  const EAST = C('--ours'), WEST = C('--b-Q'), BASE = C('--base');
  const $ = id => document.getElementById(id);
  const f1 = v => (v == null ? '–' : v.toFixed(1));
  const mph = v => (v == null ? '–' : `${v.toFixed(1)} mph`);
  const sgn = v => (Math.abs(v) < 0.05 ? '' : v > 0 ? '+' : '−') + Math.abs(v).toFixed(1);
  const absPct = v => `${Math.abs(v).toFixed(1)}%`;
  const both = (a, b) => (a.toFixed(1) === b.toFixed(1) ? `${mph(a)} in each direction` : `${mph(a)} eastbound and ${mph(b)} westbound`);
  const pctS = v => `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`;
  const ap = (s, y) => BC.apDate(s, y);
  const commas = n => Math.round(n).toLocaleString('en-US');
  const round100 = n => commas(Math.round(n / 100) * 100);
  const WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];
  const num = n => (n < 10 ? WORDS[n] : String(n));
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const MONTH = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const monthName = ym => { const [y, m] = ym.split('-').map(Number); return `${MONTH[m - 1]} ${y}`; };
  const hourWord = h => (h === 0 ? 'midnight' : h === 12 ? 'noon' : h < 12 ? `${h} a.m.` : `${h - 12} p.m.`);
  const zero = {};
  let D;

  const per = k => D.periods.find(p => p.key === k);
  const yoyOf = (dir, seg) => D.mta.yoy.find(y => y.dir === dir && y.segment === seg);

  function learned() {
    const g = D.groups, t = D.trip, ctl = D.trackerControl, s3 = D.stretches[3], s5 = D.stretches[5];
    const m116 = D.routes[0], rk = D.mta.rank;
    const yh = D.mta.yoyHalf;
    const items = [
      ['East 116th has barely moved',
        `Between Fifth Avenue and the end of the run, M116 buses averaged ${both(g.east.E.latest, g.east.W.latest)} over the latest four weeks, against ${mph(g.east.E.summer)} eastbound and ${mph(g.east.W.summer)} westbound in the summer before construction. In the MTA&rsquo;s figures for September and October, the eastern half ran ${absPct(yh.eastE.pct)} ${yh.eastE.pct >= 0 ? 'faster' : 'slower'} eastbound and ${absPct(yh.eastW.pct)} ${yh.eastW.pct >= 0 ? 'faster' : 'slower'} westbound than a year earlier. The city declared the lanes finished on ${ap(D.complete)}; readings from December on will show the finished street.`],
      ['The slowest blocks',
        `From Lexington Avenue to Second Avenue, buses averaged ${mph(s3.E.summer)} eastbound and ${mph(s3.W.summer)} westbound in the summer, and ${mph(s3.E.latest)} and ${mph(s3.W.latest)} in the latest four weeks. That is the clearest case of the &ldquo;less than 4 mph&rdquo; the city described.`],
      ['West 116th is faster',
        `From Manhattan Avenue to Fifth Avenue, where the project put in offset bus lanes too, eastbound buses went from ${mph(g.west.E.summer)} in the summer to ${mph(g.west.E.latest)} in the latest four weeks, while the median Manhattan route in the tracker slowed by ${absPct(ctl.median)}. Westbound held at about ${mph(g.west.W.latest)}. In the MTA&rsquo;s figures for September and October, the western half ran ${absPct(yh.westE.pct)} faster eastbound and ${absPct(yh.westW.pct)} faster westbound than a year earlier; the median Manhattan route changed by ${pctS(D.mta.control.median)}.`],
      ['A slower start westbound',
        `Westbound buses on the first block of 116th, from Pleasant Avenue to First Avenue, slowed from ${mph(s5.W.summer)} in the summer to ${mph(s5.W.latest)} in the latest four weeks. The MTA&rsquo;s segment from Pleasant Avenue to Madison Avenue was ${absPct(yoyOf('W', 'Pleasant Av to Madison Av').pct)} slower in September and October than a year earlier.`],
      ['The whole run',
        `An M116 trip along 116th from Manhattan Avenue to First Avenue took ${f1(t.E.latest)} minutes eastbound in the latest four weeks, against ${f1(t.E.summer)} in the summer. The westbound run from Pleasant Avenue took ${f1(t.W.latest)} minutes, against ${f1(t.W.summer)}.`],
      ['Riders on 116th',
        `The city credits the project with faster trips for more than 70,000 daily riders on 10 routes. That counts everyone who rides those routes anywhere. The M116, the one route that runs the whole street, carried about ${round100(m116.riders)} riders a weekday in ${monthName(D.ridersMonth)}, and by the MTA&rsquo;s figures it is not one of Manhattan&rsquo;s slowest routes: ${rk.rank}th slowest of ${rk.of} in ${monthName(rk.month)}.`],
    ];
    $('learned').innerHTML = items.map(([h, b]) => `<li><b>${h}</b>${b}</li>`).join('');
  }

  function weekly() {
    const pts = key => D.weekly.filter(w => w[key] != null).map(w => ({ d: w.d, v: w[key], note: `Week of ${ap(w.d)}, ${num(w.n)} weekdays` }));
    const common = {
      fmt: (v, full) => (full ? `${v.toFixed(1)} mph` : v.toFixed(1)),
      start: '2026-06-29', end: '2026-12-07', zero: zero.weekly,
      bands: [{ start: D.groundbreaking, end: '2026-12-01', label: 'Construction' }],
      events: [{ date: D.complete, kind: 'network', label: 'City declares the lanes finished' }],
      tipHead: p => `Week of ${ap(p.d)}`,
    };
    const lastV = key => { const p = pts(key); return p.length ? p[p.length - 1].v : null; };
    const series = g => {
      const close = Math.abs(lastV(`${g}E`) - lastV(`${g}W`)) < 0.15;   // end labels would overlap
      return [
        { label: 'Eastbound', color: EAST, points: pts(`${g}E`), gapDays: 15 },
        { label: 'Westbound', color: WEST, points: pts(`${g}W`), gapDays: 15, endLabel: !close },
      ];
    };
    BC.timeChart($('chart-east'), { ...common, title: 'East 116th St, Fifth Av to Pleasant Av', sub: 'mph, M116, weekdays 7 a.m. to 7 p.m.', series: series('east') });
    BC.timeChart($('chart-west'), { ...common, title: 'West 116th St, Manhattan Av to Fifth Av', sub: 'mph, M116, weekdays 7 a.m. to 7 p.m.', series: series('west') });
  }

  function mtaCharts() {
    const s = D.mta.series;
    const mk = key => s[key].filter(x => x.v != null).map(x => ({ d: `${x.m}-15`, v: x.v }));
    const cfg = (half, title) => ({
      title, sub: 'mph, M116, weekdays 7 a.m. to 7 p.m., MTA segment speeds',
      fmt: (v, full) => (full ? `${v.toFixed(2)} mph` : v.toFixed(1)), zero: zero.mta,
      start: '2024-09-15', end: D.mta.months[D.mta.months.length - 1] + '-15',
      bands: [{ start: D.groundbreaking, end: '2026-11-30', label: 'Construction' }],
      tipHead: p => monthName(p.d.slice(0, 7)),
      series: [
        { label: 'Eastbound', color: EAST, points: mk(`${half}E`), gapDays: 40 },
        { label: 'Westbound', color: WEST, points: mk(`${half}W`), gapDays: 40,
          endLabel: Math.abs(mk(`${half}E`).at(-1).v - mk(`${half}W`).at(-1).v) >= 0.12 },
      ],
    });
    BC.timeChart($('chart-mta-east'), cfg('east', 'East 116th: Madison Av to First Av eastbound, Pleasant Av to Madison Av westbound'));
    BC.timeChart($('chart-mta-west'), cfg('west', 'West 116th: Frederick Douglass Blvd to Madison Av'));
    const [A, B] = D.mta.yoyMonths, c = D.mta.control;
    $('mta-copy').innerHTML = `The MTA publishes speeds between timing points on each route a month or so after the month ends; its figures run through ${monthName(D.mta.months[D.mta.months.length - 1])}. Comparing the same months a year apart takes the season out of the comparison, which the tracker&rsquo;s own archive, starting in April 2026, cannot do.`;
    $('mta-note').innerHTML = `Over the same months, from September and October 2025 to September and October 2026, the median speed of the other ${c.n} Manhattan local and Select Bus routes changed by ${pctS(c.median)} (half of them fell between ${pctS(c.p25)} and ${pctS(c.p75)}), by the MTA&rsquo;s route speeds. The M116 as a whole changed by ${pctS(c.m116)}. The MTA&rsquo;s timing points sit at Madison Avenue rather than Fifth, so its east and west halves split the street a block east of the tracker&rsquo;s.`;
    const rows = D.mta.yoy.map(y => {
      const cl = y.pct >= 3 ? 'up' : y.pct <= -3 ? 'down' : '';
      return `<tr${y.dir === 'W' && y.segment.startsWith('Pleasant') ? ' class="grp"' : ''}><td>${y.dir === 'E' ? 'Eastbound' : 'Westbound'}, ${esc(y.segment)}</td><td class="num">${y.miles.toFixed(2)}</td><td class="num">${y.before.toFixed(2)} &rarr; ${y.after.toFixed(2)}</td><td class="num ${cl}">${pctS(y.pct)}</td></tr>`;
    }).join('');
    $('yoy-table').innerHTML = `<thead><tr><th>MTA segment</th><th>Miles</th><th>Sept.&ndash;Oct. 2025 &rarr; 2026, mph</th><th>Change</th></tr></thead><tbody>${rows}</tbody>`;
  }

  function stretchTable() {
    const cell = x => {
      if (!x) return '<td class="num">–</td><td class="num">–</td><td class="num">–</td><td class="num">–</td>';
      const cl = x.ci90[0] > 0 ? 'up' : x.ci90[1] < 0 ? 'down' : '';
      return `<td class="num">${f1(x.summer)}</td><td class="num">${f1(x.fall)}</td><td class="num">${f1(x.latest)}</td><td class="num ${cl}">${sgn(x.change)}<small>${sgn(x.ci90[0])} to ${sgn(x.ci90[1])}</small></td>`;
    };
    const head = `<thead><tr><th>Stretch</th><th>Miles</th><th>Summer</th><th>Construction</th><th>Latest</th><th>Change, mph</th></tr></thead>`;
    const body = dir => {
      const label = dir === 'E' ? 'Eastbound' : 'Westbound';
      const st = D.stretches.filter(s => s[dir]).map(s => `<tr><td>${esc(s.name)}</td><td class="num">${s.miles.toFixed(2)}</td>${cell(s[dir])}</tr>`).join('');
      const g = (name, x) => `<tr><td><b>${name}</b></td><td class="num">${(dir === 'E' ? x.milesE : x.milesW).toFixed(2)}</td>${cell(x[dir])}</tr>`;
      return `<tr class="grp"><td colspan="6"><b>${label}</b></td></tr>${st}${g('West 116th', D.groups.west)}${g('East 116th', D.groups.east)}${g('All of 116th', D.groups.all)}`;
    };
    const t = D.trip;
    $('stretch-table').innerHTML = `${head}<tbody>${body('E')}${body('W')}</tbody>
      <tfoot><tr><td>Minutes along 116th, eastbound</td><td></td><td class="num">${f1(t.E.summer)}</td><td class="num">${f1(t.E.fall)}</td><td class="num">${f1(t.E.latest)}</td><td></td></tr>
      <tr><td>Minutes along 116th, westbound</td><td></td><td class="num">${f1(t.W.summer)}</td><td class="num">${f1(t.W.fall)}</td><td class="num">${f1(t.W.latest)}</td><td></td></tr></tfoot>`;
    $('ctrl-n').textContent = D.trackerControl.n;
    $('ctrl-med').textContent = `${pctS(D.trackerControl.median)} (half of them between ${pctS(D.trackerControl.p25)} and ${pctS(D.trackerControl.p75)}), measured over the whole day`;
  }

  function hourCharts() {
    const hours = Array.from({ length: 16 }, (_, i) => 6 + i);   // 6 a.m. to 10 p.m.; the last hour has too few buses
    for (const [dir, id, label] of [['E', 'chart-hour-e', 'Eastbound, Fifth Av to First Av'], ['W', 'chart-hour-w', 'Westbound, Pleasant Av to Fifth Av']]) {
      const h = D.hourly[dir];
      BC.hourChart($(id), {
        hours, title: label, sub: 'mph, M116, weekdays',
        fmt: (v, full) => (full ? `${v.toFixed(1)} mph` : v.toFixed(1)), zero: zero.mta,
        lines: [
          { label: 'Summer, before construction', color: BASE, width: 1.5, values: h.before },
          { label: 'Latest four weeks', color: dir === 'E' ? EAST : WEST, width: 2.5, values: h.latest },
        ],
      });
    }
    const u = D.under4.E;
    const mh = D.mta.hourEastE;
    const low = Object.entries(mh).filter(([h]) => h >= 7 && h <= 18).sort((a, b) => a[1] - b[1]);
    // longest unbroken run of sub-4-mph hours
    let run = [u[0], u[0]], cur = [u[0], u[0]];
    for (const h of u.slice(1)) { cur = h === cur[1] + 1 ? [cur[0], h] : [h, h]; if (cur[1] - cur[0] > run[1] - run[0]) run = cur; }
    $('hour-note').innerHTML = `Before construction, eastbound buses on East 116th averaged under 4 mph in ${num(u.length)} of the 12 daytime hours, including every hour from ${hourWord(run[0])} to ${hourWord(run[1] + 1)}. In the latest four weeks they were under 4 mph in ${num(Object.entries(D.hourly.E.latest).filter(([h, v]) => h >= 7 && h <= 18 && v < 4).length)}. In the MTA&rsquo;s figures for the eastbound segment from Madison Avenue to First Avenue, September 2025 to June 2026, the slowest hour is ${hourWord(+low[0][0])} to ${hourWord(+low[0][0] + 1)}, at ${low[0][1].toFixed(1)} mph.`;
  }

  function claims() {
    const g = D.groups, s3 = D.stretches[3], m116 = D.routes[0], rk = D.mta.rank;
    const touch = D.routes.filter(r => r.milesPerWeekdayOn116 < 0.5).map(r => r.route);
    const bxm = D.routes.filter(r => r.route.startsWith('BxM') && r.milesPerWeekdayOn116 >= 0.5).map(r => r.route);
    const rows = [
      ['&ldquo;On some sections of 116th Street, buses previously traveled at less than 4 mph.&rdquo;', 'Holds',
        `Lexington Avenue to Second Avenue averaged ${mph(s3.E.summer)} eastbound and ${mph(s3.W.summer)} westbound in the summer, in the tracker. In the MTA&rsquo;s figures, the eastbound segment from Madison Avenue to First Avenue has run at about 4 mph on daytime weekdays since at least 2023 and below it through the middle of the day.`],
      ['&ldquo;No more buses at a walking pace&rdquo; (headline)', 'Not yet measurable',
        `Through ${ap(D.trackerThrough)}, the day before the announcement, Lexington Avenue to Second Avenue still averaged ${mph(s3.E.latest)} eastbound and ${mph(s3.W.latest)} westbound, and East 116th as a whole ${both(g.east.E.latest, g.east.W.latest)}. Readings after the lanes were declared finished will show whether that changes.`],
      ['&ldquo;Improving commutes faster for more than 70,000 daily bus riders across 10 routes&rdquo;', 'Counts riders who ride elsewhere',
        `The 10 routes carried about ${round100(D.ridersTotal)} riders a weekday in ${monthName(D.ridersMonth)} by the MTA&rsquo;s estimates, counting every rider on every part of every route (${round100(D.ridersTotalPrior)} a year earlier). The M116, the only route that runs the length of 116th, carried about ${round100(m116.riders)} and accounts for ${D.m116SharePct}% of bus miles on the street. The ${touch.join(' and ')} barely use 116th; the ${bxm.join(', ').replace(/, ([^,]*)$/, ' and $1')} run on it westbound for a few blocks.`],
      ['&ldquo;The M116, one of Manhattan&rsquo;s slowest bus routes&rdquo;', 'Not by the route&rsquo;s average',
        `Over its whole run, the M116 averaged ${rk.mph.toFixed(1)} mph on daytime weekdays in ${monthName(rk.month)}, ${rk.rank}th slowest of ${rk.of} Manhattan local and Select Bus routes in the MTA&rsquo;s figures. The slowest, the ${rk.slowest[0].route}, averaged ${rk.slowest[0].mph.toFixed(1)} mph. Its run on East 116th is the slow part: about ${f1(g.east.E.latest)} mph in the tracker&rsquo;s latest four weeks, against ${rk.mph.toFixed(1)} for the whole route.`],
    ];
    $('claims').innerHTML = rows.map(([c, v, w]) => `<div class="claim"><p class="q">${c}</p><p class="v">${v}</p><p class="w">${w}</p></div>`).join('');
  }

  function routes() {
    const rows = D.routes.map(r => `<tr><td><a href="route.html?r=${encodeURIComponent(r.route.toUpperCase())}">${r.route}</a></td>
      <td class="num">${r.riders ? commas(r.riders) : '–'}${r.ridersFlagged ? '<small>estimate unstable</small>' : ''}</td>
      <td class="num">${r.milesPerWeekdayOn116.toFixed(1)}</td>
      <td>${r.span ? `${esc(r.span)}${r.dirs.length === 1 ? ', westbound only' : ''}` : 'Crosses 116th; does not run along it'}</td></tr>`).join('');
    $('routes-table').innerHTML = `<thead><tr><th>Route</th><th>Riders per weekday, ${monthName(D.ridersMonth)}</th><th>Bus miles a weekday on 116th</th><th>Where it runs on 116th</th></tr></thead><tbody>${rows}</tbody>`;
    $('routes-copy').innerHTML = `The routes the mayor&rsquo;s office named, with the MTA&rsquo;s rider estimates for each whole route and how much of 116th Street each one actually travels, from the tracker&rsquo;s GPS positions on ${num(D.routeDays)} weekdays in October and November 2026.`;
    $('routes-note').innerHTML = `Rider figures are the MTA&rsquo;s estimates from automatic passenger counters (data.ny.gov fvdm-uavx), average weekday boardings. &ldquo;Estimate unstable&rdquo; marks months when a route&rsquo;s estimate moved far out of line with its fare taps; treat those with care. Bus miles count only travel along 116th between Manhattan Avenue and Pleasant Avenue.`;
    $('rider-claims').innerHTML = 'How the official rider count has changed: ' + D.riderClaims.map(c => `${c.url ? `<a href="${c.url}" target="_blank" rel="noopener">${c.source}</a>` : c.source} (${c.date.length > 7 ? ap(c.date, true) : monthName(c.date)}): ${esc(c.figure)}`).join('; ') + '.';
  }

  function method() {
    const P = D.periods;
    $('method').innerHTML = `
      <p><strong>Positions.</strong> The tracker records the GPS position of every bus in the MTA BusTime feed about a dozen times in each of two six-minute bursts an hour, 6 a.m. to 11 p.m. Eastern. The raw snapshots are archived on the project&rsquo;s <code>bus-data</code> branch. For this page, every position on and around 116th Street, and every M116 position, was pulled from every day from April 28 to ${ap(D.trackerThrough, true)}.</p>
      <p><strong>Speed along the street.</strong> Each position is placed on a line along 116th Street through its intersections from Manhattan Avenue to Pleasant Avenue; positions more than 35 meters from it are ignored, so buses on the cross avenues count only while they are on 116th. Two positions of the same bus 15 seconds to 3 minutes apart give a reading: the distance traveled along 116th over the time between the two GPS timestamps. A reading that spans two stretches is split between them by distance. Time a bus spends at a stop or a light counts, so speeds include stops. Buses on layover and readings above 49 mph are dropped. Eastbound M116 buses turn north on First Avenue; westbound buses start on Pleasant Avenue and join 116th there.</p>
      <p><strong>Days and hours.</strong> Weekdays only, leaving out holidays and weekdays when public schools were closed, and only days on which at least 10 of the 12 hours from 7 a.m. to 7 p.m. were caught. Within a period each of the 12 hours counts equally. The periods: ${P.map(p => `${p.label.toLowerCase().replace(/, sept.*$/, '')}, ${ap(p.start)} to ${ap(p.end)} (${p.days} weekdays)`).join('; ')}. The 90% ranges come from resampling those days 500 times. The tracker&rsquo;s archive caught too few hours of most days before July to use. Because summer traffic is lighter, changes from the summer are set beside the change on other Manhattan routes over the same days, from the tracker&rsquo;s route histories (all hours, 6 a.m. to 11 p.m.).</p>
      <p><strong>The MTA&rsquo;s numbers.</strong> MTA Bus Route Segment Speeds (data.ny.gov <a href="https://data.ny.gov/d/58t6-89vi" target="_blank" rel="noopener">58t6-89vi</a> for 2023 and 2024, <a href="https://data.ny.gov/d/kufs-yh3x" target="_blank" rel="noopener">kufs-yh3x</a> from 2025), M116, weekdays 7 a.m. to 7 p.m., weighted by trips. None of the six segments used changed length over the period. Route-wide speeds for every Manhattan local and Select Bus route come from MTA Bus Speeds (<a href="https://data.ny.gov/d/r6db-kkzj" target="_blank" rel="noopener">r6db-kkzj</a>), weekdays 7 a.m. to 7 p.m., miles over hours.</p>
      <p><strong>The project.</strong> The Transportation Department presented the design to Community Board 10 in June 2025 (offset bus lanes on 116th from Manhattan Avenue to Fifth Avenue, a bus queue-jump signal at Adam Clayton Powell Jr. Boulevard) and to Community Board 11 in June 2026 (24-hour curbside and offset bus lanes from Fifth Avenue to Pleasant Avenue, queue-jump signals at Madison and Lexington avenues). The city broke ground on ${ap(D.groundbreaking, true)}, and announced on ${ap(D.complete, true)} that the work was finished. No public source gives the dates when individual blocks were painted or the signals switched on, so this page doesn&rsquo;t try to date them.</p>
      <p><strong>What this can and can&rsquo;t say.</strong> These are before-and-during comparisons, so they cannot separate the project from anything else that changed on 116th Street over the same months. The tracker&rsquo;s readings run through the day before the announcement; the effect of the finished lanes will show up only in readings from December on.</p>
      <p><strong>Files.</strong> <a href="data/spotlight/e116.json">e116.json</a> holds every number on this page. The scripts that build it are in <a href="https://github.com/joshgreenman1973/experiments/tree/main/nyc-bus-tracker/scripts/e116" target="_blank" rel="noopener">scripts/e116</a>.</p>`;
  }

  function render() { learned(); weekly(); mtaCharts(); stretchTable(); hourCharts(); claims(); routes(); method(); }

  document.querySelectorAll('[data-zero]').forEach(cb => cb.addEventListener('change', () => { zero[cb.dataset.zero] = cb.checked; weekly(); mtaCharts(); hourCharts(); }));
  let rt;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (D) { weekly(); mtaCharts(); hourCharts(); } }, 150); });
  BC.caution();

  fetch('data/spotlight/e116.json?v=1').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
    D = d;
    $('edition').innerHTML = `Tracker data through <b>${ap(D.trackerThrough, true)}</b>. MTA segment speeds through <b>${monthName(D.mta.months[D.mta.months.length - 1])}</b>.`;
    render();
  }).catch(e => {
    $('learned').innerHTML = `<li>The data for this page didn&rsquo;t load (${esc(e.message)}). Try reloading.</li>`;
  });
})();
