"""Stream one year of NCHS multiple-cause mortality microdata (NBER CSV copy) from stdin
and tally deaths by state / county / city of residence.
Homicide = underlying cause ICD-9 E960-E969 (stored as 960-969) for 1979-1998,
ICD-10 X85-Y09 and Y87.1 for 1999+. Foreign residents (restatus 4) are dropped.
Usage: curl -s .../mortYYYY.csv.zip | funzip | python3 cdc_extract.py YYYY > agg_YYYY.csv"""
import csv, sys, collections
year = int(sys.argv[1])
r = csv.reader(sys.stdin); h = next(r); ix = {k: i for i, k in enumerate(h)}
def g(row, k): i = ix.get(k); return row[i] if i is not None else ''
def is_hom(u):
    if year <= 1998: return u[:3] in {'960','961','962','963','964','965','966','967','968','969'}
    return (u[:1] == 'X' and u[1:3].isdigit() and 85 <= int(u[1:3]) <= 99) or (u[:1] == 'Y' and u[1:3].isdigit() and int(u[1:3]) <= 9) or u[:4] == 'Y871'
tot = collections.Counter(); hom = collections.Counter(); n = 0
for row in r:
    n += 1
    if g(row, 'restatus') == '4': continue
    key = (g(row, 'staters'), g(row, 'countyrs'), g(row, 'cityrs'), g(row, 'popsize'), g(row, 'fipsstr'), g(row, 'fipsctyr'), g(row, 'fipscity'))
    tot[key] += 1
    if is_hom(g(row, 'ucod')): hom[key] += 1
w = csv.writer(sys.stdout)
w.writerow(['year','staters','countyrs','cityrs','popsize','fipsstr','fipsctyr','fipscity','deaths','homicides'])
for k, v in sorted(tot.items()): w.writerow([year, *k, v, hom[k]])
print(f'{year}: {n} records, {sum(hom.values())} homicides', file=sys.stderr)
