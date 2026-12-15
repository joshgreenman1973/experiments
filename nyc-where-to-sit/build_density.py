#!/usr/bin/env python3
"""Bench density by community district. Run after build_data.py (add --fetch to re-download).

Districts are City Planning's 2020 Community District Tabulation Areas (CDTAs, xn3r-zk6y), which
approximate the 59 community districts out of whole census tracts so populations are exact counts.
Big parks, airports and the like sit outside every district, as they do in the real district map.

Benches = DOT benches (leaning bars excluded) + OpenStreetMap benches, minus OpenStreetMap benches
outside parks that are within 15 m of a DOT bench (probably the same bench).
Area = land area published with the CDTA file. Population = 2020 census.

Outputs: data/districts.geojson, data/bench_density_by_community_district.csv
"""
import json
import os
import re
import sys
import urllib.request
from collections import Counter

import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import shape

from build_data import KX, KY, OUT, RAW, load, rgeo

URL = "https://data.cityofnewyork.us/resource/xn3r-zk6y.json?$limit=500"
SQFT_PER_SQMI = 5280 ** 2


def main():
    fn = os.path.join(RAW, "cdta_xn3r.json")
    if "--fetch" in sys.argv or not os.path.exists(fn):
        urllib.request.urlretrieve(URL, fn)
    cdta = sorted(load("cdta_xn3r.json"), key=lambda r: r["cdta2020"])
    assert len(cdta) == 71 and sum(r["cdtatype"] == "0" for r in cdta) == 59
    geoms = [shapely.make_valid(shape(r["the_geom"])) for r in cdta]

    pop = Counter()
    for f in load("nta2020_clipped.geojson")["features"]:
        pop[f["properties"]["nta2020"][:4]] += f["properties"]["pop2020"] or 0
    assert sum(pop.values()) == 8804190, sum(pop.values())  # 2020 census, New York City

    with open(os.path.join(OUT, "seats.json")) as f:
        d = json.load(f)
    dot = np.array([p[:2] for p in d["dot"] if p[2] != "R"])
    osm = np.array([p[:2] for p in d["osm"]])
    outside_park = np.array([p[3] == -1 for p in d["osm"]])
    k = np.array([KX, KY])
    near, _ = cKDTree(dot * k).query(osm * k)
    dup = outside_park & (near < 15)
    osm = osm[~dup]

    tree = shapely.STRtree(geoms)

    def count(a):
        """District index per point; piers and shoreline points go to the nearest district."""
        pts = shapely.points(a)
        res = np.full(len(a), -1)
        pi, gi = tree.query(pts, predicate="intersects")
        res[pi] = gi
        miss = np.where(res < 0)[0]
        if len(miss):
            near = tree.query_nearest(pts[miss], all_matches=False)
            res[miss[near[0]]] = near[1]
        assert (res >= 0).all()
        return Counter(res.tolist())

    nd, no = count(dot), count(osm)
    with open(os.path.join(OUT, "parks.geojson")) as f:
        parks = json.load(f)["features"]
    pin = np.array([shape(p["geometry"]).representative_point().coords[0] for p in parks])
    ptot = count(pin)
    pmap = count(pin[[p["properties"]["osm"] > 0 for p in parks]])

    rows, feats = [], []
    for i, r in enumerate(cdta):
        m = re.match(r"^(\w{4}) (.*?) \((CD|JIA) (\d+) (\w+)\)$", r["cdtaname"])
        area = float(r["shape_area"]) / SQFT_PER_SQMI
        is_cd = r["cdtatype"] == "0"
        p, b = pop[r["cdta2020"]], nd[i] + no[i]
        row = {
            "code": r["cdta2020"], "district": f"{r['boroname']} {int(m[4])}" if is_cd else "",
            "name": m[2], "boro": r["boroname"], "is_community_district": is_cd,
            "population_2020": p, "land_sq_mi": round(area, 3),
            "dot_benches": nd[i], "osm_benches": no[i], "benches": b,
            "benches_per_sq_mi": round(b / area, 1),
            "benches_per_10k": round(b / p * 1e4, 1) if is_cd else None,
            "dot_per_sq_mi": round(nd[i] / area, 1),
            "dot_per_10k": round(nd[i] / p * 1e4, 1) if is_cd else None,
            "parks_likely_with_benches": ptot[i], "of_those_with_a_bench_mapped": pmap[i],
        }
        rows.append(row)
        feats.append({"type": "Feature", "properties": row, "geometry": rgeo(geoms[i], 0.0002)})
    cds = [r for r in rows if r["is_community_district"]]
    tot = {
        "benches": sum(r["benches"] for r in rows), "dot": len(dot), "osm": len(osm), "duplicates_dropped": int(dup.sum()),
        "benches_outside_districts": sum(r["benches"] for r in rows if not r["is_community_district"]),
        "city_per_sq_mi": round(sum(r["benches"] for r in rows) / sum(r["land_sq_mi"] for r in rows), 1),
        "city_per_10k": round(sum(r["benches"] for r in rows) / 880.4190, 1),
    }
    assert tot["benches"] == len(dot) + len(osm)
    with open(os.path.join(OUT, "districts.geojson"), "w") as f:
        json.dump({"type": "FeatureCollection", "totals": tot, "features": feats}, f, separators=(",", ":"), ensure_ascii=False)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "bench_density_by_community_district.csv"), index=False)
    print(tot)
    print(pd.DataFrame(cds).drop(columns=["is_community_district", "boro", "district"]).sort_values("benches_per_sq_mi", ascending=False).to_string())
    print(pd.DataFrame([r for r in rows if not r["is_community_district"]])[["code", "name", "land_sq_mi", "benches", "osm_benches"]].to_string())


if __name__ == "__main__":
    main()
