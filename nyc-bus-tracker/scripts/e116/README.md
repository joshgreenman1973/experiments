# 116th Street spotlight (e116.html)

Builds `data/spotlight/e116.json`, which holds every number on the page.

Pick a working folder outside the repo and point `E116_WORK` at it; every script reads and writes there.

1. `git clone --filter=blob:none --no-checkout --single-branch --branch bus-data --depth=1 https://github.com/joshgreenman1973/experiments.git $E116_WORK/busdata`
   (used only to list each day's hour files; nothing large is downloaded)
2. `python3 extract.py <bus-data sha> 2026-04-28 2026-04-29 ...` downloads each day's snapshots from raw.githubusercontent.com, pinned to one bus-data commit, and keeps every M116 position plus every bus inside a box around 116th Street, in `extracts/<date>.csv.gz`. About 15 seconds a day, eight days at once; already-extracted days are skipped. Get the sha with `git -C $E116_WORK/busdata rev-parse HEAD`. In zsh, pass a list of dates with `xargs` or `${=DATES}`, not a plain `$DATES`.
3. `python3 corridor.py` writes `corridor_pairs.csv`: distance and time along 116th Street by date, hour, direction, stretch and route.
4. `python3 mta_seg.py M116` downloads MTA Bus Route Segment Speeds (data.ny.gov 58t6-89vi and kufs-yh3x), weekdays, to `mta/M116.csv`.
5. `python3 mta_routes.py` downloads MTA Bus Speeds (r6db-kkzj) for every Manhattan local route, weekdays 7 a.m. to 7 p.m., to `mta/manhattan_routes.json`.
6. Copy `data/summary/days.json` from this project into the folder (it marks holidays and school-closed weekdays).
7. `python3 build_e116.py ../../data/spotlight/e116.json` prints the key figures and writes the page data. It also reads `data/route-history/*.json` (background change on other Manhattan routes) and `data/ridership/routes-monthly.json` (riders on the 10 routes) from this project.

Periods are set in `PERIODS` at the top of `build_e116.py`: the summer before construction (July 1 to Aug. 28, 2026), construction (Sept. 14 to Oct. 30) and the latest four weeks (Nov. 2 on). The lanes were declared finished on Dec. 2, 2026. To measure the finished street, extract the new days (step 2), rerun steps 3 to 7, and add an after period starting Dec. 2.

The tracker's archive caught too few hours of most days before July, so there is no tracker reading from spring 2026. Year-over-year comparisons come from the MTA's segment speeds.
