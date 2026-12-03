"""Checks on how New York City's deaths were coded, from data/cdc/city_homicides_split_1979_2001.csv (cdc_split.py).

Run from the project folder:  python3 analysis/coding_checks.py   (writes analysis/results/coding_checks.json)

1. Deaths of undetermined intent and homicides by unspecified means in New York City, 1990 to 2001. A medical
   examiner who moved homicides into either category would shrink homicide or gun-homicide counts.
2. A bound: the 1990-1998 homicide decline if every undetermined death in both years had been a homicide.
3. Firearm suicides as a share of all suicides, a standard proxy for household gun ownership, pooled over 1989-91
   and 1999-2001, for New York City and the other cities of 250,000 or more.
"""
import pandas as pd, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
O = pd.read_csv('data/cdc/city_homicides_split_1979_2001.csv')
ny = O[O.city == 'New York City'].set_index('year').sort_index()
n9 = ny.loc[1990:2001]
out = dict(
    undetermined_1990_2001=[int(n9.undetermined.min()), int(n9.undetermined.max())],
    unspec_1990_2001=[int(n9.unspec.min()), int(n9.unspec.max())],
    undetermined_1979_1988=[int(ny.loc[1979:1988].undetermined.min()), int(ny.loc[1979:1988].undetermined.max())],
    suicide_1987_1989=[int(ny.suicide[1987]), int(ny.suicide[1989])],
    decline_1990_1998=round(100 * (1 - ny.hom[1998] / ny.hom[1990]), 1),
    decline_with_undetermined=round(100 * (1 - (ny.hom[1998] + ny.undetermined[1998]) / (ny.hom[1990] + ny.undetermined[1990])), 1),
)
pop = pd.read_csv('data/ucr_crime_1975_2015.csv'); pop = pop[pop.year == 1990].set_index('department_name').total_pop
O = O[O.city.isin(pop[pop >= 250000].index) | (O.city == 'Honolulu (county)')]
def fss(d, ys): d = d[d.year.isin(ys)]; return d.suicide_gun.sum() / d.suicide.sum()
R = pd.DataFrame({c: (fss(d, [1989, 1990, 1991]), fss(d, [1999, 2000, 2001])) for c, d in O.groupby('city')}, index=['early', 'late']).T
R['ratio'] = R.late / R.early
oth = R.drop('New York City')
out['fss'] = dict(nyc_early=round(R.early['New York City'], 3), nyc_late=round(R.late['New York City'], 3),
                  nyc_ratio=round(R.ratio['New York City'], 3), others_median_early=round(oth.early.median(), 3),
                  others_median_late=round(oth.late.median(), 3), others_median_ratio=round(oth.ratio.median(), 3),
                  nyc_rank_of_fall=int((oth.ratio < R.ratio['New York City']).sum()) + 1, n=len(R))
json.dump(out, open('analysis/results/coding_checks.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
