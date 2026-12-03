#!/usr/bin/env python3
"""Merge the per-day transcriptions into the files the page reads.

Input:  a folder with mar/ apr/ may/ jun/ subfolders, one JSON per day (see methodology.md)
Output: data/schedules.json  (everything the page needs)
        data/entries.csv     (one row per calendar entry, for download)

Run:  python3 build.py <transcription folder>
The script refuses to write anything if a check fails, and says which one.
"""
import csv, json, re, sys, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'tools'))
from places import place_of  # noqa: E402

HERE = Path(__file__).resolve().parent
DOCS = {
    'mar': (28944972, 'mamdani-schedule-march-2026', 3, 31),
    'apr': (28944971, 'mamdani-schedule-april-2026', 4, 30),
    'may': (28944970, 'mamdani-schedule-may-2026', 5, 31),
    'jun': (28944973, 'mamdani-schedule-june-2026', 6, 30),
}
SOURCES = {'strip', 'printed', 'grid-estimate'}

# Categories are assigned from the entry title alone, first matching rule wins.
# The rules are listed on the page's methodology section in this same order.
RULES = [
    ('private', 'Private appointment', r'^private appointment\b'),
    ('travel', 'Travel', r'^travel\b'),
    ('nongov', 'Non-government', r'\bnon-?gov\b'),
    ('prep', 'Prep, briefing and paperwork',
     r'\bprep\b|\bbriefing\b|\bdebrief\b|\breview\b|\bread memos\b|\bpaperwork\b|\bsign\b|\btext time\b|\bdrafting\b|\bplanning\b'),
    ('call', 'Call', r'\[call\]|\bcall\b|\bcalls\b'),
    ('public', 'Public event or press',
     r'\bpress\b|\bpresser\b|\[stop-by\]|\bstop-by\b|\bstop by\b|\botr\b|\bceremony\b|\breception\b|\brally\b|\bparade\b|'
     r'\binterview\b|\bevent\b|\bremarks\b|\bspeech\b|\bgala\b|\btown hall\b|\bwalk\b|\btour\b|\bvisit\b|\bservice\b|'
     r'\bcelebration\b|\bfestival\b|\bmarch\b|\bconference\b|\bforum\b|\bbreakfast\b|\bluncheon\b|\bdinner\b|\bfilm\b|\bpodcast\b|\bbroadcast\b'),
    ('meeting', 'Meeting', r'.'),
]
RX = [(k, n, re.compile(p, re.I)) for k, n, p in RULES]
RULE_TEXT = [
    ('Private appointment', 'starts with "Private Appointment"'),
    ('Travel', 'starts with "Travel"'),
    ('Non-government', '"NON-GOV"'),
    ('Prep, briefing and paperwork', '"prep," "briefing," "debrief," "review," "read memos," "paperwork," "sign," "text time," "drafting" or "planning"'),
    ('Call', '"[CALL]" or the word "call"'),
    ('Public event or press', '"press," "presser," "stop-by," "OTR," "ceremony," "reception," "rally," "parade," "interview," "event," "remarks," "speech," "gala," "town hall," "walk," "tour," "visit," "service," "celebration," "festival," "march," "conference," "forum," "breakfast," "luncheon," "dinner," "film," "podcast" or "broadcast"'),
    ('Meeting', 'everything else'),
]


def category(title):
    t = title.strip()
    for k, _, rx in RX:
        if rx.search(t):
            return k
    return 'meeting'


def curly(s):
    # The scans cannot reliably tell straight from curly quote marks, so all are set curly.
    s = re.sub(r"(^|[\s(\[/-])'(?=\d)", '\\1\u2019', s)      # '26
    s = re.sub(r"(^|[\s(\[/-])'", '\\1\u2018', s)
    s = s.replace("'", '\u2019')
    s = re.sub(r'(^|[\s(\[/:-])"', '\\1\u201c', s)
    return s.replace('"', '\u201d')


def mins(hhmm):
    if hhmm is None:
        return None
    h, m = hhmm.split(':')
    return int(h) * 60 + int(m)


def fail(msg):
    sys.exit('CHECK FAILED: ' + msg)


PARTIAL = False


ROOMS = [('Mayor’s office', r'mayor’s office|mayors office'), ('Governor’s Room', r'governor’?s r|governors r'),
         ('Blue Room', r'blue room'), ('“COW”', r'\bcow\b'),
         ('Elle’s office', r'elle’s office'), ('FDM’s office', r'fdm'),
         ('COS office', r'cos office'), ('Rotunda', r'rotunda'), ('City Hall garden', r'garden')]


