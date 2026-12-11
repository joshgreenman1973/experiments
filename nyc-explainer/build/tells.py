#!/usr/bin/env python3
"""List sentence shapes and stock words that read as machine-written, in every prose field."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"url", "quote", "id", "slug", "holder", "status", "mirror_of", "source_url", "kind", "publisher", "title", "as_of", "date", "value", "name", "role", "since", "proposed_by", "who", "source_name", "unit", "x_label", "label"}
P = [
 ("not-X-it's-Y", r"\b(is|are|was|were|does|do|did|has|have|can|will)(n’t|n't| not)\b[^.;]{0,80}[.;,] (it|this|that|they|instead|but)\b|, not (a|an|the|by|in|on|to|for|from|just|only|as)\b|\bnot (just|only|merely|simply)\b|\brather than\b|\binstead of\b"),
 ("superlative/crown", r"\b(the (single |one )?(most|biggest|largest|clearest|strongest|sharpest|steepest|central|key|core|main|real|only|defining))\b|\b(landmark|sweeping|historic|unprecedented|pivotal|watershed|turning point|signature|flagship|major|massive|dramatic(ally)?|sharp(ly)?|steep(ly)?|stark|striking(ly)?|notabl[ey]|significant(ly)?|vital|critical(ly)?|essential)\b"),
 ("intensifier/hedge", r"\b(genuine(ly)?|truly|simply|actually|really|quite|very|just|largely|essentially|effectively|arguably|fundamentally|ultimately|clearly|of course|the fact that|in fact|indeed|notably|importantly|perhaps|potentially)\b"),
 ("announcing", r"\b(worth noting|it is important|it’s important|here’s|the catch|the upshot|bottom line|in short|in other words|that means|which means|this means|the result|the question is|the key|matters because|why it matters|what it means|at stake|the stakes)\b"),
 ("abstraction-as-actor", r"\b(data|numbers?|figures?|chart|table|map|report|law|statute|budget|plan|system|rules?) (shows?|reveals?|tells?|hides?|suggests?|speaks?|makes clear|underscores?|highlights?|illustrates?)\b"),
 ("stock word", r"\b(landscape|robust|crucial|delve|navigat\w+|leverag\w+|underscor\w+|highlight\w*|foster\w*|bolster\w*|grapple\w*|amid|tackle\w*|address(es|ing)? the|spark\w*|fuel(ed|ing|s)\b|loom\w*|hinge\w*|sits? at the (heart|center)|at the heart|in the wake|backdrop|ecosystem|framework|stakeholders?|holistic|myriad|plethora|testament|tapestry|pave the way|game.changer|double.edged|patchwork|web of|maze|labyrinth|linchpin|cornerstone|backbone|lifeline|safety valve|tug.of.war|flashpoint|battleground|showdown|tipping point|perfect storm|thorny|fraught|contentious|controversial|embattled|beleaguered|ambitious|bold|aggressive)\b"),
 ("dash", r"—| – "),
 ("colon-reveal", r"\b(one|two|three|a single|the same|a simple) [a-z ]{0,20}: "),
 ("fragment", r"(?:^|[.!?] )(?:[A-Z][^.!?]{0,22}[.] ){2,}"),
 ("triad", r"\b\w+, \w+ and \w+\b[.;]$"),
 ("still/only/even", r"\b(only|still|even|yet|already|merely|barely|hardly|nearly|almost|roughly|around|some)\b (\$?\d)"),
 ("judging", r"\b(fail(s|ed|ure)?|plagued|troubled|notorious|infamous|crumbling|ailing|dysfunction\w*|broken|chaos|chaotic|crisis|scandal\w*|soar\w*|plummet\w*|skyrocket\w*|surg(e|ed|ing)|slash\w*|gut(ted|ting)?|balloon\w*|crackdown|deadly|dire|grim|alarming|staggering|whopping|mere|struggl\w+)\b"),
]
P = [(n, re.compile(r, re.I)) for n, r in P]
LINK = re.compile(r"\[([^\]]+)\]\(#f[\w-]+\)")

def walk(o, path=""):
    if isinstance(o, dict):
        if path.startswith("facts"):
            return
        for k, v in o.items():
            if k in SKIP and not isinstance(v, (dict, list)):
                continue
            yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(o, str):
        yield path, o

def main():
    want = set(sys.argv[1:])
    tot = {}
    files = [os.path.join(ROOT, "data", sub, f) for sub in ("issues", "explainers")
             for f in sorted(os.listdir(os.path.join(ROOT, "data", sub))) if f.endswith(".json")]
    for fp in files:
        f = os.path.basename(fp)
        d = json.load(open(fp, encoding="utf-8"))
        for path, s in walk(d):
            if path.startswith(("facts", "go_deeper", "chart.source", "more_charts")) or ".source_" in path or path.endswith(("url", "method")):
                continue
            t = LINK.sub(lambda m: m.group(1), s)
            for n, rx in P:
                if want and n not in want: continue
                for m in rx.finditer(t):
                    tot[n] = tot.get(n, 0) + 1
                    a = max(0, m.start() - 70); b = min(len(t), m.end() + 50)
                    print(f"{f[:-5]:12} {n:18} {path[:38]:38} …{t[a:m.start()]}«{m.group(0)}»{t[m.end():b]}…")
    print(tot, file=sys.stderr)

if __name__ == "__main__":
    main()
