#!/usr/bin/env python3
"""List figures in prose that are not inside a source link, plus style slips.

A figure is a run of digits that is not a year standing alone (1900-2099),
a date inside a calendar entry, or part of a law/bill name ("Local Law 97").
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"\[([^\]]+)\]\(#f[\w-]+\)")
OK = re.compile(r"\b(19|20)\d\d[–-]\d\d\b|\b(Jan(uary|\.)|Feb(ruary|\.)|March|April|May|June|July|Aug(ust|\.)|Sept(ember|\.)|Oct(ober|\.)|Nov(ember|\.)|Dec(ember|\.)) \d{1,2}\b,?|\bgrades? \d+ (to|through|and) \d+|\bIntro\.? ?\d+|\bFY ?\d+|\b(19|20)\d\d\b|\b(Local Law|Intro|Int\.|No\.|Section|§|Article|Chapter|Title|Proposition|Question|Ballot Question|Part|District|Rule|S\.|A\.|H\.R\.)\s*[\dA-Z.-]+|\b\d+(st|nd|rd|th)\b|\b(421-a|485-x|467-m|J-51|3-K|2-K|988|311|911|15/15|26 Federal Plaza|80 by 50|1-year|2-year|one-year|two-year)\b", re.I)
STYLE = [(re.compile(r"\bNYC\b(?! (Open Data|Health|Public Schools|Ferry|Opportunity|Care|H\+H))"), "NYC"),
         (re.compile(r", (and|or) [^,]{1,40}[.;]"), "serial comma?"),
         (re.compile(r"\\u[0-9a-fA-F]{4}"), "unicode escape"),
         (re.compile(r"\b(crucial|robust|landscape|delve|navigate|soaring|plummet|skyrocket|crisis|crackdown|it's worth noting|it’s worth noting)\b", re.I), "word")]


def prose(d):
    for s in d.get("summary", []):
        yield "summary", s
    for st in (d.get("how_it_works") or {}).get("steps", []):
        yield "how", st["body"]
    for lv in d.get("levers", []):
        for k in ("what", "holder_detail", "status_detail"):
            yield lv["id"] + "." + k, lv.get(k, "")
        for side in ("for", "against"):
            for x in lv.get(side, []):
                yield lv["id"] + "." + side, x["argument"]


def main():
    d0 = os.path.join(ROOT, "data", "issues")
    total = 0
    for f in sorted(os.listdir(d0)):
        if not f.endswith(".json") or (sys.argv[1:] and f[:-5] not in sys.argv[1:]):
            continue
        d = json.load(open(os.path.join(d0, f), encoding="utf-8"))
        for where, s in prose(d):
            bare = LINK.sub(" ", s)
            bare = OK.sub(" ", bare)
            nums = re.findall(r"\$?\d[\d,.]*%?", bare)
            if nums:
                total += 1
                print(f"{d['slug']:13} {where}: unlinked {nums} :: {s[:140]}")
            for rx, name in STYLE:
                for m in rx.finditer(s):
                    print(f"{d['slug']:13} {where}: style[{name}] {m.group(0)!r}")
    print("unlinked-figure fields:", total)


if __name__ == "__main__":
    main()