def room_of(details):
    d = (details or '').replace("'", '’')
    for name, rx in ROOMS:
        if re.search(rx, d, re.I):
            return name
    return 'City Hall, no room named'


# Display names where the calendar's text makes a poor label.
NAMES = {
    'Hanger 7 Adjacent to; Terminal A, East Elmhurst, NY 11371': 'LaGuardia Airport, Hangar 7',
    'E. 157 St &, W 161st St, Bronx, NY 10451': 'E. 157th St. and W. 161st St., Bronx',
    'Whitey Ford Field 26th Avenue Between 1st Street &, 2nd Ave, Astoria, NY 11102': 'Whitey Ford Field, Astoria',
    'Win (325 E 104th St, New York, NY 10029, United States)': 'Win, 325 E. 104th St.',
}


def load_places():
    """places.json (made by tools/geocode.py) -> list of distinct mapped places, and a
    lookup from each place text on the calendar to its index in that list."""
    raw = json.loads((HERE / 'places.json').read_text())
    places, at, index = [], {}, {}
    for text, v in raw.items():
        if v['status'] not in ('ok', 'corner', 'away', 'unplaced'):
            fail(f'places.json: {text} is "{v["status"]}"; fix it in tools/geocode.py')
        if v['status'] in ('away', 'unplaced'):
            key = ('away', v.get('label')) if v['status'] == 'away' else ('unplaced', text)
        else:
            key = (round(v['lat'], 3), round(v['lon'], 3))   # within about 100 meters
        if key not in at:
            name = re.split(r'\s*[(;]', text)[0]
            if re.match(r'\d', name):
                name = name.split(',')[0]          # a bare address: keep the street part
            name = NAMES.get(text) or curly(name.strip().rstrip(',&').strip())
            if v['status'] == 'away':
                name = v['label']
            at[key] = len(places)
            places.append({'n': name, 'b': v.get('boro'), 'y': v.get('lat'), 'x': v.get('lon'),
                           'k': {'away': 'a', 'unplaced': 'u'}.get(v['status'], 'o'), 'texts': []})
        index[text] = at[key]
        places[at[key]]['texts'].append(text)
    return places, index


def place_label(e, places):
    if e['p'] == 'h':
        return 'City Hall' + ('' if e['rm'].startswith('City Hall') else ', ' + e['rm'])
    if 'pi' in e:
        p = places[e['pi']]
        return p['n'] + (', ' + p['b'] if p.get('b') else '') + (' (address cut off; not mapped)' if p['k'] == 'u' else '')
    return {'g': 'Gracie Mansion', 'v': 'Teams or Zoom', 'p': 'call, no place given', 'n': ''}[e['p']]


