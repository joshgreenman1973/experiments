import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = pd.read_csv('data/cdc/city_homicides_1979_2001.csv', dtype={'code': str})
P['city'] = P.city.replace({'Honolulu (county)': 'Honolulu'})
P = P[~((P.city == 'Honolulu') & (P.code != 'county'))]
# known linkage gaps -> missing
P.loc[P.city.isin(['Arlington, Texas', 'Aurora, Colo.', 'Mesa, Ariz.']) & (P.year <= 1981), 'hom'] = np.nan
P.loc[(P.city == 'Tucson, Ariz.') & (P.year >= 1999), 'hom'] = np.nan     # city-of-residence coding jumps 43% in 1999
P.loc[(P.city == 'Salt Lake City') & (P.year <= 1992), 'hom'] = np.nan     # coding jumps 24% in 1993
H = P.pivot(index='city', columns='year', values='hom')
U = d[(d.year >= 1979) & (d.year <= 2001)].pivot(index='department_name', columns='year', values='homs_sum')
M = d[(d.year >= 1979) & (d.year <= 2001)].pivot(index='department_name', columns='year', values='months_reported')
U = U.where(M >= 12)
common = H.index.intersection(U.index)
rows = []
for c in common:
    h, u = H.loc[c], U.loc[c]; ok = h.notna() & u.notna() & (u > 0) & (h > 0)
    rows.append(dict(city=c, ratio=float((h[ok].sum() / u[ok].sum())), corr_log=float(np.corrcoef(np.log(h[ok]), np.log(u[ok]))[0, 1]),
                     chg_cdc=float(np.log(h[[1990]].sum() / h[[1998]].sum())) if ok[1990] and ok[1998] else np.nan,
                     chg_ucr=float(np.log(u[[1990]].sum() / u[[1998]].sum())) if ok[1990] and ok[1998] else np.nan))
R = pd.DataFrame(rows).set_index('city').sort_values('ratio')
pd.set_option('display.width', 200)
print(R.round(3).to_string())
print('NYC CDC vs UCR by year:'); print(pd.DataFrame({'cdc': H.loc[NY], 'ucr': U.loc[NY]}).T.to_string())
