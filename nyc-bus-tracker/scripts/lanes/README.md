# Open and Shut (lanes.html)

Builds `data/spotlight/lanes.json`, which holds every number on the page.

`projects.json` is the hand-kept list: each 2026 project's extent, design, routes, riders, the city's speed claims, dates, status, sources, the corridor lines to measure and the periods to compare; plus the Next Stop plan's goals and the other bus policies. Update it when the city announces a start, a finish or a result. Every fact in it carries a source link.

Pick a working folder outside the repo and point `LANES_WORK` at it.

1. Download the MTA GTFS feeds and unzip `routes.txt`, `trips.txt`, `shapes.txt` and `stops.txt` from each to `$LANES_WORK/gtfs/{b,bx,m,q,busco,si}/` (`https://rrgtfsfeeds.s3.amazonaws.com/gtfs_<feed>.zip`).
2. `python3 corridors.py` writes `corridors.json`: each corridor's line, the route's GTFS shape clipped between the project's end points.
3. `git clone --filter=blob:none --no-checkout --single-branch --branch bus-data --depth=1 https://github.com/joshgreenman1973/experiments.git $LANES_WORK/busdata` (used only to list each day's hour files).
4. `python3 extract.py <bus-data sha> 2026-07-01 2026-07-02 ...` keeps every position of each project's routes inside that project's box, one file a day in `extracts/`. About 15 seconds a day, eight days at once; already-extracted days are skipped. In zsh, pass the dates with `xargs`.
5. `python3 measure.py` writes `corridor_daily.csv`: each corridor's speed per weekday and direction, 7 a.m. to 7 p.m.
6. Download MTA Bus Speeds by route and month (data.ny.gov r6db-kkzj, weekdays, hours 7-18, grouped by month, route_id and route_type, summing sum_mileage as `mi` and sum_time as `hrs`) to `$LANES_WORK/mta/routes_monthly_raw.json`.
7. `python3 mta_seg.py` downloads MTA Bus Route Segment Speeds (data.ny.gov 58t6-89vi and kufs-yh3x) for every project's routes, weekdays 7 a.m. to 7 p.m., to `$LANES_WORK/mta/seg_<project>.csv`. Already-downloaded projects are skipped; name projects to refresh them (`python3 mta_seg.py tremont flatbush`). The MTA adds a month at a time, a month or two behind.
8. `python3 seasonal.py` matches those segments to each corridor along the route's GTFS shape and writes `mta_monthly.json`: each corridor's monthly speed since January 2023.
9. `python3 build_hub.py ../../data/spotlight/lanes.json` prints each project's figures and writes the page data. It also reads `data/summary/days.json` and `data/spotlight/other-lanes.json` from this project.

## Seasons

Buses run fastest in July and August and slow in the fall, so a raw before-and-after change mixes the project with the calendar. Each comparison carries two yardsticks over the same weeks, and the page leads with them, not with a single "net" figure:

- usual for those weeks: the same stretch's change between the same weeks of 2023, 2024 and 2025 (MTA segment speeds; the MTA's timepoint segments are often longer than the project, and the page says how much longer);
- untouched streets: the change on every other corridor in `projects.json` where nothing was built, opened or under way during either period, at least 0.4 miles long, measured the same way over the same days.

"After the usual swing" is the change minus the usual swing, in points. Untouched streets get the same adjustment against their own usual swing; on them it leaves a median of about +4 points, not zero, so the adjustment is never read on its own. The reading is a placebo test: "faster than normal swings" only when the low end of the project's 90% range (resampling whole weeks), after its usual swing, beats every untouched street's figure over the same weeks; "slower" when the high end is below every one; "within normal swings" otherwise.

`build_hub.py` also writes `checks` into the page data: the tracker's monthly speeds against the MTA's on corridors the MTA's stretch matches; the MTA stretch's July-August-to-October 2026 change against the tracker's on untouched corridors; the false-alarm rate of the reading on the untouched streets themselves; each project's rank among every placebo result; and whether any reading changes when one untouched street is left out. Each comparison also has a `kind` in `projects.json` (effect, lateConstruction, fromConstruction, construction) that sets the plain-English line on what the comparison can and can't show.

The archive is complete enough to use from July 1, 2026. Projects that changed before then (Madison, Lexington, Broadway in Queens) get a current reading only; Madison's before-and-after comes from the MTA segment analysis on the Flatbush page.