def main(src):
    src = Path(src)
    days, rows = [], []
    PLACES, PIDX = load_places()
    for mon, (doc_id, slug, month, ndays) in DOCS.items():
        for d in range(1, ndays + 1):
            f = src / mon / f'{d:02d}.json'
            if not f.exists():
                if PARTIAL:
                    continue
                fail(f'missing {f}')
            j = json.loads(f.read_text())
            date = dt.date(2026, month, d)
            # the date the transcriber recorded must equal the page's position in the PDF
            if j.get('date') != date.isoformat():
                fail(f'{f}: date {j.get("date")} != {date.isoformat()} (page {d})')
            if j.get('page') != d or j.get('doc') != mon:
                fail(f'{f}: page/doc mismatch')
            hdr = (j.get('header_as_printed') or '')
            if date.strftime('%A') not in hdr or str(d) not in hdr:
                fail(f'{f}: header "{hdr}" does not show {date.strftime("%A")} {d}')
            evs = []
            for e in j['events']:
                if e['time_source'] not in SOURCES:
                    fail(f'{f}: bad time_source {e["time_source"]}')
                s, en = mins(e['start']), mins(e.get('end'))
                # The grid starts at 7 a.m. An entry whose bar starts at the top edge of the grid may
                # have begun earlier; the page cannot say. Those are all shown as "7 a.m. or earlier".
                before7 = s is None or (s == 7 * 60 and e['time_source'] != 'printed')
                if before7:
                    if en is None or en <= 7 * 60:
                        fail(f'{f}: no start and no usable end {e}')
                    s = 7 * 60
                if not (0 <= s < 24 * 60):
                    fail(f'{f}: bad start {e}')
                if en is not None and en <= s:
                    # a printed entry like "11:50pm - 12:20am" runs past midnight
                    if e['time_source'] == 'printed' and s >= 18 * 60 and en <= 6 * 60:
                        en += 24 * 60
                    else:
                        fail(f'{f}: end before start {e}')
                cat = category(e['title'])
                kind, ptext = place_of(e['title'], e.get('details'))
                ev = {
                    's': s, 'e': en, 'src': e['time_source'],
                    't': curly(e['title'].strip()), 'd': curly((e.get('details') or '').strip()),
                    'tr': bool(e.get('truncated')), 'c': cat, 'sb': before7,
                    'p': {'cityhall': 'h', 'gracie': 'g', 'video': 'v', 'phone': 'p', 'none': 'n'}.get(kind),
                }
                if kind == 'out':
                    if ptext not in PIDX:
                        fail(f'{f}: place not in places.json (run tools/geocode.py): {ptext}')
                    ev['pi'] = PIDX[ptext]
                    ev['p'] = PLACES[ev['pi']]['k']
                if kind == 'cityhall':
                    ev['rm'] = room_of(e.get('details'))
                evs.append(ev)
            evs.sort(key=lambda x: (x['s'], x['e'] or 0))
            allday = [{'t': a['text'], 'r': a.get('range_as_printed'), 'x': bool(a.get('redacted'))}
                      for a in j.get('all_day', [])]
            days.append({
                'date': date.isoformat(), 'dow': date.strftime('%A'), 'mon': mon, 'page': d,
                'pdf': f'https://www.documentcloud.org/documents/{doc_id}-{slug}/#document/p{d}',
                'allday': allday, 'ev': evs,
            })
            for e in evs:
                rows.append([date.isoformat(), date.strftime('%a'),
                             '07:00 or earlier' if e['sb'] else f'{e["s"]//60:02d}:{e["s"]%60:02d}',
                             '' if e['e'] is None else f'{e["e"]//60:02d}:{e["e"]%60:02d}',
                             e['src'], e['t'], e['d'], 'yes' if e['tr'] else '',
                             dict((k, n) for k, n, _ in RULES)[e['c']], place_label(e, PLACES), days[-1]['pdf']])
    # An entry that runs past midnight is printed on both days' pages. Keep both in the day
    # views (as the pages do) but flag the second day's copy so totals count it once.
    ndup = 0
    for prev, day in zip(days, days[1:]):
        for e in day['ev']:
            if e['s'] < 6 * 60 and not e['sb'] and any(
                    p['t'] == e['t'] and p['e'] is not None and p['e'] > 24 * 60 for p in prev['ev']):
                e['dup'] = True
                ndup += 1
    out = HERE / 'data'
    out.mkdir(exist_ok=True)
    meta = {
        'built': dt.date.today().isoformat(),
        'cats': [[k, n] for k, n, _ in RULES],
        'ruleText': RULE_TEXT,
        'checks': json.loads((HERE / 'checks.json').read_text()) if (HERE / 'checks.json').exists() else [],
        'places': [{k: v for k, v in p.items() if k != 'texts'} for p in PLACES],
        'docs': {m: f'https://www.documentcloud.org/documents/{v[0]}-{v[1]}/' for m, v in DOCS.items()},
    }
    (out / 'schedules.json').write_text(json.dumps({'meta': meta, 'days': days}, ensure_ascii=False, separators=(',', ':')))
    with open(out / 'entries.csv', 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['date', 'weekday', 'start', 'end', 'time_source', 'title', 'details', 'text_cut_off_on_page', 'category', 'place', 'source_page'])
        w.writerows(rows)
    n = sum(len(d['ev']) for d in days)
    print(f'{len(days)} days, {n} entries written to {out} ({ndup} next-day copies of entries that cross midnight)')
    for d in days:
        for e in d['ev']:
            if e['s'] < 6 * 60 and not e['sb'] and not e.get('dup'):
                print(f'  before 6 a.m., not a copy: {d["date"]} {e["s"]//60:02d}:{e["s"]%60:02d} {e["t"]}')


if __name__ == '__main__':
    PARTIAL = '--partial' in sys.argv  # preview only: skip days not transcribed yet
    main([a for a in sys.argv[1:] if not a.startswith('--')][0])
