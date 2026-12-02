"""Link UCR cities to NCHS city-of-residence codes, 1979-2001, and build a death-certificate homicide panel.
Anchor: 1994-2001 files carry FIPS place codes. Earlier years: NCHS renumbered city codes, so each city is
found in each year as the code with the same deaths-rank within the city's principal county.
Continuity of all-cause deaths is checked year to year."""
import pandas as pd, numpy as np, re, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
A = pd.read_csv('data/cdc/all_years.csv', dtype=str)
for c in ['year', 'deaths', 'homicides']: A[c] = A[c].astype(int)
G = pd.read_fwf('data/cdc/places2k.txt', colspecs=[(0, 2), (2, 4), (4, 9), (9, 73), (73, 82)], header=None, names=['st', 'stf', 'pl', 'name', 'pop2000'], dtype=str, encoding='latin-1')
G['nm'] = G.name.str.strip().str.replace(r' (city|town|CDP|municipality|metropolitan government|consolidated government|urban county|unified government)(\s*\(balance\))?$', '', regex=True).str.replace(r' \(balance\)', '', regex=True)
ST = {'Ariz.': 'AZ', 'Calif.': 'CA', 'Colo.': 'CO', 'Fla.': 'FL', 'Kan.': 'KS', 'Mo.': 'MO', 'N.J.': 'NJ', 'N.M.': 'NM', 'N.Y.': 'NY', 'N.C.': 'NC', 'Neb.': 'NE', 'Okla.': 'OK', 'Ore.': 'OR', 'Tenn.': 'TN', 'Texas': 'TX', 'Va.': 'VA', 'Ohio': 'OH'}
BARE = {'Los Angeles': 'CA', 'Chicago': 'IL', 'Houston': 'TX', 'Philadelphia': 'PA', 'San Diego': 'CA', 'Detroit': 'MI', 'Dallas': 'TX', 'Phoenix': 'AZ', 'San Antonio': 'TX', 'Honolulu': 'HI', 'San Jose': 'CA', 'Baltimore': 'MD', 'San Francisco': 'CA', 'Milwaukee': 'WI', 'Las Vegas': 'NV', 'Boston': 'MA', 'Seattle': 'WA', 'Cleveland': 'OH', 'New Orleans': 'LA', 'Indianapolis': 'IN', 'Denver': 'CO', 'Oklahoma City': 'OK', 'Atlanta': 'GA', 'Pittsburgh': 'PA', 'Minneapolis': 'MN', 'Cincinnati': 'OH', 'Miami': 'FL', 'Salt Lake City': 'UT', 'Washington, D.C.': 'DC'}
ucr = json.load(open('analysis/ucr_cities.json')) if os.path.exists('analysis/ucr_cities.json') else None
def place_of(n):
    if n == 'Washington, D.C.': return ('DC', 'Washington')
    if n in BARE: return (BARE[n], n)
    m = re.match(r'(.*), (.*)$', n); return (ST[m.group(2)], m.group(1))
names = pd.read_csv('data/ucr_crime_1975_2015.csv').department_name.unique()
names = [n for n in names if n not in ('National', 'Louisville, Ky.', 'New York City') and 'County' not in n and 'Mecklenburg' not in n]
out = {}
for n in names:
    st, nm = place_of(n)
    nm2 = {'Nashville': 'Nashville-Davidson', 'Indianapolis': 'Indianapolis', 'Honolulu': 'Honolulu'}.get(nm, nm)
    hit = G[(G.st == st) & (G.nm == nm2)]
    if len(hit) != 1: hit = G[(G.st == st) & G.nm.str.startswith(nm2)]
    if len(hit) == 0: print('NO PLACE', n); continue
    h = hit.iloc[0]; out[n] = dict(st=st, fipscity=h.pl, place=h['name'].strip(), stf=h.stf)
# ---- linking ----
A['fipscity'] = A.fipscity.fillna(''); A['fipsctyr'] = A.fipsctyr.fillna('')
FIX = {'Indianapolis': '18097', 'Nashville, Tenn.': '47037'}   # 2000 "balance" place codes differ from 1990s codes; anchor by county
real = A[(A.popsize.isin(['0', '1', '2', '3', '4'])) & (~A.cityrs.str.startswith('999'))]
for n, info in out.items():
    if n in FIX:
        s = real[(real.year == 1998) & (real.fipsctyr == FIX[n])].groupby('fipscity').deaths.sum()
        info['fipscity'] = s.idxmax()
    sub = A[(A.year == 1998) & (A.fipsstr == info['stf']) & (A.fipscity == info['fipscity'])]
    info['staters98'] = sub.staters.iloc[0]
    info['county'] = sub.groupby('fipsctyr').deaths.sum().idxmax()   # principal FIPS county
