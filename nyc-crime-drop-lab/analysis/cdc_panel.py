"""Death-certificate homicide panel: NCHS resident homicides / UCR population (smoothed 1991-99), log rate per 100k."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DROP_LINK = ['Columbus, Ohio', 'Las Vegas', 'Arlington, Texas', 'Salt Lake City']   # CDC/UCR ratio outside 0.75-1.35; SLC: city coding breaks in 1993
DROP_STRICT = DROP_LINK + ['Orlando, Fla.', 'Sacramento, Calif.', 'Cincinnati']   # also log-corr < 0.8 with UCR

def cdc_counts(col='hom'):
    """col: 'hom' (all homicides), or 'gun', 'nongun' or 'age15_24' from cdc_split.py."""
    f = 'city_homicides_1979_2001.csv' if col == 'hom' else 'city_homicides_split_1979_2001.csv'
    P = pd.read_csv(os.path.join(_root, 'data/cdc', f), dtype={'code': str})
    if col != 'hom': P['hom'] = P[col]
    P['city'] = P.city.replace({'Honolulu (county)': 'Honolulu'})
    P = P[~((P.city == 'Honolulu') & (P.code != 'county'))].copy()
    P.loc[P.city.isin(['Arlington, Texas', 'Aurora, Colo.', 'Mesa, Ariz.']) & (P.year <= 1981), 'hom'] = np.nan
    P.loc[(P.city == 'Tucson, Ariz.') & (P.year >= 1999), 'hom'] = np.nan
    P.loc[(P.city == 'Salt Lake City') & (P.year <= 1992), 'hom'] = np.nan
    return P.pivot(index='city', columns='year', values='hom')

def make_cdc_panel(minpop=250000, interp=True, drop=DROP_LINK, end=2001, col='hom'):
    H = cdc_counts(col)
    p90 = d[d.year == 1990].set_index('department_name').total_pop
    keep = [c for c in H.index if c in p90.index and p90[c] >= minpop and c not in drop]
    pp = d.pivot(index='department_name', columns='year', values='total_pop').copy()
    if interp:
        for y in range(1991, 2000): pp[y] = pp[1990] + (pp[2000] - pp[1990]) * (y - 1990) / 10
    H = H.loc[keep]; yrs = [y for y in H.columns if y <= end]
    R = np.log(H[yrs] / pp.loc[keep, yrs] * 1e5)
    R = R.replace([np.inf, -np.inf], np.nan).T.interpolate(limit_direction='both').T
    return R
