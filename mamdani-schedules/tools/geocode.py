#!/usr/bin/env python3
"""Geocode every place named on the calendar with NYC Planning's GeoSearch.

Run from the project folder:  python3 tools/geocode.py
Reads transcription/, writes places.json. Places already in places.json are kept,
so it only looks up new ones. Review places.json by hand after running: the
`status` field says how each place was resolved.
"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
from places import place_of  # noqa: E402

OUT = HERE / 'places.json'
API = 'https://geosearch.planninglabs.nyc/v2/search?size=1&text='
NYC_ZIP = re.compile(r'\b1(0[0-4]\d\d|1[0-6]\d\d)\b')

# Places outside the city, or that the geocoder cannot place, set by hand.
MANUAL = {
    'Sports Illustrated Stadium (Harrison, New Jersey, United States)': {'status': 'away', 'label': 'Harrison, N.J.'},
    'MetLife Stadium, MetLife Stadium Drive, East Rutherford, NJ': {'status': 'away', 'label': 'East Rutherford, N.J.'},
    'New York State Executive Mansion (138 Eagle St, Albany, N': {'status': 'away', 'label': 'Albany'},
    'New York State Ex': {'status': 'away', 'label': 'Albany'},
    'Renaissance Albany Hotel (144 State St, Albany, NY 12207, United States)': {'status': 'away', 'label': 'Albany'},
    'Albany Hilton, Governor’s  Ballroom, 40 Lodge St, Albany, NY 12207': {'status': 'away', 'label': 'Albany'},
    'Albany Hilton, Governor’s Ballroom, 40 Lodge St, Albany, NY 12207': {'status': 'away', 'label': 'Albany'},
    # GeoSearch does not know this house number and returned 518 Brook Ave. This point is the city's own
    # location for 690 Brook Ave. in 311 records (NYC Open Data erm2-nwe9), between E. 152nd and E. 153rd Sts.
    '690 Brook Ave, Bronx, NY 10455': {'status': 'ok', 'label': '690 BROOK AVENUE, Bronx, NY, USA', 'boro': 'Bronx', 'lat': 40.81768, 'lon': -73.913368},
}

# Street corners. GeoSearch does not read intersections; these points are where the two
# streets meet in the city's street centerline file (NYC Open Data inkn-q76z).
CORNERS = {
    'Gotham Park Basketball Court, 1 Rose St, New York, NY 100': (40.711281, -74.003229, 'Manhattan'),  # midpoint of Rose St
    'Riverside Dr, W 89th St, New York, NY 10024': (40.79176, -73.978671, 'Manhattan'),
    '32nd Street and Madison Avenue': (40.746487, -73.983898, 'Manhattan'),
    '40th Street and Queens Blvd, Queens, 11104': (40.743652, -73.924293, 'Queens'),
    '5th Ave & W 44th St, New York, NY 10036': (40.754791, -73.979938, 'Manhattan'),
    '5th Ave and 44th St, New York, NY 10036': (40.754791, -73.979938, 'Manhattan'),
    '90th Ave & 183rd St, Queens, NY 11423': (40.711092, -73.777971, 'Queens'),
    'Bergen Street & Underhill Avenue': (40.678826, -73.965342, 'Brooklyn'),
    'Bolton Ave & Randall Ave, Bronx, New York 104': (40.817637, -73.858274, 'Bronx'),
    'Hart St & Knickerbocker Ave, Brooklyn, NY 11237': (40.701538, -73.923134, 'Brooklyn'),
    'Liberty Avenue and 133rd Street, Queens, NY 11419': (40.691224, -73.813555, 'Queens'),
    'Madison Ave & E 26th St, New York, NY 10010': (40.74278, -73.986599, 'Manhattan'),
    'Moore St & Humboldt St, Brooklyn, New York 11206, United States': (40.703922, -73.940894, 'Brooklyn'),
    'Mott St & Hester St, New York, NY 10013': (40.717878, -73.99711, 'Manhattan'),
    'Olympia Blvd & Slater Blvd, Staten Island, NY 10305': (40.579366, -74.087153, 'Staten Island'),
    'Park Ave & E 83rd St, New York 10028, United States': (40.77828, -73.958734, 'Manhattan'),
    'Parkside Ave and Flatbush Ave, Brooklyn, NY 11226': (40.655643, -73.959862, 'Brooklyn'),
    'Seward Ave & Bolton Ave, Bronx, New York 10473, United States': (40.819758, -73.858707, 'Bronx'),
    'West 125 Street and Malcolm X Boulevard': (40.807805, -73.94554, 'Manhattan'),
}

# Places whose text is cut off, has no usable address or was matched to the wrong place, looked up by
# the address of the named place. Keys are the start of the place text.
QUERY = {
    'Greek Orthodox Archdiocesan Cathedral of the Holy Trinity (': '319 East 74th Street, Manhattan',
    'Hanger 7 Adjacent to; Terminal A, East Elmhurst, NY 11371': 'LaGuardia Airport',
    'Manny Cantor Center 197 E Broadway, New York, NY 10002': '197 East Broadway, Manhattan',
    'New York City Emergency Management Department (165 Ca': '165 Cadman Plaza East, Brooklyn',
    'Surrogate’s Court | New York County (31 Chambers St, New Yo': '31 Chambers Street, Manhattan',
    # The geocoder matched these to the wrong place; queried by the street address instead.
    '1199SEIU Funds Headquarters (498 7th Ave, New York, NY': '498 7th Avenue, Manhattan',
    '9/11 Memorial & Museum (180': '180 Greenwich Street, Manhattan',
    '350 6th Ave': '350 6 Avenue, Manhattan',
    'Archbishop’s Residence, 452 Madison Ave': '452 Madison Avenue, Manhattan',
    'BK Public Library Cortelyou Branch': '1305 Cortelyou Road, Brooklyn',
    'Baitul Mamur Mosque and Community Center (1033 Glenmore Ave': '1033 Glenmore Avenue, Brooklyn',
    'Bowling Green, New York, NY 10004': 'Bowling Green Park',
    'Crescent Gourmet Deli (27-02 Crescent': '27-02 Crescent Street, Queens',
    'Fire Department of New York Headquarters (Brooklyn, NY 11201': '9 MetroTech Center, Brooklyn',
    'Flatbush African Burial Ground (2286 Church Ave': '2286 Church Avenue, Brooklyn',
    'Floyd Bennett Field (3159 Flatbush Ave': 'Floyd Bennett Field',
    'Herbert Von King Park (670 Lafayette Ave': '670 Lafayette Avenue, Brooklyn',
    'Highbridge Gardens, 1125 University Ave': '1125 University Avenue, Bronx',
    'Jewish Children’s Museum (Broo': '792 Eastern Parkway, Brooklyn',
    'La Marqueta; under the Metro North Viaduct': 'La Marqueta',
    'Pier 86, W 46th St, New York, NY 10036': 'Pier 86',
    'Robert Wagner Park, North of Battery Park': '20 Battery Place, Manhattan',
    'Smyth Tribeca (85 W Broadway': '85 West Broadway, Manhattan',
    'Tavern On the Green (W 67th St': 'Tavern on the Green',
    'The Rockefeller Foundation (420 5th Ave': '420 5th Avenue, Manhattan',
    'Union Square Park South': 'Union Square Park',
    'United Nations Headquarters (405 E 45th St': 'United Nations',
    'Bubby’s (120 Hudson St': '120 Hudson Street, Manhattan',
    # Address cut off or unreadable: left off the map.
    'Einstein Daycare Inc, 900 [illegible]': None,
    'Lighthouse Rooftop (4515 3': None,
    'Saint Louis Restaurant Keur Yayou Dara (381': None,
    'Xiomara Family Day Care, 4032 Pa': None,
}


def query_for(p):
    """The part of a place string most likely to geocode: an address if there is one."""
    m = re.search(r'\(([^()]*\d[^()]*)\)', p)          # "Venue (123 Street, City, NY 10001, United States)"
    q = m.group(1) if m else p
    q = re.sub(r',?\s*(United States|United S\w*|Unit\w*|US|U)\s*$', '', q)
    q = re.sub(r'#\s*\d+', '', q)
    q = q.replace('_', ' ').replace(';', ',')
    return re.sub(r'\s+', ' ', q).strip(' ,')


def candidates(p):
    """Queries to try in order: the address if there is one, then the text after the
    venue name, then the venue name alone."""
    q = query_for(p)
    out = [q]
    parts = [x.strip() for x in q.split(',')]
    if len(parts) > 1:
        rest = ', '.join(parts[1:])
        if re.match(r'\d', rest):
            out.append(rest)
        out.append(parts[0])
    m = re.match(r'([^(]+)\(', p)
    if m:
        out.append(m.group(1).strip())
    return [x for i, x in enumerate(out) if x and x not in out[:i]]


def lookup(q):
    url = API + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={'User-Agent': 'calendar-geocoder'})
    with urllib.request.urlopen(req, timeout=30) as r:
        j = json.load(r)
    if not j.get('features'):
        return None
    f = j['features'][0]
    pr = f['properties']
    lon, lat = f['geometry']['coordinates']
    return {'label': pr.get('label'), 'boro': pr.get('borough'), 'lat': round(lat, 6), 'lon': round(lon, 6),
            'confidence': pr.get('confidence'), 'match': pr.get('match_type'), 'layer': pr.get('layer')}


def main():
    have = json.loads(OUT.read_text()) if OUT.exists() else {}
    have = {k: v for k, v in have.items() if v['status'] != 'not found'}  # try those again
    want = set()
    for f in sorted((HERE / 'transcription').glob('*/*.json')):
        for e in json.loads(f.read_text())['events']:
            kind, p = place_of(e['title'], e.get('details'))
            if kind == 'out':
                want.add(p)
    have = {k: v for k, v in have.items() if k in want}  # drop places no longer on the calendar
    for p in sorted(want):
        if p in CORNERS:  # no lookup needed
            lat, lon, bo = CORNERS[p]
            have[p] = {'label': p.split(',')[0].split(';')[0], 'boro': bo, 'lat': lat, 'lon': lon, 'status': 'corner', 'query': None}
            continue
        if p in MANUAL:
            have[p] = dict(MANUAL[p], query=None)
            continue
        k = next((k for k in QUERY if p.startswith(k)), None)
        if p in have and (not k or have[p].get('query') == QUERY[k]):
            continue
        if k and QUERY[k] is None:
            have[p] = {'status': 'unplaced', 'query': None}
            continue
        r = None
        for q in ([QUERY[k]] if k else candidates(p)):
            try:
                r = lookup(q)
            except Exception as ex:  # keep going; the failure is recorded
                print('ERROR', p, ex, file=sys.stderr)
            if r and (r['confidence'] or 0) >= 0.8:
                break
            time.sleep(0.15)
        if not r:
            have[p] = {'status': 'not found', 'query': q}
        else:
            z = NYC_ZIP.search(p)
            status = 'ok' if (r['confidence'] or 0) >= 0.8 else 'low confidence'
            have[p] = dict(r, status=status, query=q, zip_in_text=z.group(0) if z else None)
        print(have[p]['status'], '|', p[:70], '->', have[p].get('label'))
        time.sleep(0.15)
    OUT.write_text(json.dumps(dict(sorted(have.items())), ensure_ascii=False, indent=1) + '\n')
    print(len(have), 'places in', OUT)


if __name__ == '__main__':
    main()
