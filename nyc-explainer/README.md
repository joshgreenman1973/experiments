# New York City Explainer

An experiment to see how [Chicago Explainer](https://chicagoexplainer.com/) (built by Matt Moog) translates to New York City. The idea and the format are theirs and all credit goes to the people who built that site; they had no part in this version and the two are not affiliated. Like the original, it lays out each issue's numbers, how the system works and the changes on the table. Here each change is filed under whoever holds the legal power to make it.

Live: https://joshgreenman1973.github.io/experiments/nyc-explainer/

## How it is put together

- `data/issues/<slug>.json` holds everything on an issue page: summary, chart series, how-it-works steps, levers (holder, status, attributed arguments), calendar, glossary, links and the `facts` list. Every fact has a source URL and a verbatim quote from that source.
- `build/verify.py` downloads each fact's source (cached in `build/cache/`, not committed) and checks the quote is on the page. Results go to `build/verify-report.json`.
- `build/audit.py` lists any figure in prose that is not inside a source link, plus style slips.
- `build/build.py` writes the pages. It uses only facts that passed `verify.py`, and reports any sentence that leans on a fact that didn't.

## Updating

```
python3 build/verify.py            # or: python3 build/verify.py housing
python3 build/audit.py
python3 build/build.py
```

Change the `UPDATED` date at the top of `build/build.py` when content changes. To add a lever, add it to the issue's `levers` list with a `holder` (mayor, city_law, board, voters, albany, washington, courts) and a `status` (in_effect, underway, pending, proposed, stalled, rejected), and give each argument a named source.

`build/RESEARCH_BRIEF.md` is the brief the issue files were researched against.
