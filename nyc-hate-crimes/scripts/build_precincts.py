"""Simplify NYPD precinct boundaries for the hate crimes dashboard.

Source: NYC Open Data, Police Precincts (y76i-bdw7), GeoJSON export:
https://data.cityofnewyork.us/api/geospatial/y76i-bdw7?method=export&format=GeoJSON

Usage: python3 build_precincts.py <downloaded.geojson> <out.geojson> [tolerance_degrees]

Douglas-Peucker on each ring (default tolerance 0.00025 degrees, about 25 meters),
then coordinates rounded to 4 decimals. Standard library only.
"""
import json
import math
import sys


def dp(pts, t):
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    idx, dmax = 0, 0.0
    for k in range(1, len(pts) - 1):
        p = pts[k]
        if length > 1e-12:
            d = abs(dy * p[0] - dx * p[1] + b[0] * a[1] - b[1] * a[0]) / length
        else:
            d = math.hypot(p[0] - a[0], p[1] - a[1])
        if d > dmax:
            idx, dmax = k, d
    if dmax > t:
        return dp(pts[: idx + 1], t)[:-1] + dp(pts[idx:], t)
    return [a, b]


def ring(r, tol):
    half = len(r) // 2
    s = dp(r[: half + 1], tol)[:-1] + dp(r[half:], tol)
    s = [[round(x, 4), round(y, 4)] for x, y in s]
    return s if len(s) >= 4 else None


def main():
    src, dst = sys.argv[1], sys.argv[2]
    tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.00025
    g = json.load(open(src))
    out = []
    for f in g["features"]:
        geo = f["geometry"]
        polys = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
        kept = []
        for p in polys:
            rs = [x for x in (ring(r, tol) for r in p) if x]
            if rs:
                kept.append(rs)
        out.append({
            "type": "Feature",
            "properties": {"p": int(f["properties"]["precinct"])},
            "geometry": {"type": "MultiPolygon", "coordinates": kept},
        })
    with open(dst, "w") as fh:
        json.dump({"type": "FeatureCollection", "features": out}, fh, separators=(",", ":"))


if __name__ == "__main__":
    main()
