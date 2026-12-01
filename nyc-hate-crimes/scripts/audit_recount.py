"""Independent recount of every figure on the hate crimes page, for a set of filter combos.
Written from the definitions in methodology.md, not from the page JS. Usage: python3 audit_recount.py <api_rows.json> <out.json>"""
import json, sys, collections as C

rows = json.load(open(sys.argv[1]))
first = {}
arrested = C.defaultdict(set)
for r in rows:
    cid = r['full_complaint_id']
    first.setdefault(cid, r)
    if r.get('arrest_id'):
        arrested[cid].add(r['arrest_id'])

BORO = {'NEW YORK': 'Manhattan', 'KINGS': 'Brooklyn', 'QUEENS': 'Queens', 'BRONX': 'The Bronx', 'RICHMOND': 'Staten Island'}
CATS = ['Religion/Religious Practice', 'Race/Color', 'Sexual Orientation', 'Ethnicity/National Origin/Ancestry', 'Gender']

def offgroup(r):
    pd, od = r['pd_code_description'], r['offense_description']
    if pd.startswith('AGGRAVATED HARASSMENT 1'): return 'agg1'
    if pd.startswith('AGGRAVATED HARASSMENT 2'): return 'agg2'
    if od.startswith('CRIMINAL MISCHIEF'): return 'mischief'
    if od == 'FELONY ASSAULT': return 'felassault'
    if pd == 'ASSAULT 3' or pd.startswith('OBSTR BREATH'): return 'assault3'
    import re
    if re.search(r'MENACING|TERRORISTIC|TERR\b', pd): return 'threat'
    if od == 'ROBBERY': return 'robbery'
    if 'LARCENY' in od: return 'larceny'
    if od.startswith('HARRASSMENT') or od.startswith('HARASSMENT'): return 'harass'
    return 'other'

cs = []
for cid, r in first.items():
    d = r['record_create_date']
    cs.append(dict(id=cid, y=int(d[:4]), m=int(d[5:7]), pct=int(r['complaint_precinct_code']), boro=BORO[r['county']],
                   bias=r['bias_motive_description'], cat=r['offense_category'] if r['offense_category'] in CATS else 'other',
                   law=r['law_code_category_description'], off=offgroup(r), arr=cid in arrested))

LASTY = max(c['y'] for c in cs); LASTM = max(c['m'] for c in cs if c['y'] == LASTY)
YEARS = list(range(min(c['y'] for c in cs), LASTY + 1))

def combo(bias='all', boro='all', year='all', same=True):
    pb = lambda c: bias == 'all' or (c['cat'] == bias[4:] if bias.startswith('cat:') else c['bias'] == bias[2:])
    pr = lambda c: boro == 'all' or c['boro'] == boro
    py = lambda c: year == 'all' or c['y'] == int(year)
    out = {}
    sub = [c for c in cs if pb(c) and pr(c) and py(c)]
    out['showing'] = len(sub)
    # trend: per month totals and per category, bias+boro
    tr = C.defaultdict(C.Counter)
    for c in cs:
        if pb(c) and pr(c): tr[f"{c['y']}-{c['m']:02d}"][c['cat']] += 1
    out['trend'] = {k: dict(v) for k, v in tr.items()}
    # heat: boro + same-months
    hb = [c for c in cs if pr(c) and (not same or c['m'] <= LASTM)]
    hc = C.defaultdict(C.Counter)
    for c in hb: hc[c['bias']][c['y']] += 1
    out['heat'] = {b: [v.get(y, 0) for y in YEARS] for b, v in hc.items()}
    out['heatTotal'] = [sum(1 for c in hb if c['y'] == y) for y in YEARS]
    # precincts
    pc = C.Counter(c['pct'] for c in sub)
    out['precincts'] = dict(pc)
    # offenses
    oc = C.Counter(c['off'] for c in sub)
    out['off'] = {k: [v, sum(1 for c in sub if c['off'] == k and c['arr'])] for k, v in oc.items()}
    out['felony'] = sum(1 for c in sub if c['law'] == 'FELONY'); out['misd'] = sum(1 for c in sub if c['law'] == 'MISDEMEANOR')
    # arrests by year (bias+boro)
    ab = [c for c in cs if pb(c) and pr(c)]
    out['arrYear'] = {y: [sum(1 for c in ab if c['y'] == y and c['arr']), sum(1 for c in ab if c['y'] == y)] for y in YEARS}
    # arrests by motive (boro+year, and category if cat filter)
    am = [c for c in cs if pr(c) and py(c) and (pb(c) if bias.startswith('cat:') else True)]
    mc = C.Counter(c['bias'] for c in am)
    out['arrMot'] = {b: [sum(1 for c in am if c['bias'] == b and c['arr']), n] for b, n in mc.items() if n >= 20}
    return out

# headline
cur = sum(1 for c in cs if c['y'] == LASTY and c['m'] <= LASTM)
prev = [sum(1 for c in cs if c['y'] == y and c['m'] <= LASTM) for y in (LASTY - 3, LASTY - 2, LASTY - 1)]
avg = sum(prev) / 3
bc = C.Counter(c['bias'] for c in cs).most_common(3)
head = dict(n=len(cs), cur=cur, prev=prev, avg=avg, pctchg=(cur - avg) / avg * 100, top=bc,
            topPct=bc[0][1] / len(cs) * 100, fel=sum(1 for c in cs if c['law'] == 'FELONY') / len(cs) * 100,
            arr=sum(1 for c in cs if c['arr']) / len(cs) * 100, LASTY=LASTY, LASTM=LASTM)
combos = {
    'default': {},
    'race_queens': dict(bias='cat:Race/Color', boro='Queens'),
    'black_2022': dict(bias='m:ANTI-BLACK', year='2022'),
    'full_years': dict(same=False),
    'bronx_2025': dict(boro='The Bronx', year='2025'),
}
json.dump({'head': head, 'combos': {k: combo(**v) for k, v in combos.items()}}, open(sys.argv[2], 'w'))
print(json.dumps(head))
