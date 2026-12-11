#!/usr/bin/env python3
"""Build the New York City Explainer from data/issues/*.json.

Only facts that build/verify.py found on their source pages are used
(status verified or close, plus any listed in data/manual-verified.json).
A prose link to a dropped fact fails the build, so nothing goes out unsourced.

Usage: python3 build/build.py
"""
import datetime, html, json, os, re, sys
from collections import Counter, defaultdict
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
UPDATED = "Dec. 10, 2026"
SITE = "New York City Explainer"
REPO_ISSUES = "https://github.com/joshgreenman1973/experiments/issues/new?title=New%20York%20City%20Explainer%3A%20"

CHI = "https://chicagoexplainer.com/"
ORDER = ["budget", "housing", "nycha", "homelessness", "safety", "jails", "schools", "transit",
         "economy", "health", "immigration", "climate", "government"]

SHORT = {"budget": "Budget", "housing": "Housing", "nycha": "Public housing", "homelessness": "Homelessness",
         "safety": "Safety", "jails": "Jails", "schools": "Schools", "transit": "Transit", "economy": "Economy",
         "health": "Health", "immigration": "Immigration", "climate": "Climate", "government": "Government"}
UTIL = [("explainers/", "Explainers", "explainers"), ("data/", "Data", "data"), ("#board", "Lever board", "board"), ("calendar/", "What’s next", "calendar"), ("glossary/", "Glossary", "glossary"),
        ("sources/", "Sources", "sources"), ("about/", "About", "about")]
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Crect width='16' height='16' fill='%23111311'/%3E"
        "%3Crect x='3' y='3' width='10' height='10' fill='%23ff6a45'/%3E%3C/svg%3E")

HOLDERS = [
    ("mayor", "City Hall alone", "The mayor and city agencies can do it by order, rule, appointment or how they spend money already budgeted."),
    ("city_law", "Mayor and Council", "Needs a local law or the city budget. The mayor signs or vetoes; the Council can override with two-thirds."),
    ("board", "Appointed boards", "An appointed board decides, such as the Rent Guidelines Board or the Metropolitan Transportation Authority board."),
    ("voters", "Voters", "Needs a ballot question: a charter change or a state constitutional amendment."),
    ("albany", "Albany", "Needs state law or the state budget, passed by the legislature and signed by the governor."),
    ("washington", "Washington", "Federal law, federal money or a federal agency decides."),
    ("courts", "Courts", "A court order, consent decree, settlement or court-appointed monitor controls it."),
]
HNAME = {h[0]: h[1] for h in HOLDERS}
STATUS = [("in_effect", "In effect"), ("underway", "Under way"), ("pending", "Pending"),
          ("proposed", "Proposed"), ("stalled", "Stalled"), ("rejected", "Rejected")]
SNAME = dict(STATUS)
SDESC = {"in_effect": "law or policy in place", "underway": "being carried out or phased in",
         "pending": "introduced, in negotiation or in court", "proposed": "proposed, no formal action yet",
         "stalled": "no movement in the past year", "rejected": "voted down, vetoed or struck down"}

E = html.escape


_LK = re.compile(r"\[([^\]]+)\]\(#f[\w-]+\)")


def plain(s):
    """Prose with the source-link markup removed."""
    return _LK.sub(lambda m: m.group(1), s or "")


def jsafe(d):
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def load():
    issues = {}
    for f in os.listdir(os.path.join(DATA, "issues")):
        if f.endswith(".json"):
            d = json.load(open(os.path.join(DATA, "issues", f), encoding="utf-8"))
            issues[d["slug"]] = d
    rp = os.path.join(ROOT, "build", "verify-report.json")
    report = json.load(open(rp)) if os.path.exists(rp) else {}
    mp = os.path.join(DATA, "manual-verified.json")
    manual = set(json.load(open(mp))) if os.path.exists(mp) else set()
    xd = os.path.join(DATA, "explainers")
    for f in sorted(os.listdir(xd)) if os.path.isdir(xd) else []:
        if f.endswith(".json"):
            try:
                x = json.load(open(os.path.join(xd, f), encoding="utf-8"))
            except ValueError as e:
                print("  ! skipped explainer", f, e)
                continue
            if x.get("slug") and x.get("issue") in ORDER:
                EXPL[x["slug"]] = x
    bp = os.path.join(DATA, "benchmarks.json")
    if os.path.exists(bp):
        BENCH.update(json.load(open(bp, encoding="utf-8")))
    return issues, report, manual


EXPL = {}
BENCH = {}


def ok_facts(key, facts, report, manual):
    """Only facts the checker found on their source pages."""
    ok, bad = {}, 0
    for f in facts:
        k = f"{key}:{f['id']}"
        if report.get(k, {}).get("status") in ("verified", "close") or k in manual:
            ok[f["id"]] = f
        else:
            bad += 1
    return ok, bad


class Page:
    def __init__(self, slug, facts):
        self.slug = slug
        self.facts = facts          # id -> fact (verified only)
        self.used = []              # fact ids in order of first use
        self.errors = []

    def link(self, fid, text):
        f = self.facts.get(fid)
        if not f:
            self.errors.append(f"{self.slug}: link to unverified or missing fact {fid} ({text!r})")
            return E(text)
        if fid not in self.used:
            self.used.append(fid)
        return f'<a class="f" href="{E(f["url"])}" data-k="{self.slug}:{fid}" target="_blank" rel="noopener">{E(text)}</a>'

    def md(self, s):
        """Escape text and turn [text](#fN) into source links."""
        if not s:
            return ""
        out, pos = [], 0
        for m in re.finditer(r"\[([^\]]+)\]\(#(f[\w-]+)\)", s):
            out.append(E(s[pos:m.start()]))
            out.append(self.link(m.group(2), m.group(1)))
            pos = m.end()
        out.append(E(s[pos:]))
        return "".join(out)

    def cite(self, fid, text="source"):
        if not fid:
            return ""
        return " " + self.link(fid, text) if fid in self.facts else ""


def head(title, desc, depth, extra=""):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gloock&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}../house-style/house.css?v=6">
<link rel="stylesheet" href="{up}site.css?v=5">
<link rel="icon" href="{ICON}">
<script>document.documentElement.className += " js";</script>
{extra}</head>
<body>
<div class="sheet">
"""


def bar(depth, current=""):
    """Two rows on every page: the site and its reference pages, then all the issues."""
    up = "../" * depth

    def a(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{up}{href}"{cur}>{label}</a>'
    util = "".join(a(h, lab, k) for h, lab, k in UTIL)
    iss = "".join(a(f"{sl}/", SHORT[sl], sl) for sl in ORDER if sl in TITLES)
    return (f'<a class="skip" href="#main">Skip to content</a>\n'
            f'<header class="top"><div class="top1"><a class="home" href="{up or "./"}">{SITE}</a>'
            f'<nav class="util" aria-label="Site">{util}</nav>'
            f'<button class="mbtn" type="button" aria-expanded="false" aria-controls="inav">Issues and more</button></div>'
            f'<nav class="inav" id="inav" aria-label="Issues"><span class="ilab">Issues</span>{iss}<span class="mutil">{util}</span></nav></header>\n'
            f'<p class="xnote">This site is an experiment to see how Matt Moog’s <a href="{CHI}">Chicago Explainer</a> translates to New York City. '
            f'All credit for the idea and the format goes to Moog, who built that site. <a href="{up}about/">More about this</a>.</p>\n')


def foot(depth, facts_js):
    up = "../" * depth
    return f"""<footer class="foot">
