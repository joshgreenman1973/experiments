# Research brief: New York City Explainer, one issue per researcher

Today is Wednesday, December 2, 2026. Zohran Mamdani has been mayor of New York City since January 1, 2026. Your knowledge of 2025 and 2026 events may be incomplete or wrong. **Everything current must come from pages you fetch now.**

## What we are building

A civic reference site for New York City, inspired by chicagoexplainer.com: nonpartisan, plainly written, every figure linked to its source. Each issue page explains the issue, shows one trend chart built from real data, explains how the machinery works, and lays out the policy "levers" that could change things.

The organizing idea that makes this site different from the Chicago one: **every lever is placed by who actually holds it.** In New York City, much of what the mayor promises needs Albany, an appointed board, a court or Washington. The home page will show every lever from every issue on one board, sorted by holder. So the `holder` field on each lever matters more than anything else you write. Get it right, and cite the law or rule that puts the lever there.

## Anti-fabrication rules (non-negotiable)

1. **Every fact needs a real URL you fetched in this session and a verbatim quote copied from that page** (8 to 40 words) that supports the claim. A script will later download every URL and check that the quote appears on the page. Facts that fail are deleted. So copy quotes exactly, including punctuation, and don't stitch sentences together.
2. Never reconstruct a URL or a quote from memory. If you can't fetch a source, leave the fact out.
3. Prefer primary sources: nyc.gov agency pages, NYC Open Data, the Independent Budget Office (ibo.nyc.gov), the comptroller (comptroller.nyc.gov), the state comptroller (osc.ny.gov), council.nyc.gov / legistar, nysenate.gov, governor.ny.gov, mta.info, data.ny.gov, census.gov, bls.gov, court decisions. Good secondary sources are fine for recent events: THE CITY / City Reporter, Gothamist, City & State, Politico, The New York Times, Chalkbeat, Streetsblog, City Limits, the Citizens Budget Commission, the Furman Center, the Manhattan Institute, the Fiscal Policy Institute, Vital City.
4. Date every figure: `as_of` is when the number was measured (e.g. "FY2026", "2024", "October 2026"), not when it was published.
5. If something is uncertain or sources disagree, say so in `notes` rather than picking one silently.
6. Text-only pages work best for the checker. If a fact is only in a PDF, that's fine: give the PDF URL and quote its text exactly. If a page renders only with JavaScript and you could not read the text, don't use it.

