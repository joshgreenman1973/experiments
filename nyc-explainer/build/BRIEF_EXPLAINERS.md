# Brief: write explainers

Today is Thursday, December 10, 2026. Zohran Mamdani has been mayor of New York City since January 1, 2026. Your memory of 2025 and 2026 is incomplete: everything current must come from pages you fetch now.

The site is New York City Explainer (https://joshgreenman1973.github.io/experiments/nyc-explainer/), an experiment in translating Matt Moog's chicagoexplainer.com to New York City. Chicago Explainer has about 32 "explainers": focused pieces on one topic that sit under an issue. We are adding New York City counterparts. Each explainer is one JSON file at `data/explainers/<slug>.json`.

Read `build/RESEARCH_BRIEF.md` first: its "Anti-fabrication rules" and "Writing rules" apply in full. Every fact needs a URL you fetched in this session and a verbatim quote of 8 to 40 words copied from that page. A script re-downloads every URL and drops facts whose quote is not on the page.

To see the format you are matching, read one Chicago explainer, for example https://chicagoexplainer.com/explainers/why-murders-fell or https://chicagoexplainer.com/explainers/public-grocery-stores (fetch with curl and strip tags if WebFetch summarizes). Its parts: a question headline, a dek, 3 or 4 key figures, "In 30 seconds" (3 or 4 short blocks), a chart, a few sections explaining how it works and what the evidence says, "The debate" (two or three named camps, each with 2 or 3 points), and what to watch. Do not copy its text.

## Format

```json
{
  "slug": "why-murders-fell",
  "issue": "safety",
  "title": "Why did shootings and murders fall in New York City?",
  "dek": "Two or three sentences: the topic, the numbers that matter, the main disagreement. Figures linked.",
  "published": "Dec. 10, 2026",
  "key_stats": [
    {"value": "305", "label": "murders in 2025", "sub": "short context, e.g. down from 382 in 2024", "fact": "f1"}
  ],
  "thirty_seconds": [
    {"head": "The trend", "body": "One to three sentences with [linked figures](#f2)."}
  ],
  "chart": { same format as an issue chart in RESEARCH_BRIEF.md, or null },
  "sections": [
    {
      "head": "Sentence-case heading naming the subject",
      "intro": "Optional one or two sentences.",
      "items": [ {"head": "Short label", "body": "One to three sentences with [linked figures](#f3)."} ],
      "paragraphs": [ "Use items OR paragraphs, not both. Paragraphs are 1 to 4 sentences." ]
    }
  ],
  "debate": {
    "question": "What should the city do next?",
    "sides": [
      {"label": "Plain name of the camp, e.g. Expand the program", "who": "Named people or groups in this camp", "points": [
        {"head": "Short point", "body": "One or two sentences, attributed to a named person or group, with [a linked source](#f9)."}
      ]}
    ]
  },
  "watch": [ {"date": "2027-01", "event": "What happens and who decides", "fact": "f10"} ],
  "go_deeper": [ {"title": "Exact title", "url": "https://...", "publisher": "...", "kind": "report", "why": "Up to 12 words."} ],
  "facts": [ {"id": "f1", "claim": "...", "value": "305", "as_of": "2025", "publisher": "...", "title": "...", "url": "https://...", "quote": "verbatim", "notes": ""} ]
}
```

`issue` must be one of: budget, housing, nycha, homelessness, safety, jails, schools, transit, economy, health, immigration, climate, government.

Size: 3 or 4 key_stats; 3 or 4 thirty_seconds blocks; 2 to 4 sections; a debate with 2 or 3 sides of 2 or 3 points each; 2 to 6 watch items; 3 to 6 go_deeper links; 15 to 35 facts. A chart is welcome where a real series exists (at least 8 points, pulled from the data source itself, with the exact API call or table in `method`); otherwise `"chart": null`.

## What makes these good

- Answer the question in the headline. A reader should finish knowing how the thing works, what it costs, who decides, what the evidence says and where the fight is.
- Be specific to New York City: name the law, the agency, the board, the vote, the dollar amount and the date.
- Name who decides each part (mayor alone, mayor and Council, an appointed board, Albany, Washington, voters or courts). That is this site's organizing idea.
- The debate must be fair: the strongest version of each camp, attributed to people who actually hold it, each with a fact. Include the Mamdani administration's position where it has one, and its critics'.
- Evidence sections should say what research found and how strong it is, citing the study or report itself where you can.
- Facts only in our own voice. No "crisis", "soaring", "landmark", "historic" unless quoted and attributed. No "not X, it is Y" sentences. No framing openers ("The key point:"). Write "New York City", never "NYC" except in proper names; spell out acronyms on first use in each field; no serial comma; curly quotes and apostrophes; sentence-case headings.

## Process

1. Research with WebSearch and WebFetch (load them with ToolSearch `select:WebSearch,WebFetch` if needed) and `curl` in Bash for data APIs and PDFs.
2. Write each file. Validate JSON with `python3 -c "import json;json.load(open('PATH'))"`.
3. Run `python3 build/verify.py <slug>` (the slug alone, e.g. `why-murders-fell`). It prints any fact it could not confirm. Fix or replace each one and rerun until nothing is listed.

When you finish, reply in under 150 words per explainer set: slugs written, fact counts, whether each has a chart, and anything you could not verify.
