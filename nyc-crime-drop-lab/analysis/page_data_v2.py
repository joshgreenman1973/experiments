"""crime_data.json for the page, v2: the handoff's file plus `cdc`, death-certificate homicide counts (NCHS, by city of
residence) for 1979-2001, null elsewhere and for cities whose death-certificate link failed (see cdc_panel.DROP_LINK)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
from cdc_panel import cdc_counts, DROP_LINK
from spec_lists import early_abortion, early_crack, oldne
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
H = cdc_counts()
yrs = list(range(1975, 2006)); cities = sorted(d.department_name.unique(), key=lambda c: (c != NY, c))
out = []
for c in cities:
    sub = d[d.department_name == c].set_index('year').reindex(yrs)
    bad = [int(y) for y in yrs if (sub.loc[y, 'months_reported'] < 12) or pd.isna(sub.loc[y, 'homs_sum'])]
    f = lambda col: [None if pd.isna(x) else int(x) for x in sub[col]]
    cdc = [None] * len(yrs)
    if c in H.index and c not in DROP_LINK:
        cdc = [None if (y not in H.columns or pd.isna(H.loc[c, y])) else int(H.loc[c, y]) for y in yrs]
    out.append(dict(n=c, pop=[int(x) for x in sub.total_pop], hom=f('homs_sum'), rob=f('rob_sum'), vio=f('violent_crime'), cdc=cdc, bad=bad,
                    ab=c in early_abortion, cr=c in early_crack, ne=c in oldne))
json.dump(dict(years=yrs, cities=out), open('data/crime_data_v2.json', 'w'), separators=(',', ':'))
print('cities', len(out), 'with cdc', sum(any(v is not None for v in o['cdc']) for o in out))
