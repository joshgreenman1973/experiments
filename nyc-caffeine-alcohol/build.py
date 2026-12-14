"""Builds data.json for the caffeine vs. alcohol page.

Run:  CENSUS_API_KEY=... python3 build.py
Every figure on the page comes from data.json. See methodology.md.
"""
import csv, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, datetime

KEY = os.environ.get('CENSUS_API_KEY') or sys.exit('Set CENSUS_API_KEY')
COUNTIES = {'005': 'Bronx', '047': 'Brooklyn', '061': 'Manhattan', '081': 'Queens', '085': 'Staten Island'}
UA = {'User-Agent': 'Mozilla/5.0'}


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 404 or i == tries - 1:
                raise RuntimeError(f'HTTP {e.code} from {url.split("?")[0]}') from None
        except urllib.error.URLError:
            if i == tries - 1:
                raise RuntimeError(f'No answer from {url.split("?")[0]}') from None
        time.sleep(3)


def census(ds, params, year=2022):
    return json.loads(get(f'https://api.census.gov/data/{year}/{ds}?' + urllib.parse.urlencode(params + [('key', KEY)])))


# ---------------------------------------------------------------- sales, 2022
ALC_ON, ALC_STORE = ['7000050000'], ['5000300000']
NONALC = ['7000025006', '7000025012', '7000025018', '7000025024', '7000025033']
# code, name, channel, alcohol product lines, count prepared nonalcoholic drinks?
TYPES = [
    ('722410', 'Bars and nightclubs', 'out', ALC_ON, True),
    ('722511', 'Full-service restaurants', 'out', ALC_ON, True),
    ('722513', 'Limited-service restaurants', 'out', ALC_ON, True),
    ('722515', 'Coffee and snack shops', 'out', ALC_ON, True),
    ('71', 'Arenas, theaters, clubs and other venues', 'venue', ALC_ON, False),
    ('722310', 'Concession and food service contractors', 'venue', ['7000055009'], False),
    ('721110', 'Hotels', 'venue', ALC_ON, False),
    ('722320', 'Caterers', 'venue', ['7000060015', '7000055009'] + ALC_ON, False),
    ('445320', 'Liquor stores', 'store', ALC_STORE, False),
    ('445110', 'Supermarkets and delis', 'store', ALC_STORE, False),
    ('445131', 'Convenience stores', 'store', ALC_STORE, False),
    ('457110', 'Gas stations with stores', 'store', ALC_STORE, False),
    ('456110', 'Pharmacies', 'store', ALC_STORE, False),
    ('455211', 'Warehouse clubs', 'store', ALC_STORE, False),
]


def sales():
    rows = []
    for code, name, ch, lines, na in TYPES:
        st = census('ecnnapcsind', [('get', 'NAPCS2022,NAPCSDOL,NAPCSDOL_F,NAPCSDOL_CV'), ('for', 'state:36'), ('NAICS2022', code)])
        d = {r[0]: (float(r[1]), r[2], float(r[3] or 0)) for r in st[1:]}
        total = d['0000000000'][0]
        co = census('ecnbasic', [('get', 'ESTAB,RCPTOT,RCPTOT_F'), ('for', 'county:' + ','.join(COUNTIES)), ('in', 'state:36'), ('NAICS2022', code)])
        city, withheld, seen = 0, [], set()
        for r in co[1:]:
            c = r[-1]
            if c in seen: raise RuntimeError(f'{code}: more than one row for county {c}')
            seen.add(c)
            if r[2] == 'D': withheld.append(COUNTIES[c])
            else: city += int(r[1])
        withheld += [COUNTIES[c] for c in COUNTIES if c not in seen]
        if lines[0] not in d or d[lines[0]][1] == 'D': raise RuntimeError(f'{code}: alcohol line missing or withheld')
        alc = sum(d[l][0] for l in lines if l in d)
        se = sum((d[l][0] * d[l][2] / 100) ** 2 for l in lines if l in d) ** .5
        row = dict(code=code, name=name, channel=ch, city_sales=city * 1000, withheld=withheld,
                   state_sales=total * 1000, state_alcohol=alc * 1000,
                   alcohol_share=alc / total, alcohol=city * 1000 * alc / total, alcohol_se=city * 1000 * se / total)
        if na:
            n = sum(d[l][0] for l in NONALC if l in d)
            row.update(nonalc_share=n / total, nonalc=city * 1000 * n / total)
            row['nonalc_withheld_lines'] = [l for l in NONALC if l in d and d[l][1] == 'D']
        rows.append(row)
        print(f"{name:44} city ${city/1e3:9,.0f}M  alcohol {row['alcohol_share']:6.2%} ${row['alcohol']/1e6:7,.0f}M"
              f"  nonalc ${row.get('nonalc', 0)/1e6:6,.0f}M  withheld {withheld} {row.get('nonalc_withheld_lines','')}")
    return rows