<p>This site is an experiment to see how <a href="https://chicagoexplainer.com/">Chicago Explainer</a>, Matt Moog’s nonpartisan guide to Chicago’s issues, translates to New York City. Moog built that site, and all credit for the idea and the format goes to Moog. Moog had no part in this version and the two sites are not affiliated.</p>
<p>Updated {UPDATED}. Every figure links to its source; hover over one to see the line it rests on. Found an error? <a href="{REPO_ISSUES}">Report it</a>. <a href="{up}about/">How this was made</a>.</p>
<p><button class="aic" aria-expanded="false">And please read this AI caution.</button></p>
<div class="aic-text">The concept, the choice of issues and the editorial rules were set by the author, a human. Research drafts, data pulls and the code were done mostly by Anthropic’s Claude and Claude Code under that direction. Quality checks: every fact on the site carries a source link and a verbatim quote, and a script downloaded each source page and confirmed the quote appears there before the fact could be published; facts that failed were cut or re-sourced. Chart series were pulled from the publishers’ own tables or APIs, not typed from articles. AI can still make mistakes that survive checks like these, so if something looks wrong, please report it.</div>
</footer>
</div>
<script>window.FACTS={facts_js};</script>
<script src="{up}site.js?v=5"></script>
</body>
</html>
"""


def facts_js(pages):
    d = {}
    for p in pages:
        for fid in p.used:
            f = p.facts[fid]
            d[f"{p.slug}:{fid}"] = {"p": publisher_of(f), "t": f.get("title", ""),
                                    "a": f.get("as_of", ""), "q": f.get("quote", "")}
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def mark(h, s):
    return f'<i class="mk h-{h}" aria-hidden="true"></i>'


TITLES = {}


def mirror_note(lv):
    m = lv.get("mirror_of")
    if not m:
        return ""
    slug = m.split("-")[0]
    return f'<span>More on this lever: <a href="../{slug}/#{E(m)}">{E(TITLES.get(slug, slug))}</a></span>'


def lever_holders(lv):
    # a local law already involves the mayor, so "also needs: City Hall" adds nothing there
    return [lv["holder"]] + [h for h in lv.get("also_needs", []) if h in HNAME and h != lv["holder"]
                             and not (lv["holder"] == "city_law" and h == "mayor")]


def build_issue(d, facts, all_levers):
    p = Page(d["slug"], facts)
    slug = d["slug"]
    o = [head(f'{d["title"]}: {SITE}', d.get("dek") or d["question"], 1), bar(1, slug)]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / {E(d["title"])}</span><span>Updated {UPDATED}</span></div>\n')
    o.append('<div class="page"><div class="main">')
    o.append(f'<div class="head" id="main"><h1>{E(d["title"])}</h1><p class="finding">{E(d["question"])}</p>')
    o.append('<ul class="sum">' + "".join(f"<li>{p.md(s)}</li>" for s in d.get("summary", [])) + "</ul></div>\n")
    present = [("main", "Summary")]

    nums = [x for x in d.get("in_numbers", []) if x.get("fact") in facts]
    if nums:
        o.append(nums_html(p, nums))
    charts = [ch for ch in [d.get("chart")] + d.get("more_charts", []) if ch and ch.get("series")]
    if charts:
        present.append(("trend", "The numbers"))
        o.append(trend_html(charts, slug))
    cmp_ = compare_html(slug)
    if cmp_:
        present.append(("compare", "How it compares"))
        o.append(cmp_)

    o.append("@@TOC@@")

    # levers
    levers = d.get("levers", [])
    by_h = defaultdict(list)
    for lv in levers:
        by_h[lv["holder"]].append(lv)
    mini = []
    for h, name, _ in HOLDERS:
        items = "".join(f'<a href="#{E(lv["id"])}" class="s-{lv["status"]}">{mark(h, lv["status"])}<span>{E(lv["name"])}</span></a>' for lv in by_h.get(h, []))
        mini.append(f'<div class="h-{h}{" off" if not items else ""}"><b>{name}</b>{items}</div>')
    present.append(("levers", "Levers"))
    o.append(f'<section class="sec" id="levers"><h2>Levers, and who holds them</h2>'
             f'<p class="intro">Each change below sits with whoever has the legal power to make it. Color marks the holder; the fill of each square marks where it stands (see the <a href="../#board">key on the front page</a>).</p>'
             f'<div class="mini">{"".join(mini)}</div>')
    for lv in levers:
        hs = lever_holders(lv)
        also = [HNAME[h] for h in hs[1:]]
        if not lv.get("mirror_of"):   # a lever shared by two issues counts once on the board
            all_levers.append({"issue": slug, "title": d["title"], **lv})
        o.append(f'<article class="lever" id="{E(lv["id"])}"><p class="tag s-{lv["status"]}"><span class="who h-{lv["holder"]}">{mark(lv["holder"], lv["status"])}{HNAME[lv["holder"]]}</span>'
                 f'{"<span>Also needs: " + ", ".join(also) + "</span>" if also else ""}<span>{SNAME[lv["status"]]}</span>{mirror_note(lv)}</p>'
                 f'<h3>{E(lv["name"])}</h3><p class="what">{p.md(lv.get("what", ""))}</p>'
                 f'<p class="status"><b>Who decides.</b> {p.md(lv.get("holder_detail", ""))}{p.cite(lv.get("holder_fact"))}</p>'
                 f'<p class="status"><b>Where it stands.</b> {p.md(lv.get("status_detail", ""))}{p.cite(lv.get("status_fact"))}</p>'
                 + (f'<p class="status"><b>What could hold it up.</b> {p.md(lv["hold_up"])}</p>' if lv.get("hold_up") else ""))
        sides = []
        for key, label, cls in (("for", "The case for", "pro"), ("against", "The case against", "con")):
            items = [x for x in lv.get(key, []) if x.get("fact") in facts]
            for x in lv.get(key, []):
                if x.get("fact") not in facts:
                    p.errors.append(f"{slug}: argument dropped, fact {x.get('fact')} unverified ({x.get('who')})")
            if items:
                lis = "".join(f'<li><b>{E(x["who"])}</b>{p.md(x["argument"])}{p.cite(x["fact"])}</li>' for x in items)
                sides.append(f'<div class="{cls}"><h4>{label}</h4><ul>{lis}</ul></div>')
            else:
                sides.append(f'<div class="{cls} none"><h4>{label}</h4><p>None found in the sources checked for this page.</p></div>')
        if any("<ul>" in x for x in sides):
            o.append(f'<div class="sides">{"".join(sides)}</div>')
        o.append("</article>\n")
    o.append("</section>\n")

    hw = d.get("how_it_works")
    if hw:
        present.append(("how", "How it works"))
        o.append(f'<section class="sec" id="how"><h2>{E(hw["title"])}</h2><ol class="steps">' +
                 "".join(f'<li><div><h3>{E(s["head"])}</h3><p>{p.md(s["body"])}</p></div></li>' for s in hw["steps"]) + "</ol></section>\n")

    st = stakeholders_html(levers, facts)
    if st:
        present.append(("stand", "Who stands where"))
        o.append(st)
    ic = [x for x in d.get("in_charge", []) if x.get("fact") in facts]
    dec = decides_html(p, d, facts)
    if dec or ic:
        present.append(("charge", "Who decides"))
        o.append('<section class="sec" id="charge"><h2>Who decides, and who answers for it</h2>' + dec)
        if ic:
            o.append(('<h3 class="sub">The people in charge now</h3>' if dec else "") + '<ul class="who">' +
                     "".join(f'<li>{p.link(x["fact"], x["name"])}<span>{E(x["role"])}{since(x.get("since"))}</span></li>' for x in ic) + "</ul>")
        o.append("</section>\n")

    cal = [x for x in d.get("calendar", []) if not x.get("fact") or x["fact"] in facts]
    if cal:
        present.append(("next", "What’s next"))
        o.append('<section class="sec" id="next"><h2>What’s next</h2><ul class="cal">' +
                 "".join(f'<li><time>{E(fmt_date(x["date"]))}</time><div>{p.md(x["event"])}{p.cite(x.get("fact"))}</div></li>' for x in sorted(cal, key=lambda x: datekey(x["date"]))) +
                 "</ul></section>\n")

    xs = [x for x in EXPL.values() if x["issue"] == slug]
    if xs:
        present.append(("explainers", "Explainers"))
        o.append(f'<section class="sec" id="explainers"><h2>Explainers on {E(SHORT[slug].lower())}</h2>'
                 f'<p class="intro">Longer pieces on one question each: how it works, what the evidence says and where the argument is.</p>'
                 f'<div class="xcards">{"".join(xcard(x, "../") for x in xs)}</div></section>\n')
    gl = d.get("glossary", [])
    if gl:
        present.append(("terms", "Terms"))
        o.append('<section class="sec" id="terms"><h2>Terms</h2><dl class="gl">' +
                 "".join(f'<div><dt>{E(g["term"])}</dt><dd>{E(g["definition"])}</dd></div>' for g in gl) + "</dl></section>\n")

    tools = {t["t"]: t for t in json.load(open(os.path.join(ROOT, "build", "josh-tools.json"), encoding="utf-8"))}
    deeper = []
    for t in d.get("josh_tools", []):
        if t in tools:
            deeper.append(f'<li><a href="{E(tools[t]["u"])}">{E(t)}</a><span>{E(tools[t]["d"])}</span></li>')
    outside = [f'<li><a href="{E(g["url"])}" target="_blank" rel="noopener">{E(g["title"])}</a><span>{E(srcname(g["publisher"]))}. {E(g.get("why", ""))}</span></li>' for g in d.get("go_deeper", [])]
    if deeper or outside:
        present.append(("deeper", "Go deeper"))
        o.append('<section class="sec" id="deeper"><h2>Go deeper</h2>')
        if deeper:
            o.append('<p class="intro">Maps and trackers by this site’s author that go further on this issue:</p><ul class="deeper">' + "".join(deeper) + "</ul>")
        if outside:
            o.append(f'<p class="intro" style="margin-top:22px">Outside reading:</p><ul class="deeper">{"".join(outside)}</ul>')
        o.append("</section>\n")

    # sources used on this page
    srcs = []
    for fid in p.used:
        f = facts[fid]
        srcs.append(f'<li>{E(f["claim"])} <span class="m">{E(publisher_of(f))}, {E(f.get("as_of", ""))}. <a href="{E(f["url"])}" target="_blank" rel="noopener">{E(f.get("title") or urlparse(f["url"]).netloc)}</a></span>'
                    f'<details><summary>The line this rests on</summary>“{E(f["quote"])}”</details></li>')
    o.append(f'<section class="sec" id="sources"><h2>Sources for this page</h2><p class="intro">{len(p.used)} facts from {len({urlparse(facts[f]["url"]).netloc for f in p.used})} websites. Each was checked against its source page.</p><ul class="srcs">{"".join(srcs)}</ul></section>\n')
    present.append(("sources", "Sources"))
    # previous and next issue
    order = [x for x in ORDER if x in TITLES]
    i = order.index(slug)
    prv = (f'<a class="prev" href="../{order[i - 1]}/"><span>Previous issue</span><b>{E(TITLES[order[i - 1]])}</b></a>' if i > 0
           else '<a class="prev" href="../#issues"><span>Back to</span><b>All 13 issues</b></a>')
    nxt = (f'<a class="next" href="../{order[i + 1]}/"><span>Next issue</span><b>{E(TITLES[order[i + 1]])}</b></a>' if i < len(order) - 1
           else '<a class="next" href="../#board"><span>Back to</span><b>The lever board</b></a>')
    o.append(f'<nav class="pn" aria-label="More issues">{prv}{nxt}</nav>\n')
    # right-hand rail on wide screens, a row of links on narrow ones
    rl = []
    for sid, lab in present:
        rl.append(f'<a href="#{sid}">{lab}</a>')
        if sid == "levers":
            rl.append('<div class="rlv">' + "".join(
                f'<a href="#{E(lv["id"])}" class="s-{lv["status"]} h-{lv["holder"]}"><i class="mk" aria-hidden="true"></i><span>{E(lv["name"])}</span></a>'
                for lv in levers) + "</div>")
    o.append(f'</div><aside class="rail" aria-label="On this page"><div class="railin"><b>On this page</b>{"".join(rl)}</div></aside></div>\n')
    o.append(foot(1, facts_js([p])))
    toc = '<nav class="toc" aria-label="On this page">' + "".join(f'<a href="#{a}">{b}</a>' for a, b in present[1:]) + "</nav>\n"
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    open(os.path.join(ROOT, slug, "index.html"), "w", encoding="utf-8").write("".join(o).replace("@@TOC@@", toc))
    return p



# ---------- pieces shared by issue and explainer pages ----------

INKS = ["accent", "cobalt", "sun", "mint", "lilac", "cyan"]


def nums_html(p, nums, cls="nums"):
    out = []
    for x in nums:
        f = p.facts[x["fact"]]
        sub = f'<span class="sb">{p.md(x["sub"])}</span>' if x.get("sub") else ""
        out.append(f'<div><b>{E(x["value"])}</b><span class="lb">{p.md(x["label"])}</span>{sub}'
                   f'<span class="src">{p.link(x["fact"], publisher_of(f))}</span></div>')
    return f'<div class="{cls}">{"".join(out)}</div>\n'


def tab_name(ch):
    if ch.get("tab"):
        return ch["tab"]
    t = ch["title"].split(",")[0]
    t = re.sub(r"\s*\(?\b(1[89]|20)\d\d\b.*$", "", t).strip()
    t = re.sub(r"\s+(in|for) New York City$", "", t)
    t = t.replace("the New York City Police Department", "police").replace("New York City’s ", "the ").replace("in New York City ", "in ")
    t = re.sub(r"^New York City\s+", "", t)
    t = re.sub(r"\s+(per year|by year|by fiscal year|by month|in Department of Education)$", "", t)
    t = re.sub(r"^(Annual|Yearly)\s+", "", t)
    t = re.sub(r"\s+in$", "", t)
    t = {"Spending": "Total spending"}.get(t, t)
    return t[:1].upper() + t[1:]


def srcname(n):
    return re.sub(r"\bNYC (?!Open Data|Health \+)", "New York City ", n or "")


def chart_html(ch, cid, hidden=False):
    spec = {"title": ch["title"], "unit": ch.get("unit", ""), "kind": ch.get("kind", "line"),
            "series": [{"label": s["label"], "points": [numx(pt) for pt in s["points"]]} for s in ch["series"]]}
    keys = "".join(f'<span class="key"><i style="background:var(--{INKS[i % 6]})"></i>{E(s["label"])}</span>'
                   for i, s in enumerate(ch["series"])) if len(ch["series"]) > 1 else ""
    return (f'<div class="mchart" id="{cid}"{" hidden" if hidden else ""} role="tabpanel"><div class="figcap"><b>{E(ch["title"])}</b><span>{keys}</span></div>'
            f'<div class="chart"><script type="application/json">{jsafe(spec)}</script><div class="plot"></div><div class="readout"></div></div>'
            f'<div class="stats" aria-live="polite"></div>'
            f'<div class="chartmeta">Source: <a href="{E(ch["source_url"])}" target="_blank" rel="noopener">{E(srcname(ch["source_name"]))}</a>'
            f'{", " + E(ch["as_of"]) if ch.get("as_of") else ""}. {E(ch.get("note", ""))}'
            f'<details><summary>How these numbers were pulled</summary><p>{E(ch.get("method", ""))}</p></details></div></div>')


def trend_html(charts, slug, head="The numbers"):
    pick = ""
    if len(charts) > 1:
        pick = (f'<p class="mlab">{len(charts)} measures for this issue. Pick one.</p><div class="mpick" role="tablist">' +
                "".join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" aria-controls="{slug}-m{i}">{E(tab_name(ch))}</button>'
                        for i, ch in enumerate(charts)) + "</div>")
    body = "".join(chart_html(ch, f"{slug}-m{i}", hidden=i > 0) for i, ch in enumerate(charts))
    return f'<section class="fig trend" id="trend"><h2>{head}</h2>{pick}{body}</section>\n'


BENCH_FOR = {
    "housing": ["median_rent", "rent_burden", "homeownership", "permits_per_1000"],
    "safety": ["homicide_rate"],
    "transit": ["transit_commute", "transit_trips"],
    "economy": ["median_income", "unemployment", "poverty", "bachelors"],
    "immigration": ["foreign_born"],
    "budget": ["budget_per_resident"],
    "government": ["population", "density", "land_area"],
}


def bfmt(v, m):
    if v is None:
        return "n/a"
    f = m.get("format", "dec1")
    if f == "int":
        return f"{round(v):,}"
    if f == "usd":
        return f"${round(v):,}"
    if f == "pct1":
        return f"{v:.1f}%"
    if f == "dec2":
        return f"{v:,.2f}"
    return f"{v:,.1f}"


def rank_of(m, city):
    vals = {c: v for c, v in m["values"].items() if v is not None}
    if city not in vals:
        return None, len(vals)
    order = sorted(vals, key=lambda c: -vals[c])
    return order.index(city) + 1, len(vals)


def ordinal(n):
    return "1st 2nd 3rd".split()[n - 1] if n <= 3 else f"{n}th"


def rank_text(m, city="New York"):
    r, n = rank_of(m, city)
    if r is None:
        return ""
    if r == 1:
        return f"Highest of {n}"
    if r == n:
        return f"Lowest of {n}"
    return f"{ordinal(r)} highest of {n}"


def bars_html(m, up=""):
    vals = [(c, v) for c, v in m["values"].items() if v is not None]
    if not vals:
        return ""
    vals.sort(key=lambda cv: -cv[1])
    top = max(abs(v) for _, v in vals) or 1
    rows = "".join(f'<li class="{"ny" if c == "New York" else ""}"><span class="c">{E(c)}</span><span class="br"><i style="width:{max(1.5, 100 * v / top):.1f}%"></i></span><span class="v">{bfmt(v, m)}</span></li>'
                   for c, v in vals)
    return (f'<div class="bm"><h3>{E(m["label"])}</h3><p class="bmu">{E(m.get("unit", ""))}, {E(str(m.get("year", "")))}. New York City: {E(rank_text(m).lower())}.</p>'
            f'<ol class="bars">{rows}</ol><p class="bms">Source: <a href="{E(m["source_url"])}" target="_blank" rel="noopener">{E(m["source_name"])}</a>. <a href="{up}data/#cities">Notes on this measure</a>.</p></div>')


def compare_html(slug):
    ms = {m["id"]: m for m in BENCH.get("measures", [])}
    use = [ms[i] for i in BENCH_FOR.get(slug, []) if i in ms]
    if not use:
        return ""
    return (f'<section class="sec" id="compare"><h2>How New York City compares</h2>'
            f'<p class="intro">New York City next to the nation’s other largest cities, by city limits. <a href="../data/">All the comparisons, with notes on each source</a>.</p>'
            f'<div class="bms-grid">{"".join(bars_html(m, "../") for m in use)}</div></section>\n')


def stakeholders_html(levers, facts):
    rows = []
    for lv in levers:
        sup = [x["who"] for x in lv.get("for", []) if x.get("fact") in facts]
        opp = [x["who"] for x in lv.get("against", []) if x.get("fact") in facts]
        if sup or opp:
            rows.append(f'<tr><th scope="row"><a href="#{E(lv["id"])}">{E(lv["name"])}</a></th>'
                        f'<td>{"".join(f"<span>{E(w)}</span>" for w in sup) or "<em>None found</em>"}</td>'
                        f'<td>{"".join(f"<span>{E(w)}</span>" for w in opp) or "<em>None found</em>"}</td></tr>')
    if not rows:
        return ""
    return ('<section class="sec" id="stand"><h2>Who stands where</h2>'
            '<p class="intro">Every person and group whose argument for or against a lever is cited above. Anyone not listed had no public position in the sources checked for this page.</p>'
            '<div class="tw"><table class="stake"><thead><tr><th>Lever</th><th>Makes the case for</th><th>Makes the case against</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div></section>\n")


DCOLS = [("federal", "Washington"), ("state", "Albany"), ("mayor", "Mayor and agencies"), ("council", "City Council"),
         ("board", "Appointed boards"), ("courts", "Courts")]
DROLE = {"decides": "Decides", "funds": "Funds", "has_say": "Has a say", "none": ""}


def decides_html(p, d, facts):
    out = []
    wd = d.get("who_decides")
    if wd and wd.get("levels"):
        lv = "".join(f'<div><span class="lvl">{E(x["level"])}</span><b>{E(x["verb"])}</b><p>{p.md(x["body"])}</p></div>' for x in wd["levels"])
        out.append(f'<p class="wdh">{p.md(wd.get("headline", ""))}</p><div class="wd">{lv}</div>')
    rows = [r for r in d.get("decisions", []) if not r.get("fact") or r["fact"] in facts]
    if rows:
        cols = [c for c in DCOLS if any((r.get("roles") or {}).get(c[0], "none") != "none" for r in rows)]
        hd = "".join(f"<th>{name}</th>" for _, name in cols)
        body = []
        for r in rows:
            cells = "".join(f'<td class="r-{(r.get("roles") or {}).get(k, "none")}">{DROLE.get((r.get("roles") or {}).get(k, "none"), "")}</td>' for k, _ in cols)
            body.append(f'<tr><th scope="row">{E(r["decision"])}<small>{p.md(r.get("note", ""))}</small></th>{cells}'
                        f'<td class="ask">{p.md(r.get("ask", ""))}{p.cite(r.get("fact"))}</td></tr>')
        out.append('<h3 class="sub">Who holds which decision</h3>'
                   '<p class="intro">Each row is a decision. <b>Decides</b> makes the final call; <b>funds</b> supplies money, often with conditions; <b>has a say</b> proposes, appoints, reviews or can block. The last column names who to ask today.</p>'
                   f'<div class="tw"><table class="dec"><thead><tr><th>Decision</th>{hd}<th>Who to ask today</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>')
    return "".join(out)


def xcard(x, up):
    return (f'<a class="xc" href="{up}explainers/{x["slug"]}/"><span class="k">Explainer · {E(SHORT[x["issue"]])}</span>'
            f'<b>{E(x["title"])}</b><span class="d">{E(plain(x.get("dek", ""))[:220])}{"…" if len(plain(x.get("dek", ""))) > 220 else ""}</span></a>')


def spark(ch):
    if not ch or not ch.get("series"):
        return ""
    pts = [numx(pt) for pt in ch["series"][0]["points"] if pt[1] is not None]
    if len(pts) < 2:
        return ""
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(0, min(ys)), max(ys)
    W, H = 132, 40

    def X(x):
        return 2 + (x - x0) / ((x1 - x0) or 1) * (W - 6)

    def Y(y):
        return 3 + (1 - (y - y0) / ((y1 - y0) or 1)) * (H - 6)
    d = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in zip(xs, ys))
    lab = lambda q: q[2] if len(q) > 2 else str(int(q[0]))
    return (f'<svg class="spk" viewBox="0 0 {W} {H}" aria-hidden="true"><polyline points="{d}"/><circle cx="{X(xs[-1]):.1f}" cy="{Y(ys[-1]):.1f}" r="3"/></svg>'
            f'<span class="yrs">{E(lab(pts[0]))} to {E(lab(pts[-1]))}</span>')



def since(s):
    if not s:
        return ""
    s = s.strip()
    if re.match(r"(?i)in office", s):
        return ", " + E(s[0].lower() + s[1:])
    return ", since " + E(s)


MONTHS = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]


def numx(pt):
    """Chart x values may be years (numbers) or 'YYYY-MM' strings; return [x, y, label?]."""
    x, y = pt[0], pt[1]
    if isinstance(x, str):
        m = re.match(r"^(\d{4})-(\d{2})", x)
        if m:
            yr, mo = int(m.group(1)), int(m.group(2))
            return [round(yr + (mo - 1) / 12, 4), y, f"{MONTHS[mo - 1]} {yr}"]
        return [float(x), y]
    return [x, y] + ([pt[2]] if len(pt) > 2 else [])


def datekey(s):
    return s + "-99" * ((10 - len(s)) // 3)


def fmt_date(s):
    try:
        if len(s) == 4:
            return "During " + s
        if len(s) == 7:
            return datetime.date(int(s[:4]), int(s[5:7]), 1).strftime("%B %Y")
        if len(s) == 10:
            dt = datetime.date(int(s[:4]), int(s[5:7]), int(s[8:]))
            mon = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."][dt.month - 1]
            return f"{mon} {dt.day}, {dt.year}"
    except ValueError:
        pass
    return s


def build_home(issues, pages, levers):
    n = len(levers)
    cnt = Counter(lv["holder"] for lv in levers)
    needs_albany = sum(1 for lv in levers if "albany" in lever_holders(lv))
    city_alone = cnt["mayor"] + cnt["city_law"]
    o = [head(SITE, "An experiment to see how Matt Moog’s Chicago Explainer translates to New York City: 13 issues, who can change them and what each side argues, with a source for every number.", 0), bar(0, "home")]
    o.append(f'<div class="strip"><span>{len(issues)} issues, {n} policy levers, {sum(len(p.used) for p in pages)} sourced facts</span><span>Updated {UPDATED}</span></div>\n')
    top = max(cnt.values())
    extra_albany = needs_albany - cnt["albany"]
    hold = "".join(f'<a class="h-{h}" href="#board" data-holder="{h}" title="{E(desc)}" aria-label="{name}: {cnt[h]} levers"><span class="nm">{name}</span>'
                   f'<span class="br"><i style="width:{100 * cnt[h] / top:.1f}%"></i></span><span class="ct">{cnt[h]}</span></a>'
                   for h, name, desc in HOLDERS)
    o.append(f'<div class="head home" id="main"><div><h1>{SITE}</h1>'
             f'<p class="finding">Of the {n} ways to change the city laid out here, {city_alone} can be done by City Hall and the City Council on their own and {needs_albany} need Albany.</p>'
             f'<p class="lede">This is an experiment. <a href="{CHI}">Chicago Explainer</a>, built by Matt Moog, lays out Chicago’s issues with the data, the case on each side and a source for every number. This site tries the same format on {len(issues)} New York City issues, with <a href="explainers/">{len(EXPL)} explainers</a> and <a href="data/">comparisons with other big cities</a>. Each proposed change is filed under whoever has the legal power to make it, and every figure links to its source.</p></div>'
             f'<div class="hold"><b>Who holds the {n} levers</b>{hold}'
             f'<p>Each lever is counted once, under its main holder; {extra_albany} more also need Albany’s sign-off. Pick a holder to see its levers on the board.</p></div></div>\n')
    # the issues, first
    pmap = {p.slug: p for p in pages}
    o.append(f'<section class="sec" id="issues"><h2>The {len(issues)} issues</h2>'
             '<p class="intro">Each row has the issue’s headline figure and its trend, the explainers that go deeper and who holds the levers to change it.</p>'
             '<div class="itab"><div class="ir hd"><span>Issue and headline figure</span><span>Trend</span><span>Explainers</span><span>Who holds the levers</span></div>')
    for k, slug in enumerate([x for x in ORDER if x in issues]):
        d = issues[slug]
        pg = pmap[slug]
        mine = [lv for lv in levers if lv["issue"] == slug]
        mine.sort(key=lambda lv: [h[0] for h in HOLDERS].index(lv["holder"]))
        marks = "".join(f'<span class="h-{lv["holder"]} s-{lv["status"]}"><i class="mk" aria-hidden="true"></i></span>' for lv in mine)
        hc = Counter(lv["holder"] for lv in mine)
        hl = ", ".join(f"{HNAME[h]} {c}" for h, c in sorted(hc.items(), key=lambda kv: (-kv[1], [x[0] for x in HOLDERS].index(kv[0]))))
        fig = ""
        nums = [x for x in d.get("in_numbers", []) if x.get("fact") in pg.facts]
        if nums:
            fig = f'<span class="hf"><b>{E(nums[0]["value"])}</b> {E(plain(nums[0]["label"]))}</span>'
        xs = [x for x in EXPL.values() if x["issue"] == slug]
        xl = "".join(f'<a href="explainers/{x["slug"]}/">{E(x["title"])}</a>' for x in xs[:3]) + (f'<a class="more" href="{slug}/#explainers">{len(xs) - 3} more</a>' if len(xs) > 3 else "")
        o.append(f'<div class="ir"><div class="i1"><span class="no">{k + 1:02d}</span><a class="t" href="{slug}/">{E(d["title"])}</a><span class="q">{E(d["question"])}</span>{fig}</div>'
                 f'<div class="i2">{spark(d.get("chart"))}</div>'
                 f'<div class="i3">{xl or "<span class=none>No explainer yet</span>"}</div>'
                 f'<div class="i4"><span class="tm">{marks}</span><span class="hl">{len(mine)} levers: {E(hl)}</span></div></div>')
    o.append('</div><p class="chartmeta">Headline figures come from each issue page, with their sources. The trend line is the issue page’s first chart; the dot is the latest point.</p></section>\n')
    # the board
    keys = "".join(f'<button class="h-{h}" data-holder="{h}" title="{E(desc)}">{mark(h, "")}{name} <span>{cnt[h]}</span></button>' for h, name, desc in HOLDERS)
    skey = "".join(f'<span class="s-{s}"><i class="mk" aria-hidden="true"></i><b>{name}</b> {SDESC[s]}</span>' for s, name in STATUS)
    o.append(f'<section class="sec" id="board"><h2>Who holds each lever</h2>'
             f'<p class="intro">All {n} levers from the {len(issues)} issue pages, placed under whoever has the legal power to pull them. Pick a holder to light up its levers, or search.</p>'
             f'<div class="hold mob"><b>Who holds the {n} levers</b>{hold}<p>Each lever is counted once, under its main holder; {extra_albany} more also need Albany’s sign-off.</p></div>'
             f'<div class="legend"><div><span class="lt">Color: who holds it</span><div class="hkey">{keys}</div></div>'
             f'<div><span class="lt">Fill: where it stands</span><div class="skey">{skey}</div></div></div>'
             f'<input id="lq" type="search" placeholder="Find a lever: rent, buses, Rikers…" aria-label="Find a lever">')
    rows = ['<div class="lrow hd"><div>Issue</div>' + "".join(f'<div class="h-{h}">{mark(h, "")}{name}</div>' for h, name, _ in HOLDERS) + "</div>"]
    for slug in ORDER:
        if slug not in issues:
            continue
        d = issues[slug]
        cells = []
        for h, name, _ in HOLDERS:
            items = "".join(
                f'<a class="lv s-{lv["status"]} h-{lv["holder"]}" data-h="{" ".join(lever_holders(lv))}" data-q="{E((lv["name"] + " " + plain(lv.get("what", "")) + " " + lv["title"]).lower())}" href="{slug}/#{E(lv["id"])}" title="{E(SNAME[lv["status"]])}{(" · also needs " + ", ".join(HNAME[x] for x in lever_holders(lv)[1:])) if len(lever_holders(lv)) > 1 else ""}">'
                f'<i class="mk" aria-hidden="true"></i><span>{E(lv["name"])}{"<sup>+" + str(len(lever_holders(lv)) - 1) + "</sup>" if len(lever_holders(lv)) > 1 else ""}</span></a>'
                for lv in levers if lv["issue"] == slug and lv["holder"] == h)
            cells.append(f'<div class="cell">{"<span class=hl>" + mark(h, "") + name + "</span>" if items else ""}{items}</div>' if items else '<div class="cell"></div>')
        rows.append(f'<div class="lrow"><div class="iss"><a href="{slug}/">{E(d["title"])}</a></div>{"".join(cells)}</div>')
    o.append(f'<div class="board">{"".join(rows)}</div>'
             f'<p class="chartmeta">A small +1 or +2 after a lever means it also needs sign-off from another holder; the lever page names which. Placement follows the law, rule or court order cited on each lever’s page.</p></section>\n')
    o.append(foot(0, "{}"))
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write("".join(o))


def build_explainer(x, facts):
    slug = x["slug"]
    p = Page("x-" + slug, facts)
    iss = x["issue"]
    o = [head(f'{x["title"]}: {SITE}', plain(x.get("dek", "")), 2), bar(2, "explainers")]
    o.append(f'<div class="strip"><span><a href="../../">{SITE}</a> / <a href="../">Explainers</a> / {E(SHORT[iss])}</span><span>Updated {UPDATED}</span></div>\n')
    o.append(f'<div class="head xhead" id="main"><p class="kick">Explainer · <a href="../../{iss}/">{E(TITLES[iss])}</a></p><h1 class="xt">{E(x["title"])}</h1>'
             f'<p class="lede">{p.md(x.get("dek", ""))}</p><p class="pub">Published {E(x.get("published", UPDATED))}</p></div>\n')
    ks = [k for k in x.get("key_stats", []) if k.get("fact") in facts]
    if ks:
        o.append(nums_html(p, ks, "nums xn"))
    t30 = x.get("thirty_seconds", [])
    if t30:
        o.append('<section class="sec" id="t30"><h2>In 30 seconds</h2><div class="t30">' +
                 "".join(f'<div><h3>{E(b["head"])}</h3><p>{p.md(b["body"])}</p></div>' for b in t30) + "</div></section>\n")
    ch = x.get("chart")
    if ch and ch.get("series"):
        o.append(trend_html([ch], "x-" + slug, "The numbers"))
    for i, sec in enumerate(x.get("sections", [])):
        o.append(f'<section class="sec xs" id="s{i + 1}"><h2>{E(sec["head"])}</h2>')
        if sec.get("intro"):
            o.append(f'<p class="intro">{p.md(sec["intro"])}</p>')
        if sec.get("items"):
            o.append('<div class="items">' + "".join(f'<div><h3>{E(it["head"])}</h3><p>{p.md(it["body"])}</p></div>' for it in sec["items"]) + "</div>")
        for para in sec.get("paragraphs", []):
            o.append(f"<p>{p.md(para)}</p>")
        o.append("</section>\n")
    db = x.get("debate")
    if db and db.get("sides"):
        sides = []
        for sd in db["sides"]:
            pts = "".join(f'<li><b>{E(pt["head"])}</b>{p.md(pt["body"])}{p.cite(pt.get("fact"))}</li>' for pt in sd.get("points", []))
            sides.append(f'<div><h3>{E(sd["label"])}</h3>{"<p class=sw>" + E(sd["who"]) + "</p>" if sd.get("who") else ""}<ol>{pts}</ol></div>')
        o.append(f'<section class="sec" id="debate"><h2>The debate</h2><p class="intro">{E(db.get("question", ""))}</p><div class="debate n{len(sides)}">{"".join(sides)}</div></section>\n')
    w = [y for y in x.get("watch", []) if not y.get("fact") or y["fact"] in facts]
    if w:
        o.append('<section class="sec" id="watch"><h2>What to watch</h2><ul class="cal">' +
                 "".join(f'<li><time>{E(fmt_date(y["date"]))}</time><div>{p.md(y["event"])}{p.cite(y.get("fact"))}</div></li>' for y in sorted(w, key=lambda y: datekey(y["date"]))) + "</ul></section>\n")
    gd = x.get("go_deeper", [])
    if gd:
        o.append('<section class="sec" id="deeper"><h2>Go deeper</h2><ul class="deeper">' +
                 "".join(f'<li><a href="{E(g["url"])}" target="_blank" rel="noopener">{E(g["title"])}</a><span>{E(srcname(g.get("publisher", "")))}. {E(g.get("why", ""))}</span></li>' for g in gd) + "</ul></section>\n")
    srcs = []
    for fid in p.used:
        f = facts[fid]
        srcs.append(f'<li>{E(f["claim"])} <span class="m">{E(publisher_of(f))}, {E(f.get("as_of", ""))}. <a href="{E(f["url"])}" target="_blank" rel="noopener">{E(f.get("title") or urlparse(f["url"]).netloc)}</a></span>'
                    f'<details><summary>The line this rests on</summary>“{E(f["quote"])}”</details></li>')
    o.append(f'<section class="sec" id="sources"><h2>Sources for this explainer</h2><p class="intro">{len(p.used)} facts from {len({urlparse(facts[f]["url"]).netloc for f in p.used})} websites. Each was checked against its source page.</p><ul class="srcs">{"".join(srcs)}</ul></section>\n')
    more = [y for y in EXPL.values() if y["issue"] == iss and y["slug"] != slug]
    o.append(f'<section class="sec"><h2>Keep exploring</h2><div class="xcards">'
             f'<a class="xc is" href="../../{iss}/"><span class="k">Issue</span><b>{E(TITLES[iss])}</b><span class="d">{E(ISSUES_Q.get(iss, ""))}</span></a>'
             f'{"".join(xcard(y, "../../") for y in more)}</div></section>\n')
    o.append(foot(2, facts_js([p])))
    os.makedirs(os.path.join(ROOT, "explainers", slug), exist_ok=True)
    open(os.path.join(ROOT, "explainers", slug, "index.html"), "w", encoding="utf-8").write("".join(o))
    return p


ISSUES_Q = {}


def build_explainers_index():
    o = [head(f"Explainers: {SITE}", "Explainers on New York City’s issues: how each thing works, what it costs, who decides and what each side argues.", 1), bar(1, "explainers")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / Explainers</span><span>Updated {UPDATED}</span></div>')
    o.append(f'<div class="head" id="main"><h1>Explainers</h1><p class="finding">{len(EXPL)} pieces that each take one question: how the thing works, what it costs, who decides and what each side argues.</p></div>')
    o.append('<section class="sec">')
    for iss in ORDER:
        xs = [x for x in EXPL.values() if x["issue"] == iss]
        if xs:
            o.append(f'<h2 class="xg"><a href="../{iss}/">{E(TITLES[iss])}</a></h2><div class="xcards">{"".join(xcard(x, "../") for x in xs)}</div>')
    o.append("</section>")
    o.append(foot(1, "{}"))
    os.makedirs(os.path.join(ROOT, "explainers"), exist_ok=True)
    open(os.path.join(ROOT, "explainers", "index.html"), "w", encoding="utf-8").write("".join(o))


def build_data(issues):
    o = [head(f"Data: {SITE}", "New York City next to the nation’s 10 largest cities, and every measure on this site.", 1), bar(1, "data")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / Data</span><span>Updated {UPDATED}</span></div>')
    ms = BENCH.get("measures", [])
    cities = BENCH.get("cities", [])
    o.append('<div class="head" id="main"><h1>Data</h1><p class="finding">New York City next to the nation’s largest cities, and every measure charted on this site.</p></div>')
    if ms and cities:
        byid = {m["id"]: m for m in ms}
        tiles = [byid[i] for i in ("population", "density", "median_income", "homicide_rate") if i in byid]
        o.append('<div class="nums dt">' + "".join(
            f'<div><b>{bfmt(m["values"].get("New York"), m)}</b><span class="lb">{E(m["unit"])}, {E(str(m.get("year", "")))}</span><span class="sb">{E(rank_text(m))}</span></div>' for m in tiles) + "</div>")
        groups = BENCH.get("groups") or [{"name": "", "measures": [m["id"] for m in ms]}]
        order = [i for g in groups for i in g["measures"] if i in byid]
        ghead = "".join(f'<th colspan="{len([i for i in g["measures"] if i in byid])}" class="grp">{E(g["name"])}</th>' for g in groups if any(i in byid for i in g["measures"]))
        mhead = "".join(f'<th class="sort" data-col="{j + 1}" title="Sort by {E(byid[i]["label"])}"><button type="button">{E(byid[i]["label"])}</button><small>{E(str(byid[i].get("year", "")))}</small></th>' for j, i in enumerate(order))
        rows = []
        for c in cities:
            tds = []
            for i in order:
                m = byid[i]
                v = m["values"].get(c)
                r, n = rank_of(m, c)
                cls = ""
                if v is not None and m.get("better") in ("high", "low") and n >= 7:
                    good = r <= 3 if m["better"] == "high" else r > n - 3
                    bad = r > n - 3 if m["better"] == "high" else r <= 3
                    cls = " best" if good else " worst" if bad else ""
                tds.append(f'<td class="num{cls}" data-v="{"" if v is None else v}">{bfmt(v, m)}{"<small>" + ordinal(r) + "</small>" if r else ""}</td>')
            rows.append(f'<tr class="{"ny" if c == "New York" else ""}"><th scope="row">{E(c)}</th>{"".join(tds)}</tr>')
        notes = "".join(f'<details><summary>{E(byid[i]["label"])}</summary><p>{E(byid[i].get("method", ""))} {E(byid[i].get("note", ""))} '
                        f'<a href="{E(byid[i]["source_url"])}" target="_blank" rel="noopener">{E(byid[i]["source_name"])}</a></p></details>' for i in order)
        o.append(f'<section class="sec" id="cities"><h2>New York City and the nation’s {len(cities)} largest cities</h2>'
                 '<p class="intro">City limits throughout, unless a note says otherwise. Under each figure is its rank, highest first. Where higher or lower is plainly better, the best three are tinted green and the worst three red. Select a column heading to sort.</p>'
                 f'<div class="tw"><table class="bench" id="bench"><thead><tr><th></th>{ghead}</tr><tr><th>City</th>{mhead}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
                 f'<h3 class="sub">Read before comparing</h3><div class="bnotes">{notes}</div>'
                 f'<p class="chartmeta">The numbers are pulled and computed by a script, <a href="https://github.com/joshgreenman1973/experiments/blob/main/nyc-explainer/build/fetch_benchmarks.py">fetch_benchmarks.py</a>, from each publisher’s own files. As of {E(BENCH.get("as_of", ""))}.</p></section>')
    # every chart on the site
    li = []
    for slug in ORDER:
        d = issues.get(slug)
        if not d:
            continue
        for i, ch in enumerate([c for c in [d.get("chart")] + d.get("more_charts", []) if c and c.get("series")]):
            pts = [numx(pt) for pt in ch["series"][0]["points"]]
            li.append(f'<li><a href="../{slug}/#trend">{E(ch["title"])}</a><span>{E(TITLES[slug])} · {E(srcname(ch["source_name"]))}</span></li>')
    for x in EXPL.values():
        ch = x.get("chart")
        if ch and ch.get("series"):
            li.append(f'<li><a href="../explainers/{x["slug"]}/#trend">{E(ch["title"])}</a><span>Explainer · {E(ch["source_name"])}</span></li>')
    o.append(f'<section class="sec" id="charts"><h2>Every chart on this site</h2><p class="intro">{len(li)} series, each pulled from the publisher’s own table or data feed.</p><ul class="deeper">{"".join(li)}</ul></section>')
    o.append(foot(1, "{}"))
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    open(os.path.join(ROOT, "data", "index.html"), "w", encoding="utf-8").write("".join(o))


def build_calendar(issues, pages):
    rows = []
    pmap = {p.slug: p for p in pages}
    for slug in ORDER:
        if slug not in issues:
            continue
        d = issues[slug]
        p = pmap[slug]
        for x in d.get("calendar", []):
            if x.get("fact") and x["fact"] not in p.facts:
                continue
            rows.append((x["date"], slug, d["title"], p, x))
    for xs in EXPL.values():
        p = pmap.get("x-" + xs["slug"])
        for x in xs.get("watch", []) if p else []:
            if x.get("fact") and x["fact"] not in p.facts:
                continue
            rows.append((x["date"], "x-" + xs["slug"], "Explainer: " + xs["title"], p, {**x, "event": x["event"]}))
    rows.sort(key=lambda r: datekey(r[0]))
    o = [head(f"What’s next: {SITE}", "Dates ahead for New York City’s biggest decisions.", 1), bar(1, "calendar")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / What’s next</span><span>Updated {UPDATED}</span></div>')
    o.append(f'<div class="head" id="main"><h1>What’s next</h1><p class="finding">{len(rows)} dates ahead across the 13 issues and the explainers, in order.</p></div>')
    o.append('<section class="sec">')
    used = []
    yr = None
    for date, slug, title, p, x in rows:
        if date[:4] != yr:
            o.append(("</ul>" if yr else "") + f'<h2 class="yr">{date[:4]}</h2><ul class="cal">')
            yr = date[:4]
        # reuse the issue page's fact keys so the hover card works
        txt = re.sub(r"\[([^\]]+)\]\(#(f[\w-]+)\)", lambda m: m.group(1), x["event"])
        src = ""
        if x.get("fact") in p.facts:
            f = p.facts[x["fact"]]
            src = f' <a class="f" href="{E(f["url"])}" data-k="{slug}:{x["fact"]}" target="_blank" rel="noopener">source</a>'
            used.append((slug, x["fact"], f))
        href = f"../explainers/{slug[2:]}/" if slug.startswith("x-") else f"../{slug}/"
        o.append(f'<li><time>{E(fmt_date(date))}</time><div>{E(txt)}{src}<small><a href="{href}">{E(title)}</a></small></div></li>')
    o.append("</ul></section>")
    fj = {f"{s}:{fid}": {"p": publisher_of(f), "t": f.get("title", ""), "a": f.get("as_of", ""), "q": f.get("quote", "")} for s, fid, f in used}
    o.append(foot(1, json.dumps(fj, ensure_ascii=False).replace("</", "<\\/")))
    os.makedirs(os.path.join(ROOT, "calendar"), exist_ok=True)
    open(os.path.join(ROOT, "calendar", "index.html"), "w", encoding="utf-8").write("".join(o))


def build_glossary(issues):
    terms = {}
    for slug in ORDER:
        for g in issues.get(slug, {}).get("glossary", []):
            k = g["term"].strip()
            if k.lower() not in {t.lower() for t in terms}:
                terms[k] = (g["definition"], slug, issues[slug]["title"])
    o = [head(f"Glossary: {SITE}", "Plain definitions of New York City government terms.", 1), bar(1, "glossary")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / Glossary</span><span>Updated {UPDATED}</span></div>')
    o.append(f'<div class="head" id="main"><h1>Glossary</h1><p class="finding">{len(terms)} terms from city government, in plain English.</p></div>')
    o.append('<section class="sec"><input id="gq" type="search" placeholder="Filter terms" aria-label="Filter terms"><dl class="gl">')
    for k in sorted(terms, key=lambda s: s.lower().lstrip("“\"")):
        dfn, slug, title = terms[k]
        o.append(f'<div><dt>{E(k)}</dt><dd>{E(dfn)} <a href="../{slug}/">{E(title)}</a></dd></div>')
    o.append("</dl></section>")
    o.append(foot(1, "{}"))
    os.makedirs(os.path.join(ROOT, "glossary"), exist_ok=True)
    open(os.path.join(ROOT, "glossary", "index.html"), "w", encoding="utf-8").write("".join(o))


PUB = {
    "amNY": "amNewYork", "City & State": "City & State New York",
    "CBS New York": "CBS News New York",
    "New York City Mayor’s Office": "New York City Office of the Mayor", "Office of the Mayor": "New York City Office of the Mayor",
    "Office of the Mayor, City of New York": "New York City Office of the Mayor",
    "New York City Mayor’s Office of Operations": "Mayor’s Office of Operations",
    "New York City Comptroller": "Office of the New York City Comptroller",
    "New York City Council (Legistar)": "New York City Council",
    "New York City Council Finance Division (data from city agencies)": "New York City Council Finance Division",
    "Associated Press via PBS NewsHour": "Associated Press via PBS News",
    "Census Reporter (U.S. Census Bureau American Community Survey 1-year)": "Census Reporter (U.S. Census Bureau data)",
    "Census Reporter (U.S. Census Bureau American Community Survey 2024 one-year data)": "Census Reporter (U.S. Census Bureau data)",
    "Legal Aid Society": "The Legal Aid Society", "NY1": "Spectrum News NY1", "Spectrum News": "Spectrum News NY1",
    "New York State Attorney General": "Office of the New York State Attorney General",
}
KEEP_NYC = ("NYC Open Data", "NYC Health + Hospitals", "NYC Votes", "NYC Public Schools")


def publisher_of(f):
    p = (f.get("publisher") or urlparse(f["url"]).netloc).strip()
    if p.startswith("NYC ") and not p.startswith(KEEP_NYC):
        p = "New York City " + p[4:]
    p = PUB.get(p, p)
    return {"New York City Mayor’s Office of Operations": "Mayor’s Office of Operations",
            "New York City Mayor’s Office": "New York City Office of the Mayor",
            "New York City Comptroller": "Office of the New York City Comptroller"}.get(p, p)


def page_href(s, up="../"):
    return f"{up}explainers/{s[2:]}/" if s.startswith("x-") else f"{up}{s}/"


def page_title(s):
    return ("Explainer: " + EXPL[s[2:]]["title"]) if s.startswith("x-") else TITLES.get(s, s)


def build_sources(issues, pages):
    by = defaultdict(list)
    for p in pages:
        for fid in p.used:
            f = p.facts[fid]
            by[publisher_of(f)].append((p.slug, f))
    total = sum(len(v) for v in by.values())
    top = max((len(v) for v in by.values()), default=1)
    o = [head(f"Sources: {SITE}", "Every source behind the New York City Explainer.", 1), bar(1, "sources")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / Sources</span><span>Updated {UPDATED}</span></div>')
    o.append(f'<div class="head" id="main"><h1>Sources</h1><p class="finding">{total} facts from {len(by)} publishers. Each one was checked against the page it came from.</p>'
             f'<p class="lede">A script downloaded every source and confirmed that the quoted line is on the page before the fact could be used. Below, publishers are listed by how often this site cites them. Open one to see each fact and the line it rests on.</p></div>')
    o.append('<section class="sec">')
    for pub, rows in sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())):
        items = "".join(f'<li>{E(f["claim"])} <span class="m">{E(f.get("as_of", ""))}. <a href="{E(f["url"])}" target="_blank" rel="noopener">{E(f.get("title") or urlparse(f["url"]).netloc)}</a> · <a href="{page_href(s)}">{E(page_title(s))}</a></span>'
                        f'<details><summary>The line this rests on</summary>“{E(f["quote"])}”</details></li>' for s, f in rows)
        o.append(f'<details class="pubd"><summary class="pub"><span>{E(pub)}<div class="pubbar" style="width:{max(2, 100 * len(rows) / top):.0f}%"></div></span><b>{len(rows)}</b></summary><ul class="srcs">{items}</ul></details>')
    o.append("</section>")
    o.append(foot(1, "{}"))
    os.makedirs(os.path.join(ROOT, "sources"), exist_ok=True)
    open(os.path.join(ROOT, "sources", "index.html"), "w", encoding="utf-8").write("".join(o))


def build_about(issues, pages, n_checked, n_dropped):
    o = [head(f"About: {SITE}", "An experiment to see how Matt Moog’s Chicago Explainer translates to New York City: credit, method and rules.", 1), bar(1, "about")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / About</span><span>Updated {UPDATED}</span></div>')
    o.append('<div class="head" id="main"><h1>About this site</h1><p class="finding">An experiment to see how Matt Moog’s Chicago Explainer translates to New York City.</p></div>')
    cited = sum(len(p.used) for p in pages)
    passed_line = (f"{n_checked} facts passed, and the pages cite {cited} of them."
                   + (f" {n_dropped} that could not be confirmed this way were left out." if n_dropped else ""))
    o.append(f'''<section class="sec">
<h2>Credit</h2>
<p>The idea and the format come from <a href="https://chicagoexplainer.com/">Chicago Explainer</a>, which Matt Moog built and launched in November 2026. That site takes Chicago’s issues one at a time, puts the data next to the case for and against each idea and cites everything. This site is an experiment to see whether the same approach works for New York City. All credit for the approach goes to Moog. Moog had no part in this version, the two sites are not affiliated and any errors here are this site’s own.</p>
<h2 style="margin-top:28px">What changed in the translation</h2>
<p>In New York City, the power to act on an issue often sits outside City Hall. Albany sets most taxes, rent law and the rules for schools. An appointed board sets rent increases for stabilized apartments. The Metropolitan Transportation Authority, a state body, runs the subway and buses. Federal judges oversee Rikers Island and the Housing Authority. So every policy idea on this site is filed under whoever holds the legal power to make it happen, and the front page puts all of them on one board. That placement is cited on each lever’s page.</p>
<h2 style="margin-top:28px">How it was made</h2>
<p>Each issue page was researched from primary sources where possible: city and state agency pages, NYC Open Data, the Independent Budget Office, the city and state comptrollers, court records and legislation, plus reporting from established newsrooms for recent events. Every fact was recorded with its source address and a verbatim line from the source. A script then downloaded each source and checked that the line appears there. {passed_line}</p>
<p>The charts are drawn from the publishers’ own tables or data feeds. Each chart says where its numbers came from and how they were pulled.</p>
<h2 style="margin-top:28px">Second pass, December 2026</h2>
<p>On Dec. 10, 2026, every fact on the issue pages was checked again: that its source still says what the page says, and that it is still current. Out-of-date figures, changed officeholders and lever statuses were updated, and secondary reprints were replaced with original sources where they could be found. The same pass added pieces modeled on Chicago Explainer: headline figures and several measures for each issue, a comparison with the nation’s largest cities, a table of who holds each decision, a list of who stands where on each lever and {len(EXPL)} explainers. The comparison figures are computed by a script from each publisher’s own files.</p>
<h2 style="margin-top:28px">Rules</h2>
<p>Arguments for and against each lever are attributed to the people and groups who make them, with a source. The site takes no position on any of them. Figures carry the date they measure. Descriptions avoid words that judge.</p>
<h2 style="margin-top:28px">Corrections</h2>
<p>Errors are fixed as soon as they are found. To report one, <a href="{REPO_ISSUES}">open a note here</a>.</p>
</section>''')
    o.append(foot(1, "{}"))
    os.makedirs(os.path.join(ROOT, "about"), exist_ok=True)
    open(os.path.join(ROOT, "about", "index.html"), "w", encoding="utf-8").write("".join(o))


def main():
    issues, report, manual = load()
    pages, levers, errors = [], [], []
    TITLES.update({k: v["title"] for k, v in issues.items()})
    n_ok = n_bad = 0
    ISSUES_Q.update({k: v["question"] for k, v in issues.items()})
    for slug in ORDER:
        if slug not in issues:
            continue
        d = issues[slug]
        ok, bad = ok_facts(slug, d.get("facts", []), report, manual)
        n_ok += len(ok)
        n_bad += bad
        bad_holders = [lv["id"] for lv in d.get("levers", []) if lv.get("holder") not in HNAME or lv.get("status") not in SNAME]
        if bad_holders:
            errors.append(f"{slug}: bad holder/status on {bad_holders}")
            d["levers"] = [lv for lv in d["levers"] if lv["id"] not in bad_holders]
        p = build_issue(d, ok, levers)
        pages.append(p)
        errors += p.errors
    xpages = []
    for xs in EXPL.values():
        ok, bad = ok_facts("x-" + xs["slug"], xs.get("facts", []), report, manual)
        n_ok += len(ok)
        n_bad += bad
        xp = build_explainer(xs, ok)
        xpages.append(xp)
        errors += xp.errors
    build_explainers_index()
    build_data(issues)
    build_home(issues, pages, levers)
    build_calendar(issues, pages + xpages)
    build_glossary(issues)
    build_sources(issues, pages + xpages)
    build_about(issues, pages + xpages, n_ok, n_bad)
    print(f"{len(pages)} issues, {len(xpages)} explainers, {len(levers)} levers, {n_ok} facts usable, {n_bad} not verified")
    for e in errors:
        print("  !", e)


if __name__ == "__main__":
    main()
