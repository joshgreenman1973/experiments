#!/bin/sh
# Rescore and rebuild. Usage: build/run.sh <folder holding data/ and papers.json>
B="$(cd "$(dirname "$0")" && pwd)"
cp "$B/pool.py" "$B/score.py" "$1/" && (cd "$1" && python3 score.py >/dev/null) && cd "$B" && python3 -I derive.py "$1" >/dev/null && node --check app.js && python3 build.py "$1"
