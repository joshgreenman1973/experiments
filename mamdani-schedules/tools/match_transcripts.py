#!/usr/bin/env python3
"""Write data/transcript-matches.json, which links calendar entries to items in the
mayor's transcripts archive (https://joshgreenman1973.github.io/nyc-mamdani-transcripts/).

The matches themselves are in transcript-matches-reviewed.json, one row per archive item
that records an event on the calendar: the item's URL, title, type and date, and the
calendar entry's start (minutes after midnight) and title. Every row was checked by hand.
This script confirms each named entry exists, then writes the file both sites read: the
calendar page shows the links in its day views, and the archive links each matched item
back to the calendar.

Run from the project folder after build.py:  python3 tools/match_transcripts.py
"""
import json, sys, datetime as dt
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
cal = json.loads((HERE / 'data' / 'schedules.json').read_text())
rows = json.loads((HERE / 'transcript-matches-reviewed.json').read_text())
days = {d['date']: d for d in cal['days']}
items, bad = {}, 0
for r in rows:
    d = days.get(r['date'])
    if not d or not any(e['s'] == r['s'] and e['t'] == r['t'] for e in d['ev']):
        print('NO SUCH ENTRY:', r['date'], r['s'], r['t'], file=sys.stderr)
        bad += 1
        continue
    items.setdefault(r['url'], []).append({'s': r['s'], 't': r['t']})
if bad:
    sys.exit(f'{bad} matches name calendar entries that do not exist')
out = {
    'built': dt.date.today().isoformat(),
    'from': cal['days'][0]['date'], 'to': cal['days'][-1]['date'],
    'calendar': 'https://joshgreenman1973.github.io/experiments/mamdani-schedules/',
    'items': items,
    'list': [{k: r[k] for k in ('url', 'title', 'type', 'date', 's', 't')} for r in rows],
}
(HERE / 'data' / 'transcript-matches.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print(len(rows), 'matches,', len(items), 'archive items')