Tools: use WebSearch and WebFetch (load them with ToolSearch `select:WebSearch,WebFetch` if they aren't loaded). For data, call APIs with `curl` in Bash (NYC Open Data Socrata: `https://data.cityofnewyork.us/resource/<id>.json?$select=...&$where=...`; BLS; Census; data.ny.gov). A `socrata` MCP tool may also be available via ToolSearch.

## Writing rules (for every string a reader sees)

- Plain English for a general reader. Short sentences. Explain how things work; don't argue.
- No editorializing, no adjectives that judge ("crisis", "soaring", "crackdown", "failed"). State the number and the date.
- Write "New York City", not "NYC" (except in proper names like "NYC Open Data" or "NYC Health + Hospitals"). Spell out every acronym on first use in each field.
- Sentence case for headings. No serial (Oxford) comma: "rent, taxes and transit".
- Curly quotes and apostrophes (’ “ ”). Never write `’` style escapes.
- No stock phrases: "it's worth noting", "at the end of the day", "the reality is", "landscape", "navigate", "delve", "crucial", "robust", "key" (as an adjective), "not just X but Y".
- In prose fields, link figures to facts with markdown links whose target is the fact id: `About [one million apartments](#f3) are rent-stabilized.` Every number in prose must sit inside such a link. Link figures and disputable claims, not agency names.
- Arguments for and against must be **attributed**: who makes the argument (a named official, group or report), with a fact backing it. "The Citizens Budget Commission argues…" not "Critics say…".
- Balance: give each lever the strongest real case on each side, from people who actually make it.

## Output

Write ONE JSON file to the absolute path given in your assignment. UTF-8, real characters. Validate it with `python3 -c "import json;json.load(open('PATH'))"` before you finish.

```json
{
  "slug": "housing",
  "title": "Housing and rent",
  "question": "Why is housing so expensive in New York City, and who can change that?",
  "dek": "One sentence on what this page covers.",
  "summary": [
    "3 to 5 sentences, each a plain statement with linked figures, e.g. [1.41% of rental apartments](#f1) were vacant and available in 2023, the lowest since 1968."
  ],
  "chart": {
    "title": "Sentence-case chart title that says what is shown, e.g. Rent Guidelines Board increases for one-year leases, 1990 to 2026",
    "kind": "line",            // "line" or "bar"
    "unit": "percent",          // what the y values are, e.g. "percent", "people", "dollars (billions)"
    "x_label": "Year the vote took effect",
    "series": [ { "label": "One-year lease", "points": [[1990, 4.5], [1991, 5.5]] } ],
    "source_name": "Rent Guidelines Board, apartment orders history",
    "source_url": "https://...",            // the page or API you got the numbers from
    "method": "How you got the numbers, exactly: API query, table name, any calculation.",
    "as_of": "June 2026",
    "note": "Anything a reader needs to read it right (e.g. a year with two rates; partial year)."
  },
  "how_it_works": {
    "title": "How rent-stabilized rents are set",
    "steps": [ { "head": "Short step heading", "body": "1-3 sentences with [linked figures](#f4)." } ]
  },
  "in_charge": [
    { "role": "Commissioner, Department of Housing Preservation and Development", "name": "Full Name", "since": "January 2026", "fact": "f9" }
  ],
  "levers": [
    {
      "id": "housing-rent-freeze",
      "name": "Freeze rents on stabilized apartments",
      "what": "1-2 sentences: what this lever does.",
      "holder": "board",
      "holder_detail": "Rent Guidelines Board: nine members, all appointed by the mayor, vote every June.",
      "holder_fact": "f5",
      "also_needs": [],
      "status": "in_effect",
      "status_detail": "Dated sentence on where it stands now, e.g. The board voted 5-4 on June 26, 2026 for a 0% increase on one-year leases.",
      "status_fact": "f6",
      "for": [ { "who": "Mayor Zohran Mamdani", "argument": "One sentence, plain, attributed.", "fact": "f7" } ],
      "against": [ { "who": "Rent Stabilization Association (landlord group)", "argument": "One sentence.", "fact": "f8" } ],
      "proposed_by": "Who proposed it, if relevant"
    }
  ],
  "calendar": [ { "date": "2027-06", "event": "What happens and who decides", "fact": "f10" } ],
  "glossary": [ { "term": "Rent stabilization", "definition": "1-2 plain sentences." } ],
  "go_deeper": [ { "title": "Exact title", "url": "https://...", "publisher": "Furman Center", "kind": "report", "why": "Up to 12 words on what it adds." } ],
  "josh_tools": [ "exact titles from josh-tools.json that fit this issue" ],
  "facts": [
    {
      "id": "f1",
      "claim": "The rental vacancy rate was 1.41% in 2023.",
      "value": "1.41%",
      "as_of": "2023",
      "publisher": "NYC Department of Housing Preservation and Development",
      "title": "2023 New York City Housing and Vacancy Survey: Initial Findings",
      "url": "https://...",
      "quote": "verbatim text from the page",
      "notes": ""
    }
  ]
}
```

`holder` must be exactly one of:
- `mayor`: the mayor and city agencies can do it alone (executive order, agency rule, administrative action, appointment, how money already budgeted is spent)
- `city_law`: needs a local law or the city budget, so the mayor and the City Council together (the Council can override a veto)
- `board`: an appointed city or regional board decides (Rent Guidelines Board, MTA board, Panel for Educational Policy, City Planning Commission, Board of Correction, Water Board and so on). Say in `holder_detail` who appoints its members.
- `albany`: needs state law or the state budget (governor and legislature), including anything that needs the state to let the city do it (most taxes)
- `washington`: federal law, funding or agencies
- `voters`: a ballot question (charter revision, state constitutional amendment)
- `courts`: a court order, consent decree, settlement or court-appointed monitor controls it

`also_needs` lists any other holders whose action is also required (same vocabulary).

`status` must be exactly one of: `in_effect` (law or policy in place), `underway` (being carried out, piloted or phased in), `pending` (formally introduced, in negotiation or in litigation now), `proposed` (proposed by a named official or group, no formal action), `stalled` (introduced or proposed earlier, no movement in the past year or blocked), `rejected` (voted down, vetoed, struck down or withdrawn).

## Size targets

- 25 to 45 facts. 4 to 7 levers, mixing what the Mamdani administration is pushing, what is already in effect and serious proposals from others (Council, Albany, the governor, think tanks, advocates, business groups). 4 to 7 steps in how_it_works. 2 to 5 people in in_charge. 3 to 8 calendar items for 2027. 6 to 12 glossary terms. 4 to 8 go_deeper links. 2 to 6 josh_tools.
- The chart: a real annual (or monthly) series, at least 10 points, ideally 15+ years, pulled from the data source itself, not typed from an article. Put the exact API URL or table in `source_url` and `method`.

`josh_tools`: the site owner has 149 New York City tools; the list with titles, URLs and descriptions is at `build/josh-tools.json`. Pick the ones that genuinely go deeper on your issue; copy titles exactly.

When you finish, reply with a short report (under 150 words): counts of facts, levers and chart points; anything you could not verify; any judgment calls on `holder`.
