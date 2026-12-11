# Brief: audit and deepen issue pages (second pass)

Today is Thursday, December 10, 2026. Zohran Mamdani has been mayor of New York City since January 1, 2026. Your memory of 2025 and 2026 is incomplete: everything current must come from pages you fetch now.

The site is New York City Explainer, live at https://joshgreenman1973.github.io/experiments/nyc-explainer/ . It is an experiment in translating Matt Moog's chicagoexplainer.com to New York City. Each issue is one JSON file in `data/issues/<slug>.json`; the site is generated from those files. The first pass is published. Your job is a second pass on the files you are assigned: **check every fact, fix what is wrong or out of date, and add the pieces Chicago Explainer has that ours lacks.** Keep everything that is right. Do not delete levers, rename lever ids or restructure the file.

Read `build/RESEARCH_BRIEF.md` first. Its "Anti-fabrication rules", "Writing rules" and the `holder` / `status` vocabularies all still apply. (Its date is out of date; today is Dec. 10, 2026.)

## Part 1: audit (do this first, for every fact)

For each fact in `facts`:
1. Fetch the URL. Confirm the quote is on the page word for word and that it supports the `claim`. If it does not, find the right quote on that page or a better source.
2. Find every place in the file's prose that links to that fact (`(#fN)`) and check that the sentence says what the fact says: same number, same year, same scope (city vs. state, fiscal vs. calendar year, budgeted vs. actual). Fix the prose if not.
3. Check whether it is still current as of Dec. 10, 2026: a newer official number (new budget plan, new survey, new year-end count), a changed officeholder, a vote or ruling since the page was written, a status change on a lever. Search for news since Nov. 1, 2026 on each lever. Update the fact (new URL and quote) and the prose, and update `as_of`.
4. Prefer primary sources. Where a fact rests on a reprint (AOL, Yahoo, MSN, a council member reposting a news story), try to replace it with the original or a primary source.

Then run `python3 build/verify.py <slug>` for each of your files. It re-downloads sources and prints any fact whose quote it cannot find. Fix or replace every fact it lists. A fact that fails is dropped from the site, which can leave a sentence without a source.

Log every change in `build/audit-<your-agent-letter>.md`: one line per change, saying what was wrong, what it is now and the source. Include things you checked and found correct only as a count.

## Part 2: add what Chicago Explainer has

Add these new top-level fields to each of your files. All prose follows the writing rules; every figure sits inside a `[text](#fN)` link to a fact.

### `in_numbers`: three headline figures

```json
"in_numbers": [
  {"value": "1.41%", "label": "of rental apartments were vacant and available, 2023", "fact": "f1"}
]
```
Exactly 3. The value must appear in the fact's quote (or be a direct restatement of it). Pick the three numbers a newcomer most needs.

### `who_decides`: the short version

Chicago Explainer opens each issue's accountability page with four boxes: who decides, who sets limits, who funds, who values. Do the same for New York City.

```json
"who_decides": {
  "headline": "Plain sentence naming where most of the power sits, e.g. Most housing decisions are split between City Hall, an appointed board and Albany",
  "levels": [
    {"level": "City Hall", "verb": "Decides", "body": "One or two sentences with [linked figures](#f3)."},
    {"level": "Albany", "verb": "Sets the limits", "body": "..."},
    {"level": "Washington", "verb": "Pays", "body": "..."}
  ]
}
```
3 to 5 levels. `level` is one of: City Hall, City Council, Appointed boards, Albany, Washington, The courts, Voters (or a specific body like "Metropolitan Transportation Authority" or "Rent Guidelines Board" where that is clearer). `verb` is 1 to 3 words.

### `decisions`: who holds which lever (the matrix)

Chicago's accountability page has a table: each row a decision, each column a level of government, each cell "Decides", "Funds", "Has a say" or "None", and a last column naming the person to ask today. Build that.

