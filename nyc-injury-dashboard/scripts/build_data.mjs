// Downloads the SPARCS injury counts the dashboard shows and saves them to data.json.
// The page used to run these 32 state queries in every visitor's browser, which took a
// minute or more. The yearly files don't change once published, so run this only when
// the state adds a year (add its ID to DATASETS in index.html first):
//   node nyc-injury-dashboard/scripts/build_data.mjs
import fs from 'fs';
import vm from 'vm';
const dir = new URL('..', import.meta.url);
const html = fs.readFileSync(new URL('index.html', dir), 'utf8');
// Use the page's own dataset IDs, category maps and query builders so the two can't drift.
const start = html.indexOf('const DATASETS'), end = html.indexOf('async function loadData');
if (start < 0 || end < 0) throw new Error('markers not found in index.html');
const ctx = { fetch, setTimeout, encodeURIComponent, console };
vm.createContext(ctx);
vm.runInContext(html.slice(start, end) + '\nthis.api={DATASETS,CCS_YEARS,CCS_TO_CATEGORY,ccsrToCategory,normBorough,normAge,normED,fetchJSON,qMainCCS,qMainCCSR,qHospCCS,qHospCCSR};', ctx);
const a = ctx.api;
const years = Object.keys(a.DATASETS).map(Number).sort();
const out = { built: new Date().toISOString().slice(0, 10), main: [], hospitals: [] };
await Promise.all(years.map(async (y) => {
  const id = a.DATASETS[y], ccs = a.CCS_YEARS.has(y);
  const [main, hosp] = await Promise.all([
    a.fetchJSON(ccs ? a.qMainCCS(id, y) : a.qMainCCSR(id)),
    a.fetchJSON(ccs ? a.qHospCCS(id) : a.qHospCCSR(id)),
  ]);
  if (!main.length || !hosp.length) throw new Error(`${y}: the state returned no rows`);
  const m = new Map();
  for (const r of main) {
    const code = ccs ? r.ccs_diagnosis_code : r.ccsr_diagnosis_code;
    const k = JSON.stringify([y, ccs ? (a.CCS_TO_CATEGORY[code] || 'Other Injuries') : a.ccsrToCategory(code),
      a.normBorough(r.hospital_county), a.normAge(r.age_group || r.age), a.normED(r.emergency_department_indicator)]);
    m.set(k, (m.get(k) || 0) + (parseInt(r.cnt) || 0));
  }
  for (const [k, n] of m) out.main.push([...JSON.parse(k), n]);
  for (const r of hosp) out.hospitals.push([y, r.facility_name ?? null, a.normBorough(r.hospital_county), parseInt(r.cnt) || 0]);
  const s1 = main.reduce((s, r) => s + +r.cnt, 0), s2 = hosp.reduce((s, r) => s + +r.cnt, 0);
  console.log(y, 'rows', main.length, 'discharges', s1, 'by hospital', s2);
  if (s1 !== s2) throw new Error(`${y}: totals disagree (${s1} vs ${s2})`);
}));
out.main.sort((x, y) => x[0] - y[0]); out.hospitals.sort((x, y) => x[0] - y[0]);
fs.writeFileSync(new URL('data.json', dir), JSON.stringify(out));
