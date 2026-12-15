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
SERVED, TAKEHOME = ['7000050000'], ['5000300000']
BOTH = SERVED + TAKEHOME
PREPARED = ['7000025006', '7000025012', '7000025018', '7000025024', '7000025033']
BOTTLED = ['5000250000']
ALL = list(COUNTIES)
OUTER = [c for c in ALL if c != '061']
# name, channel, share taken from these business types, city sales from [(type, counties)],
# alcohol product lines, count prepared drinks without alcohol?, geography of the share
TYPES = [
    ('Bars and nightclubs', 'out', ['722410'], [('722410', ALL)], BOTH, True, 'NY'),
    ('Full-service restaurants', 'out', ['722511'], [('722511', ALL)], BOTH, True, 'NY'),
    ('Limited-service restaurants', 'out', ['722513'], [('722513', ALL)], BOTH, True, 'NY'),
    ('Coffee and snack shops', 'out', ['722515'], [('722515', ALL)], BOTH, True, 'NY'),
    ('Arenas, theaters, gyms and other venues', 'venue', ['71'], [('71', ALL)], BOTH, False, 'NY'),
    ('Concession and food service contractors', 'venue', ['722310'], [('722310', ALL)], ['7000055009'] + SERVED, False, 'NY'),
    # outside Manhattan, hotel sales are withheld; all lodging is published and is nearly all hotels
    ('Hotels', 'venue', ['721110'], [('721110', ['061']), ('721', OUTER)], BOTH, False, 'NY'),
    ('Caterers', 'venue', ['722320'], [('722320', ALL)], ['7000060015', '7000055009'] + BOTH, False, 'NY'),
    ('Social and civic clubs', 'venue', ['813410'], [('813410', ALL)], BOTH, False, 'NY'),
    ('Movie theaters', 'venue', ['512131'], [('512131', ALL)], BOTH, False, 'US'),
    ('Liquor stores', 'store', ['445320'], [('445320', ALL)], BOTH, False, 'NY'),
    ('Supermarkets and delis', 'store', ['445110'], [('445110', ALL)], BOTH, False, 'NY'),
    # vending is included because convenience stores alone are withheld in two boroughs
    ('Convenience stores and vending', 'store', ['445131', '445132'], [('44513', ALL)], BOTH, False, 'NY'),
    # Manhattan clubs and department stores are withheld; only its other general stores are counted
    ('Warehouse clubs and general stores', 'store', ['455110', '455211', '455219'], [('455', OUTER)], BOTH, False, 'NY'),
    ('General stores in Manhattan', 'store', ['455219'], [('455219', ['061'])], BOTH, False, 'NY'),
    ('Gas stations with stores', 'store', ['457110'], [('457110', ALL)], BOTH, False, 'NY'),
    ('Pharmacies', 'store', ['456110'], [('456110', ALL)], BOTH, False, 'NY'),
    ('Specialty food shops', 'store', ['4452'], [('4452', ALL)], BOTH, False, 'NY'),
]
# businesses with no employees: name, nonemployer code, business types the share comes from
SELF = [
    ('Bars', '7224', ['722410'], 'NY'), ('Full-service restaurants', '722511', ['722511'], 'NY'),
    ('Coffee and snack shops', '722515', ['722515'], 'NY'), ('Carts, trucks and caterers', '7223', ['722330'], 'US'),
    ('Liquor stores', '4453', ['445320'], 'NY'), ('Grocery and convenience stores', '4451', ['445110', '445131', '445132'], 'NY'),
]
_cache = {}


def products(code, geo):
    """{product line: (sales, flag, sampling error %)} in $1,000s"""
    if (code, geo) not in _cache:
        g = 'state:36' if geo == 'NY' else 'us:1'
        r = census('ecnnapcsind', [('get', 'NAPCS2022,NAPCSDOL,NAPCSDOL_F,NAPCSDOL_CV'), ('for', g), ('NAICS2022', code)])
        _cache[code, geo] = {x[0]: (float(x[1]), x[2], float(x[3] or 0)) for x in r[1:]}
    return _cache[code, geo]


def share(codes, lines, geo):
    """(share of sales, standard error, lines withheld)"""
    tot = sum(products(c, geo)['0000000000'][0] for c in codes)
    v = [products(c, geo)[l] + (f'{c}:{l}',) for c in codes for l in lines if l in products(c, geo)]
    return (sum(x[0] for x in v) / tot, sum((x[0] * x[2] / 100) ** 2 for x in v) ** .5 / tot, [x[3] for x in v if x[1] == 'D'])


def city_sales(code, counties):
    r = census('ecnbasic', [('get', 'RCPTOT,RCPTOT_F'), ('for', 'county:' + ','.join(COUNTIES)), ('in', 'state:36'), ('NAICS2022', code)])
    rows = {}
    for x in r[1:]:
        if x[-1] in rows: raise RuntimeError(f'{code}: more than one row for county {x[-1]}')
        rows[x[-1]] = x
    ok = [c for c in counties if c in rows and rows[c][1] != 'D']
    return sum(int(rows[c][0]) for c in ok) * 1000, [COUNTIES[c] for c in counties if c not in ok]