```json
"decisions": [
  {
    "decision": "Rents on stabilized apartments",
    "note": "Short line on what the decision covers.",
    "roles": {"federal": "none", "state": "decides", "mayor": "has_say", "council": "none", "board": "decides", "courts": "none"},
    "ask": "Rent Guidelines Board chair (name), appointed by the mayor",
    "fact": "f8"
  }
]
```
5 to 8 rows. Role values exactly: `decides` (makes the final call), `funds` (supplies money, often with conditions), `has_say` (proposes, appoints, reviews or can block), `none`. Columns: `federal` (Washington), `state` (governor and Legislature), `mayor` (mayor and city agencies), `council` (City Council), `board` (appointed city or regional boards: Metropolitan Transportation Authority, Rent Guidelines Board, City Planning Commission, Panel for Educational Policy, Board of Correction, Water Board and so on), `courts` (courts, consent decrees, monitors). `ask` names the current officeholder by name and title; `fact` cites the law, charter section, official page or news report that establishes the roles or the officeholder. Every name must be current as of today.

### `hold_up` on each lever

Chicago shows "What could hold it up" under each idea. Add to every lever:

```json
"hold_up": "One sentence naming the concrete obstacle: who must agree and has not, a lawsuit, a funding gap, a deadline. With [a linked source](#f12)."
```
Only real, sourced obstacles. If there is none you can source, write `""`.

### More arguments, attributed

Chicago shows three arguments per side. Many of our levers have one per side, a few have none on one side. For each lever, add arguments until each side has 2 or 3 where real, named people or groups make them (an official, an agency, a named advocacy or business group, a named report or researcher), each with a fact. Do not invent a side. If you cannot find a named source for a side, leave it as is.

### More measures: `more_charts`

Chicago gives each issue 6 to 9 measures to pick from. Ours has one or two. Add 1 to 3 new charts to `more_charts` (a list; keep any that are there), each a real series of at least 10 points from the primary data source, in the same format as `chart` (see RESEARCH_BRIEF.md): title, kind, unit, x_label, series, source_name, source_url, method, as_of, note. Pull the numbers from the data itself (NYC Open Data Socrata API, Census, BLS, the agency's published table or PDF), never from an article. Put the exact API call or table in `method`. Good candidates:

- housing: new housing units authorized per year (Census Building Permits Survey or DOB), median asking or contract rent, rent-burdened share
- nycha: work orders open, average days to repair, occupied units
- homelessness: people in Department of Homeless Services shelters by year (daily report averages), HOPE count
- budget: adopted budget by year (inflation-adjusted if you can source the deflator), headcount, debt service share
- government: voter turnout in mayoral elections, Council bills enacted per year
- economy: unemployment rate (BLS LAUS, New York City), private jobs, median household income
- safety: murders since 1990s, arrests, 911 response time
- jails: average daily population on Rikers and city jails, deaths in custody
- schools: enrollment, four-year graduation rate, per-pupil spending
- transit: annual subway ridership, bus ridership, on-time performance
- health: life expectancy, overdose deaths, uninsured rate
- immigration: foreign-born share, asylum-seekers in city care
- climate: citywide greenhouse gas emissions, heat-related deaths, sea level at the Battery

Prefer long series (15+ years). Mark partial years in `note`. Keep each chart's units consistent; if a series changes definition, say so in `note`.

## Rules for editing

- Edit only your assigned files plus `build/audit-<letter>.md`.
- New fact ids continue the numbering (if the last is f58, the next is f59). Never reuse or renumber an existing id.
- Keep JSON valid: run `python3 -c "import json;json.load(open('PATH'))"` after every save.
- Run `python3 build/verify.py <slug>` at the end; every fact should pass.
- Write "New York City", never "NYC" except in proper names. Spell out acronyms on first use in each field. No serial comma. Curly quotes and apostrophes. Sentence case.
- No editorializing. No "crisis", "soaring", "crackdown", "landmark", "historic" unless inside a quote attributed to someone. State the number and the date.
- Do not write sentences shaped "not X, it is Y"; do not open with framing like "The key point:".

When you finish, reply in under 200 words: facts checked, facts changed and why (counts by kind), the most important corrections, new charts added (title and points), and anything you could not resolve.
