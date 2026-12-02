#!/usr/bin/env python3
"""Pull bus positions on every project corridor out of the bus-data snapshot archive.

usage: LANES_WORK=<folder> python3 extract.py <bus-data commit sha> 2026-07-01 2026-07-02 ...

Reads corridors.json (from corridors.py) in the working folder. For each date: downloads
every hour file of that day from raw.githubusercontent.com (pinned to one bus-data commit,
so reruns read identical bytes), keeps every position of a project's routes inside that
project's box (the corridor's bounding box plus about 100 m), and writes
extracts/<date>.csv.gz. Skips dates already extracted.
"""
import csv, gzip, json, os, subprocess, sys, urllib.request
from datetime import datetime
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('LANES_WORK', HERE)      # working folder: busdata/ clone, corridors.json, extracts/
OUT = os.path.join(WORK, 'extracts')
REPO = os.path.join(WORK, 'busdata')
SNAP = 'nyc-bus-tracker/data/snapshots'
RAW = 'https://raw.githubusercontent.com/joshgreenman1973/experiments/{sha}/{path}'
API = 'https://api.github.com/repos/joshgreenman1973/experiments/contents/{path}?ref={sha}'

PAD = 0.001   # about 100 m
BOXES = {}    # route -> list of (s, w, n, e)


def load_boxes():
    import json as _j
    cor = _j.load(open(os.path.join(WORK, 'corridors.json')))
    for c in cor.values():
        lats = [p[1] for p in c['line']]
        lons = [p[0] for p in c['line']]
        box = (min(lats) - PAD, min(lons) - PAD * 1.3, max(lats) + PAD, max(lons) + PAD * 1.3)
        for r in c['routes']:
            BOXES.setdefault(r, []).append(box)


if os.path.exists(os.path.join(WORK, 'corridors.json')):
    load_boxes()   # at import, so spawned worker processes get the boxes too


def keep(route, lat, lon):
    for s, w, n, e in BOXES.get(route, ()):
        if s <= lat <= n and w <= lon <= e:
            return True
    return False


def epoch(ts):
    try:
        return datetime.fromisoformat(ts).timestamp()
    except Exception:
        return None


def hour_files(sha, date):
    if os.path.isdir(REPO):   # blobless clone: listing a tree downloads no snapshot data
        ls = subprocess.run(['git', '-C', REPO, 'ls-tree', '--name-only', f'{sha}:{SNAP}/{date}'],
                            capture_output=True, text=True)
        return sorted(h for h in ls.stdout.split() if h.endswith('.jsonl'))
    req = urllib.request.Request(API.format(path=f'{SNAP}/{date}', sha=sha),
                                 headers={'Accept': 'application/vnd.github+json'})
    tok = os.environ.get('GH_TOKEN')
    if tok:
        req.add_header('Authorization', f'Bearer {tok}')
    with urllib.request.urlopen(req, timeout=60) as r:
        return sorted(x['name'] for x in json.load(r) if x['name'].endswith('.jsonl'))


def do_date(args):
    sha, date = args
    dst = os.path.join(OUT, f'{date}.csv.gz')
    if os.path.exists(dst):
        return date, 'skip'
    try:
        hours = hour_files(sha, date)
    except Exception as e:
        return date, f'list failed: {e}'
    if not hours:
        return date, 'no files'
    n = 0
    tmp = dst + '.tmp'
    with gzip.open(tmp, 'wt', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['t', 'snap', 'vid', 'route', 'dir', 'lat', 'lon', 'phase', 'trip'])
        for h in hours:
            url = RAW.format(sha=sha, path=f'{SNAP}/{date}/{h}')
            p = subprocess.Popen(['curl', '-sfL', '--compressed', '--retry', '4', url],
                                 stdout=subprocess.PIPE, text=True)
            for line in p.stdout:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                snap = d.get('ts', '')
                for v in d.get('vehicles', []):
                    lat, lon = v.get('lat'), v.get('lon')
                    if lat is None or lon is None:
                        continue
                    r = v.get('route', '')
                    if keep(r, lat, lon):
                        t = epoch(v.get('timestamp', ''))
                        if t is None:
                            continue
                        w.writerow([int(t), snap[11:19], v.get('id', '').replace('MTA NYCT_', '').replace('MTABC_', 'C'),
                                    r, v.get('dir', ''), lat, lon, v.get('phase', ''), v.get('trip', '')[-24:]])
                        n += 1
            if p.wait() != 0:
                os.remove(tmp)
                return date, f'download failed: {h}'
    os.replace(tmp, dst)
    return date, n


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sha, dates = sys.argv[1], sys.argv[2:]
    with Pool(8) as pool:
        for date, res in pool.imap_unordered(do_date, [(sha, d) for d in dates]):
            print(date, res, flush=True)