def codes_in(year, county):
    s = real[(real.year == year)]
    cand = s[s.fipsctyr == county][['staters', 'cityrs']].drop_duplicates()
    t = s.merge(cand).groupby(['staters', 'cityrs']).agg(deaths=('deaths', 'sum'), hom=('homicides', 'sum'))
    return t.sort_values('deaths', ascending=False)
recs = []
for n, info in out.items():
    t = codes_in(1998, info['county'])
    code98 = A[(A.year == 1998) & (A.fipscity == info['fipscity']) & (A.fipsstr == info['stf'])].cityrs.iloc[0]
    rank = [c for _, c in t.index].index(code98); info['rank'] = rank
    series = {}
    for y in range(2001, 1981, -1):
        if y >= 1994:
            s = A[(A.year == y) & (A.fipscity == info['fipscity']) & (A.fipsstr == info['stf'])]
            series[y] = (','.join(sorted(s.cityrs.unique())), int(s.deaths.sum()), int(s.homicides.sum()))
        else:
            t = codes_in(y, info['county']); k = t.index[rank]
            series[y] = (k[1], int(t.deaths.iloc[rank]), int(t.hom.iloc[rank]))
    # 1979-81: no FIPS county on file. Candidates are city codes in the same NCHS state and NCHS county as the 1982 link;
    # if none, all city codes in the state. Pick the one closest in all-cause deaths to the following year.
    r82 = real[(real.year == 1982) & (real.cityrs == series[1982][0]) & (real.fipsctyr == info['county'])]
    st82, cty82 = r82.staters.iloc[0], set(r82.countyrs)
    prev = series[1982][1]
    for y in (1981, 1980, 1979):
        ry = real[(real.year == y) & (real.staters == st82)]
        cand = ry[ry.countyrs.isin(cty82)].cityrs.unique()
        if not len(cand): cand = ry.cityrs.unique()
        t = ry[ry.cityrs.isin(cand)].groupby('cityrs').agg(deaths=('deaths', 'sum'), hom=('homicides', 'sum'))
        dist = (np.log(t.deaths / prev)).abs().sort_values()
        k = dist.index[0]; margin = dist.iloc[1] - dist.iloc[0] if len(dist) > 1 else 9
        if dist.iloc[0] > 0.12 or margin < 0.1: print('weak 79-81 link', n, y, k, 'n_cand', len(t), round(dist.iloc[0], 3), round(margin, 3))
        series[y] = (k, int(t.deaths[k]), int(t.hom[k])); prev = t.deaths[k]
    for y, (c, dd, hh) in series.items(): recs.append(dict(city=n, year=y, code=c, deaths=dd, hom=hh))
# NYC = NCHS "county" covering all five boroughs (FIPS 36005/047/061/081/085); Honolulu police = whole county (FIPS 15003)
for nm, fips in (('New York City', ['36005', '36047', '36061', '36081', '36085']), ('Honolulu (county)', ['15003'])):
    nchs = A[A.fipsctyr.isin(fips)].countyrs.unique()
    s = A[A.countyrs.isin(nchs) & (A.staters.isin(A[A.fipsctyr.isin(fips)].staters.unique()))].groupby('year').agg(deaths=('deaths', 'sum'), hom=('homicides', 'sum')).reset_index()
    print(nm, 'NCHS county codes', list(nchs))
    for _, r in s.iterrows(): recs.append(dict(city=nm, year=int(r.year), code='county', deaths=int(r.deaths), hom=int(r.hom)))
P = pd.DataFrame(recs).sort_values(['city', 'year'])
P.to_csv('data/cdc/city_homicides_1979_2001.csv', index=False)
json.dump(out, open('data/cdc/city_links.json', 'w'), indent=1)
W = P.pivot(index='city', columns='year', values='deaths')
jump = (W / W.shift(axis=1)).iloc[:, 1:]
bad = jump[(jump < 0.85) | (jump > 1.18)].stack()
print('all-cause deaths jumps outside 0.85-1.18:'); print(bad.to_string())
