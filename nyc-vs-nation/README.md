# New York City and the nation

New York City's jobs, unemployment and prices beside the nation's, using only pairs of Bureau of Labor Statistics series measured the same way: same program, same definition, same seasonal treatment, same months, pulled in one request. Measures with no true national match (city hourly pay, county output, the quarterly full job count, participation, job openings, listing rents) are left out, and the page says why.

Built Dec. 10, 2026, after a look at Jason Furman's econvitals.org, which has no city data. The page takes nothing from that site; its national charts use the same BLS series.

## Rebuild

    python3 fetch/bls.py     # one keyless BLS request; fails loud, keeps the saved copy if nothing is new
    python3 build/build.py   # fills every number in the page text from the data; stops on a missing value

Templates are `build/index.template.html` and `build/methodology.template.html`; `index.html` and `methodology.html` are generated, so edit the templates. `.github/workflows/nyc-vs-nation-refresh.yml` runs both every Monday and commits only when BLS has published something new; a failed fetch fails the run, and GitHub emails about it.

Local preview: `python3 -m http.server 8794 --directory nyc-vs-nation`.
