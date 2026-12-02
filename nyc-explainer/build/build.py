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
UPDATED = "Dec. 2, 2026"
SITE = "New York City Explainer"
REPO_ISSUES = "https://github.com/joshgreenman1973/experiments/issues/new?title=New%20York%20City%20Explainer%3A%20"

CHI = "https://chicagoexplainer.com/"
ORDER = ["budget", "housing", "nycha", "homelessness", "safety", "jails", "schools", "transit",
         "economy", "health", "immigration", "climate", "government"]

SHORT = {"budget": "Budget", "housing": "Housing", "nycha": "Public housing", "homelessness": "Homelessness",
         "safety": "Safety", "jails": "Jails", "schools": "Schools", "transit": "Transit", "economy": "Economy",
         "health": "Health", "immigration": "Immigration", "climate": "Climate", "government": "Government"}
UTIL = [("#board", "Lever board", "board"), ("calendar/", "What’s next", "calendar"), ("glossary/", "Glossary", "glossary"),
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
    return issues, report, manual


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
<link rel="stylesheet" href="{up}site.css?v=4">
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
<script src="{up}site.js?v=4"></script>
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
    present = [("main", "Summary"), ("levers", "Levers")]

    sections = []
    for ch in [d.get("chart")] + d.get("more_charts", []):
        if not (ch and ch.get("series")):
            continue
        spec = {"title": ch["title"], "unit": ch.get("unit", ""), "kind": ch.get("kind", "line"),
                "series": [{"label": s["label"], "points": [numx(pt) for pt in s["points"]]} for s in ch["series"]]}
        keys = "".join(f'<span class="key"><i style="background:var(--{["accent","cobalt","sun","mint","lilac","cyan"][i % 6]})"></i>{E(s["label"])}</span>'
                       for i, s in enumerate(ch["series"])) if len(ch["series"]) > 1 else ""
        o.append(f'<section class="fig"><div class="figcap"><b>{E(ch["title"])}</b><span>{keys}</span></div>'
                 f'<div class="chart"><script type="application/json">{jsafe(spec)}</script><div class="plot"></div><div class="readout"></div></div>'
                 f'<div class="chartmeta">Source: <a href="{E(ch["source_url"])}" target="_blank" rel="noopener">{E(ch["source_name"])}</a>'
                 f'{", " + E(ch["as_of"]) if ch.get("as_of") else ""}. {E(ch.get("note", ""))}'
                 f'<details><summary>How these numbers were pulled</summary><p>{E(ch.get("method", ""))}</p></details></div></section>\n')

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
                 f'<p class="status"><b>Where it stands.</b> {p.md(lv.get("status_detail", ""))}{p.cite(lv.get("status_fact"))}</p>')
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

    ic = [x for x in d.get("in_charge", []) if x.get("fact") in facts]
    if ic:
        present.append(("charge", "Who’s in charge"))
        o.append('<section class="sec" id="charge"><h2>Who’s in charge now</h2><ul class="who">' +
                 "".join(f'<li>{p.link(x["fact"], x["name"])}<span>{E(x["role"])}{since(x.get("since"))}</span></li>' for x in ic) +
                 "</ul></section>\n")

    cal = [x for x in d.get("calendar", []) if not x.get("fact") or x["fact"] in facts]
    if cal:
        present.append(("next", "What’s next"))
        o.append('<section class="sec" id="next"><h2>What’s next</h2><ul class="cal">' +
                 "".join(f'<li><time>{E(fmt_date(x["date"]))}</time><div>{p.md(x["event"])}{p.cite(x.get("fact"))}</div></li>' for x in sorted(cal, key=lambda x: datekey(x["date"]))) +
                 "</ul></section>\n")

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
    outside = [f'<li><a href="{E(g["url"])}" target="_blank" rel="noopener">{E(g["title"])}</a><span>{E(g["publisher"])}. {E(g.get("why", ""))}</span></li>' for g in d.get("go_deeper", [])]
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
             f'<p class="lede">This is an experiment. <a href="{CHI}">Chicago Explainer</a>, built by Matt Moog, lays out Chicago’s issues with the data, the case on each side and a source for every number. This site tries the same format on {len(issues)} New York City issues. Each proposed change is filed under whoever has the legal power to make it, and every figure links to its source.</p></div>'
             f'<div class="hold"><b>Who holds the {n} levers</b>{hold}'
             f'<p>Each lever is counted once, under its main holder; {extra_albany} more also need Albany’s sign-off. Pick a holder to see its levers on the board.</p></div></div>\n')
    # the issues, first
    o.append(f'<section class="sec" id="issues"><h2>The {len(issues)} issues</h2>'
             '<p class="intro">Each page has the numbers, how the system works and the changes on the table. The squares are that issue’s levers, colored by who holds them.</p><div class="issues">')
    for slug in ORDER:
        if slug in issues:
            d = issues[slug]
            mine = [lv for lv in levers if lv["issue"] == slug]
            mine.sort(key=lambda lv: [h[0] for h in HOLDERS].index(lv["holder"]))
            marks = "".join(f'<span class="h-{lv["holder"]} s-{lv["status"]}"><i class="mk" aria-hidden="true"></i></span>' for lv in mine)
            o.append(f'<a href="{slug}/"><span class="tm">{marks}</span><b>{E(d["title"])}</b><span class="q">{E(d["question"])}</span>'
                     f'<span class="n">{len(mine)} levers</span></a>')
    o.append("</div></section>\n")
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
    rows.sort(key=lambda r: datekey(r[0]))
    o = [head(f"What’s next: {SITE}", "Dates ahead for New York City’s biggest decisions.", 1), bar(1, "calendar")]
    o.append(f'<div class="strip"><span><a href="../">{SITE}</a> / What’s next</span><span>Updated {UPDATED}</span></div>')
    o.append(f'<div class="head" id="main"><h1>What’s next</h1><p class="finding">{len(rows)} dates ahead across the 13 issues, in order.</p></div>')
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
        o.append(f'<li><time>{E(fmt_date(date))}</time><div>{E(txt)}{src}<small><a href="../{slug}/">{E(title)}</a></small></div></li>')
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
        items = "".join(f'<li>{E(f["claim"])} <span class="m">{E(f.get("as_of", ""))}. <a href="{E(f["url"])}" target="_blank" rel="noopener">{E(f.get("title") or urlparse(f["url"]).netloc)}</a> · <a href="../{s}/">{E(issues[s]["title"])}</a></span>'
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
    for slug in ORDER:
        if slug not in issues:
            continue
        d = issues[slug]
        ok = {}
        for f in d.get("facts", []):
            k = f"{slug}:{f['id']}"
            st = report.get(k, {}).get("status")
            if st in ("verified", "close") or k in manual:
                ok[f["id"]] = f
                n_ok += 1
            else:
                n_bad += 1
        bad_holders = [lv["id"] for lv in d.get("levers", []) if lv.get("holder") not in HNAME or lv.get("status") not in SNAME]
        if bad_holders:
            errors.append(f"{slug}: bad holder/status on {bad_holders}")
            d["levers"] = [lv for lv in d["levers"] if lv["id"] not in bad_holders]
        p = build_issue(d, ok, levers)
        pages.append(p)
        errors += p.errors
    build_home(issues, pages, levers)
    build_calendar(issues, pages)
    build_glossary(issues)
    build_sources(issues, pages)
    build_about(issues, pages, n_ok, n_bad)
    print(f"{len(pages)} issues, {len(levers)} levers, {n_ok} facts usable, {n_bad} not verified")
    for e in errors:
        print("  !", e)


if __name__ == "__main__":
    main()
