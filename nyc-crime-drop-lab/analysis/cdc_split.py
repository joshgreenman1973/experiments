"""Split the death-certificate homicide panel by weapon and by age, using the city links already made by cdc_cities.py.

Run from the project folder:  python3 analysis/cdc_split.py   (writes data/cdc/city_homicides_split_1979_2001.csv)

Reads data/cdc/all_years.csv (from cdc_extract.py and cdc_concat.py, with the hom_gun and hom_15_24 columns) and
data/cdc/city_homicides_1979_2001.csv. For each city and year it finds the NCHS records behind the linked city code,
checks that their all-cause deaths and homicides equal the linked panel's exactly, and sums the gun homicides and the
homicides of victims aged 15 to 24 over the same records, along with homicides by unspecified means, deaths of
undetermined intent, suicides and firearm suicides (checks on how deaths were coded). Any city-year that does not match exactly stops the script.
"""
import pandas as pd, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
A = pd.read_csv('data/cdc/all_years.csv', dtype=str)
EXTRA = ['hom_unspec', 'undetermined', 'suicide', 'suicide_gun']
for c in ['year', 'deaths', 'homicides', 'hom_gun', 'hom_15_24'] + EXTRA: A[c] = A[c].astype(int)
A['fipscity'] = A.fipscity.fillna(''); A['fipsctyr'] = A.fipsctyr.fillna('')
P = pd.read_csv('data/cdc/city_homicides_1979_2001.csv', dtype={'code': str})
links = json.load(open('data/cdc/city_links.json'))
real = A[(A.popsize.isin(['0', '1', '2', '3', '4'])) & (~A.cityrs.str.startswith('999'))]
COUNTY = {'New York City': ['36005', '36047', '36061', '36081', '36085'], 'Honolulu (county)': ['15003']}
S = ['deaths', 'homicides', 'hom_gun', 'hom_15_24'] + EXTRA

def rows_for(city, y, code):
    if city in COUNTY:
        f = COUNTY[city]; nchs = A[A.fipsctyr.isin(f)].countyrs.unique(); st = A[A.fipsctyr.isin(f)].staters.unique()
        return [A[(A.year == y) & A.countyrs.isin(nchs) & A.staters.isin(st)]]
    info = links[city]
    if y >= 1994:
        return [A[(A.year == y) & (A.fipscity == info['fipscity']) & (A.fipsstr == info['stf'])]]
    r = real[(real.year == y) & (real.cityrs == code)]
    return [r[r.staters == s] for s in r.staters.unique()]   # one candidate per NCHS state; the exact match is kept

out, bad = [], []
for _, p in P.iterrows():
    if pd.isna(p.hom): continue
    hit = [r for r in rows_for(p.city, int(p.year), p.code) if r.deaths.sum() == p.deaths and r.homicides.sum() == p.hom]
    if len(hit) != 1: bad.append((p.city, p.year, p.code, len(hit))); continue
    t = hit[0][S].sum()
    out.append(dict(city=p.city, year=int(p.year), code=p.code, deaths=int(t.deaths), hom=int(t.homicides), gun=int(t.hom_gun),
                    nongun=int(t.homicides - t.hom_gun), age15_24=int(t.hom_15_24), unspec=int(t.hom_unspec),
                    undetermined=int(t.undetermined), suicide=int(t.suicide), suicide_gun=int(t.suicide_gun)))
assert not bad, bad[:20]
O = pd.DataFrame(out)
O.to_csv('data/cdc/city_homicides_split_1979_2001.csv', index=False)
ny = O[O.city == 'New York City'].set_index('year')
print(len(O), 'city-years; New York City:'); print(ny[['hom', 'gun', 'nongun', 'age15_24', 'unspec', 'undetermined', 'suicide', 'suicide_gun']].to_string())
