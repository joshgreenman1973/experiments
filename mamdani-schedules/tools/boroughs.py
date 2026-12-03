#!/usr/bin/env python3
"""Borough outlines for the map, from NYC City Planning's borough boundaries (water excluded,
NYC Open Data gthc-hcne). Writes data/boroughs.json: one simplified SVG path per borough and
the projection the page uses to place points on it.

Run from the project folder:  python3 tools/boroughs.py
"""
import json, math, urllib.request
from pathlib import Path
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent.parent
URL = 'https://data.cityofnewyork.us/resource/gthc-hcne.geojson'
W = 1000                      # SVG width; height follows from the city's shape
LAT0 = 40.7                   # longitude is scaled by cos(LAT0) so the map isn't stretched
TOL = 0.0004                  # simplification tolerance in degrees (about 40 meters)

gj = json.load(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'calendar-map'}), timeout=60))
k = math.cos(math.radians(LAT0))
geoms = [(f['properties']['boroname'], shape(f['geometry']).simplify(TOL, preserve_topology=True)) for f in gj['features']]
minx = min(g.bounds[0] for _, g in geoms); maxx = max(g.bounds[2] for _, g in geoms)
miny = min(g.bounds[1] for _, g in geoms); maxy = max(g.bounds[3] for _, g in geoms)
scale = W / ((maxx - minx) * k)
H = round((maxy - miny) * scale)
proj = lambda x, y: ((x - minx) * k * scale, (maxy - y) * scale)
out = {'w': W, 'h': H, 'proj': {'minx': minx, 'maxy': maxy, 'k': k, 'scale': scale}, 'boros': []}
for name, g in sorted(geoms):
    polys = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    d = []
    for p in polys:
        if p.area < 2e-6:     # drop specks smaller than a city block or two
            continue
        for ring in [p.exterior, *p.interiors]:
            pts = [proj(x, y) for x, y in ring.coords]
            d.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
    out['boros'].append({'name': name, 'd': ''.join(d)})
(HERE / 'data' / 'boroughs.json').write_text(json.dumps(out, separators=(',', ':')))
print(W, H, sum(len(b['d']) for b in out['boros']), 'bytes of path data')
