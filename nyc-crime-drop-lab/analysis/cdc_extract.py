"""Stream one year of NCHS multiple-cause mortality microdata (NBER CSV copy) from stdin
and tally deaths by state / county / city of residence.
Homicide = underlying cause ICD-9 E960-E969 (stored as 960-969) for 1979-1998,
ICD-10 X85-Y09 and Y87.1 for 1999+. Foreign residents (restatus 4) are dropped.
Gun homicide = ICD-9 E965.0-E965.4 (stored 9650-9654), ICD-10 X93-X95. Ages 15 to 24 = NCHS 12-group age recode 04.
Also tallied, as checks on coding: homicide by unspecified means (ICD-9 E968.9, ICD-10 Y09); deaths of undetermined
intent (ICD-9 E980-E989, ICD-10 Y10-Y34); suicides (ICD-9 E950-E959, ICD-10 X60-X84 and Y87.0) and firearm suicides
(ICD-9 E955.0-E955.4, ICD-10 X72-X74).
Usage: curl -s .../mortYYYY.csv.zip | funzip | python3 cdc_extract.py YYYY > agg_YYYY.csv"""
import csv, sys, collections
year = int(sys.argv[1])
r = csv.reader(sys.stdin); h = next(r); ix = {k: i for i, k in enumerate(h)}
def g(row, k): i = ix.get(k); return row[i] if i is not None else ''
def is_hom(u):
    if year <= 1998: return u[:3] in {'960','961','962','963','964','965','966','967','968','969'}
    return (u[:1] == 'X' and u[1:3].isdigit() and 85 <= int(u[1:3]) <= 99) or (u[:1] == 'Y' and u[1:3].isdigit() and int(u[1:3]) <= 9) or u[:4] == 'Y871'
def is_gun(u):
    if year <= 1998: return u[:4] in {'9650', '9651', '9652', '9653', '9654'}
    return u[:3] in {'X93', 'X94', 'X95'}
assert 'ager12' in ix and 'ucod' in ix, h
def icd10_in(u, letter, lo, hi): return u[:1] == letter and u[1:3].isdigit() and lo <= int(u[1:3]) <= hi
def is_unspec(u): return u[:4] == '9689' if year <= 1998 else u[:3] == 'Y09'
def is_undet(u): return u[:2] == '98' and len(u) >= 3 if year <= 1998 else icd10_in(u, 'Y', 10, 34)
def is_sui(u): return u[:2] == '95' and len(u) >= 3 if year <= 1998 else (icd10_in(u, 'X', 60, 84) or u[:4] == 'Y870')
def is_sui_gun(u): return u[:4] in {'9550', '9551', '9552', '9553', '9554'} if year <= 1998 else u[:3] in {'X72', 'X73', 'X74'}
tot = collections.Counter(); hom = collections.Counter(); gun = collections.Counter(); young = collections.Counter(); n = 0
unspec = collections.Counter(); undet = collections.Counter(); sui = collections.Counter(); suig = collections.Counter()
for row in r:
    n += 1
    if g(row, 'restatus') == '4': continue
    key = (g(row, 'staters'), g(row, 'countyrs'), g(row, 'cityrs'), g(row, 'popsize'), g(row, 'fipsstr'), g(row, 'fipsctyr'), g(row, 'fipscity'))
    tot[key] += 1
    u = g(row, 'ucod')
    if is_hom(u):
        hom[key] += 1
        if is_gun(u): gun[key] += 1
        if g(row, 'ager12').lstrip('0') == '4': young[key] += 1
        if is_unspec(u): unspec[key] += 1
    if is_undet(u): undet[key] += 1
    if is_sui(u):
        sui[key] += 1
        if is_sui_gun(u): suig[key] += 1
w = csv.writer(sys.stdout)
w.writerow(['year','staters','countyrs','cityrs','popsize','fipsstr','fipsctyr','fipscity','deaths','homicides','hom_gun','hom_15_24','hom_unspec','undetermined','suicide','suicide_gun'])
for k, v in sorted(tot.items()): w.writerow([year, *k, v, hom[k], gun[k], young[k], unspec[k], undet[k], sui[k], suig[k]])
print(f'{year}: {n} records, {sum(hom.values())} homicides, {sum(gun.values())} with guns, {sum(young.values())} aged 15 to 24, {sum(unspec.values())} unspecified means, {sum(undet.values())} undetermined, {sum(sui.values())} suicides ({sum(suig.values())} firearm)', file=sys.stderr)