def sales():
    out = []
    for name, ch, codes, parts, lines, na, geo in TYPES:
        city, withheld = 0, []
        for code, counties in parts:
            v, w = city_sales(code, counties); city += v; withheld += w
        a, se, hid = share(codes, lines, geo)
        row = dict(name=name, channel=ch, codes=codes, city_sales=city, withheld=withheld, geo=geo,
                   alcohol_share=a, alcohol=city * a, alcohol_se=city * se, lines_withheld=hid)
        if na:
            n, _, nh = share(codes, PREPARED, geo); row.update(nonalc_share=n, nonalc=city * n, nonalc_withheld=nh)
        if ch == 'store':
            row['bottled'] = city * share(codes, BOTTLED, geo)[0]
        out.append(row)
        print(f"{name:42} ${city/1e6:9,.0f}M  {a:7.2%} alcohol ${row['alcohol']/1e6:7,.1f}M (se {row['alcohol_se']/1e6:.0f})"
              f"  prepared ${row.get('nonalc', 0)/1e6:6,.0f}M  bottled ${row.get('bottled', 0)/1e6:6,.0f}M  withheld {withheld} {hid}")
    return out


def self_employed():
    out = []
    for name, code, codes, geo in SELF:
        r = census('nonemp', [('get', 'NESTAB,NRCPTOT'), ('for', 'county:' + ','.join(COUNTIES)), ('in', 'state:36'), ('NAICS2022', code), ('LFO', '001')])
        if len(r) != 6: raise RuntimeError(f'nonemployer {code}: expected five counties')
        city, n = sum(int(x[1]) for x in r[1:]) * 1000, sum(int(x[0]) for x in r[1:])
        a, p = share(codes, BOTH, geo)[0], share(codes, PREPARED, geo)[0]
        out.append(dict(name=name, code=code, sellers=n, city_sales=city, alcohol=city * a, nonalc=city * p if code.startswith('722') else 0))
        print(f"  no employees: {name:32} {n:6,} sellers ${city/1e6:6,.0f}M  alcohol ${city*a/1e6:5,.1f}M  prepared ${out[-1]['nonalc']/1e6:5,.1f}M")
    return out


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


# jobs tied to each drink: city jobs in each business type x the drink's share of that type's sales
JOB_PARTS = {'Hotels': [('721', ALL)], 'General stores in Manhattan': [('455', ['061'])]}  # where the job count needs a broader category


def job_split(sales_rows, home_total, year=2025):
    q = {}
    for c in COUNTIES:
        for r in csv.DictReader(io.StringIO(get(f'https://data.bls.gov/cew/data/api/{year}/a/area/36{c}.csv'))):
            if r['own_code'] == '5': q[r['industry_code'], c] = None if r['disclosure_code'] == 'N' else int(r['annual_avg_emplvl'])
    rows = []
    for (name, ch, _, parts, *_), s in zip(TYPES, sales_rows):
        assert name == s['name']
        cells = [(c, q.get((code, c))) for code, cs in JOB_PARTS.get(name, parts) for c in cs]
        n = sum(v for _, v in cells if v is not None)
        rows.append(dict(name=name, channel=ch, jobs=n, withheld=[COUNTIES[c] for c, v in cells if v is None],
                         alcohol=n * s['alcohol_share'], nonalc=n * s.get('nonalc_share', 0)))
        print(f"  jobs {name:42} {n:8,}  alcohol {rows[-1]['alcohol']:8,.0f}  prepared {rows[-1]['nonalc']:8,.0f}  withheld {rows[-1]['withheld']}")
    by = {r['name']: r for r in rows}
    grocer = next(s for s in sales_rows if s['name'] == 'Supermarkets and delis')
    home = home_total / grocer['city_sales'] * by['Supermarkets and delis']['jobs']
    shops, alc = by['Coffee and snack shops']['nonalc'], sum(r['alcohol'] for r in rows)
    other = sum(r['nonalc'] for r in rows) - shops
    whole = [by[k] for k in ('Bars and nightclubs', 'Liquor stores')]
    ws = [q.get(('4248', c)) for c in COUNTIES]
    return dict(year=year, rows=rows, alcohol=alc, coffee_shops=shops, coffee_home=home, other_prepared=other,
                coffee_low=shops + home, coffee_high=shops + home + other,
                alcohol_whole=alc + sum(r['jobs'] - r['alcohol'] for r in whole),
                coffee_whole_low=by['Coffee and snack shops']['jobs'] + home, coffee_whole_high=by['Coffee and snack shops']['jobs'] + home + other,
                wholesalers=sum(v for v in ws if v is not None), wholesalers_withheld=[n for n, v in zip(COUNTIES.values(), ws) if v is None])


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
    out = dict(built=datetime.date.today().isoformat(), sales=sales(), self=self_employed(), home=home_coffee(), jobs=jobs(), tax=taxable(), hours=hours())
    a = {c: sum(r['alcohol'] for r in out['sales'] if r['channel'] == c) for c in ('out', 'venue', 'store')}
    a['self'] = sum(r['alcohol'] for r in out['self'])
    shop = next(r for r in out['sales'] if r['name'] == 'Coffee and snack shops')['nonalc']
    shop += next(r for r in out['self'] if r['name'] == 'Coffee and snack shops')['nonalc']
    every = sum(r.get('nonalc', 0) for r in out['sales']) + sum(r['nonalc'] for r in out['self'])
    home = out['home']['total']
    out['totals'] = dict(alcohol=a, alcohol_total=sum(a.values()), alcohol_se=sum(r['alcohol_se'] ** 2 for r in out['sales']) ** .5,
                         coffee_shops=shop, other_prepared=every - shop, coffee_home=home, coffee_low=shop + home, coffee_high=every + home,
                         bottled=sum(r.get('bottled', 0) for r in out['sales']))
    out['job_split'] = job_split(out['sales'], home)
    print({k: v for k, v in out['job_split'].items() if k != 'rows'})
    assert 5e9 < out['totals']['alcohol_total'] < 12e9
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json'), 'w'), separators=(',', ':'))
    print(json.dumps(out['totals'], indent=1))