def home_coffee():
    hh = int(census('acs/acs1', [('get', 'B11001_001E'), ('for', 'place:51000'), ('in', 'state:36')])[1][0])
    s = json.loads(get('https://api.bls.gov/publicAPI/v1/timeseries/data/CXUCOFFEELB0101M'))['Results']['series'][0]['data']
    v = {x['year']: float(x['value']) for x in s}
    return dict(households=hh, per_household=v['2022'], total=hh * v['2022'])


# ---------------------------------------------------------------- jobs
JOBS = {'722410': 'bars', '722515': 'coffee', '445310': 'liquor', '445320': 'liquor', '722511': 'full'}


def jobs():
    out = {k: [] for k in ('bars', 'coffee', 'liquor', 'full')}
    for y in range(2014, 2026):
        t = {}
        for c in COUNTIES:
            for r in csv.DictReader(io.StringIO(get(f'https://data.bls.gov/cew/data/api/{y}/a/area/36{c}.csv'))):
                if r['own_code'] == '5' and r['industry_code'] in JOBS:
                    d = t.setdefault(JOBS[r['industry_code']], dict(places=0, jobs=0, wages=0, withheld=[]))
                    d['places'] += int(r['annual_avg_estabs'])
                    if r['disclosure_code'] == 'N': d['withheld'].append(COUNTIES[c])
                    else:
                        d['jobs'] += int(r['annual_avg_emplvl']); d['wages'] += int(r['total_annual_wages'])
        for k in out:
            out[k].append(dict(year=y, **t[k]))
        print(y, {k: (t[k]['jobs'], t[k]['withheld']) for k in t})
    return out


# ---------------------------------------------------------------- taxable sales
def taxable():
    q = ("select sales_tax_year,naics_industry_group,sum(taxable_sales_and_purchases) as s,count(*) as n "
         "where naics_industry_group in ('7224','4453') and jurisdiction='NY CITY' "
         "group by sales_tax_year,naics_industry_group order by sales_tax_year")
    out = {'7224': [], '4453': []}
    for r in json.loads(get('https://data.ny.gov/resource/ny73-2j3u.json?$query=' + urllib.parse.quote(q))):
        if int(r['n']) == 4: out[r['naics_industry_group']].append([r['sales_tax_year'], round(float(r['s']))])
        else: print('left out incomplete tax year', r)
    return dict(bars=out['7224'], liquor=out['4453'])


# ---------------------------------------------------------------- opening hours
COF = re.compile(r"coffee|caf[eé]|espresso|starbucks|dunkin|roaster|\btea\b|matcha|boba|blank street|joe & the juice|gregorys|bluestone|birch|paris baguette|le pain", re.I)
NOT = re.compile(r"\bbar\b|pub|tavern|wine|restaurant|grill", re.I)


def hours():
    d = json.loads(get('https://joshgreenman1973.github.io/nyc-open-sign/data.json'))
    cof = [p for p in d['p'] if p[2] == 0 and COF.search(p[4]) and not NOT.search(p[4])]
    bars = [p for p in d['p'] if p[2] == 1]
    if len(cof) < 800 or len(bars) < 600: raise RuntimeError('too few places with hours')

    def curve(P):
        n = [0] * 336
        for p in P:
            s = d['s'][p[3]]
            for i in range(336):
                m = i * 30
                if any(a <= x < b for x in (m, m + 10080) for a, b in zip(s[::2], s[1::2])): n[i] += 1
        return n
    return dict(generated=d.get('generated') or d.get('g'), keys=[k for k in d if k not in 'ps'],
                coffee_n=len(cof), bars_n=len(bars), coffee=curve(cof), bars=curve(bars))


if __name__ == '__main__':
    out = dict(built=datetime.date.today().isoformat(), sales=sales(), home=home_coffee(), jobs=jobs(), tax=taxable(), hours=hours())
    a = {c: sum(r['alcohol'] for r in out['sales'] if r['channel'] == c) for c in ('out', 'venue', 'store')}
    lo = next(r['nonalc'] for r in out['sales'] if r['code'] == '722515')
    hi = sum(r.get('nonalc', 0) for r in out['sales'])
    out['totals'] = dict(alcohol=a, alcohol_total=sum(a.values()),
                         alcohol_se=sum(r['alcohol_se'] ** 2 for r in out['sales']) ** .5,
                         coffee_out_low=lo, coffee_out_high=hi, coffee_home=out['home']['total'],
                         coffee_low=lo + out['home']['total'], coffee_high=hi + out['home']['total'])
    assert 5e9 < out['totals']['alcohol_total'] < 12e9
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json'), 'w'), separators=(',', ':'))
    print(json.dumps(out['totals'], indent=1)); print(out['tax']); print(out['hours']['generated'], out['hours']['keys'], out['hours']['coffee_n'], out['hours']['bars_n'])
