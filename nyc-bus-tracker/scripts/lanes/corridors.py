#!/usr/bin/env python3
"""Corridor lines for every project the tracker measures -> corridors.json in the working folder.

Each entry in a project's "corridors" list (projects.json) names a GTFS feed, the routes whose
buses run the treated street, and the two ends of the treated stretch as (lat, lon). The line
is the route's GTFS shape clipped between the points of the shape nearest those two ends
(within 60 m), taking the shortest such span. "oneWay": the direction buses travel from the
first point to the second is the only direction measured. "reverse": the GTFS feed has a
shape only for the other direction, so the line is that shape clipped and turned around.

usage: LANES_WORK=<folder> python3 corridors.py   (expects <folder>/gtfs/{b,bx,m,q,busco,si})
"""
import csv, json, math, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)
PROJECTS = os.path.join(HERE, 'projects.json')
R = 6371000.0
LAT0 = math.radians(40.72)


def xy(lat, lon):
    return (math.radians(lon) * R * math.cos(LAT0), math.radians(lat) * R)


_cache = {}


def load(feed):
    if feed in _cache:
        return _cache[feed]
    d = os.path.join(WORK, 'gtfs', feed)
    name2shapes = defaultdict(set)
    for t in csv.DictReader(open(os.path.join(d, 'trips.txt'))):
        if t.get('shape_id'):
            name2shapes[t['route_id'].upper()].add(t['shape_id'])   # route_id matches the feed's route names (M15+, BX12+)
    pts = defaultdict(list)
    for s in csv.DictReader(open(os.path.join(d, 'shapes.txt'))):
        pts[s['shape_id']].append((int(s['shape_pt_sequence']), float(s['shape_pt_lat']), float(s['shape_pt_lon'])))
    shapes = {k: [(la, lo) for _, la, lo in sorted(v)] for k, v in pts.items()}
    _cache[feed] = (name2shapes, shapes)
    return _cache[feed]


def nearest(P, q):
    """(distance, index of segment, t along it, cumulative metres) of the point on polyline P nearest q."""
    best = None
    cum = 0.0
    for i in range(len(P) - 1):
        (x1, y1), (x2, y2) = P[i], P[i + 1]
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy or 1e-9
        t = max(0.0, min(1.0, ((q[0] - x1) * dx + (q[1] - y1) * dy) / L2))
        d = math.hypot(q[0] - (x1 + t * dx), q[1] - (y1 + t * dy))
        if best is None or d < best[0]:
            best = (d, i, t, cum + t * math.sqrt(L2))
        cum += math.sqrt(L2)
    return best


def clip(shape, a, b):
    P = [xy(la, lo) for la, lo in shape]
    na, nb = nearest(P, xy(*a)), nearest(P, xy(*b))
    if na[0] > 60 or nb[0] > 60 or nb[3] <= na[3]:
        return None
    out = [a]
    out += shape[na[1] + 1:nb[1] + 1]
    out.append(b)
    return nb[3] - na[3], out


def main():
    projects = json.load(open(PROJECTS))['projects']
    out = {}
    for p in projects:
        for c in p.get('corridors', []):
            cid = f"{p['id']}-{c['key']}"
            name2shapes, shapes = load(c['feed'])
            best = None
            for r in c['shapeRoutes']:
                for sid in sorted(name2shapes.get(r.upper(), ())):
                    if c.get('reverse'):   # only the opposite direction has a shape: clip it and turn it around
                        got = clip(shapes[sid], tuple(c['to']), tuple(c['from']))
                        got = got and (got[0], got[1][::-1])
                    else:
                        got = clip(shapes[sid], tuple(c['from']), tuple(c['to']))
                    if got and (best is None or got[0] < best[0]):
                        best = (got[0], sid, got[1])
            if best is None:
                sys.exit(f'{cid}: no shape of {c["shapeRoutes"]} runs from {c["from"]} to {c["to"]}')
            out[cid] = {'line': [[lo, la] for la, lo in best[2]], 'shape': best[1], 'miles': round(best[0] / 1609.34, 2),
                        'routes': [r.upper() for r in c.get('routes', p['routes'])], 'oneWay': bool(c.get('oneWay'))}
            print(f'{cid}: {best[1]}, {best[0] / 1609.34:.2f} mi')
    json.dump(out, open(os.path.join(WORK, 'corridors.json'), 'w'))
    gj = {'type': 'FeatureCollection', 'features': [
        {'type': 'Feature', 'properties': {'id': k}, 'geometry': {'type': 'LineString', 'coordinates': v['line']}}
        for k, v in out.items()]}
    json.dump(gj, open(os.path.join(WORK, 'corridors.geojson'), 'w'))


if __name__ == '__main__':
    main()
