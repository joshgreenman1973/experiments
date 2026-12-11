#!/usr/bin/env python3
"""Download every fact's source and check that its quote is on the page.

Writes build/verify-report.json: one row per fact with status
  verified  - the quote (normalized) appears on the page
  close     - 85%+ of the quote's 5-word runs appear (punctuation or markup drift)
  missing   - page fetched but the quote is not on it
  unfetched - the page could not be downloaded (blocked, JS-only, dead)
Pages are cached in build/cache/ so reruns are cheap.

Usage: python3 build/verify.py [slug ...]
"""
import hashlib, html, json, os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "build", "cache")
os.makedirs(CACHE, exist_ok=True)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def fetch(url):
    key = hashlib.sha1(url.encode()).hexdigest()
    path = os.path.join(CACHE, key)
    if os.path.exists(path + ".txt"):
        return open(path + ".txt", encoding="utf-8").read()
    raw = None
    for u, ua in ((url, UA), (url, "curl/8.4.0"), ("https://web.archive.org/web/2026id_/" + url, UA)):
        try:
            r = subprocess.run(["curl", "-sL", "--compressed", "-m", "40", "-A", ua, "-w", "\n%{http_code}", u],
                               capture_output=True, timeout=60)
            body, _, code = r.stdout.rpartition(b"\n")
            if code.strip() == b"200" and len(body) > 500:
                raw = body
                break
        except Exception:
            pass
    if raw is None:
        return None
    if raw[:5] == b"%PDF-":
        try:
            import fitz
            doc = fitz.open(stream=raw, filetype="pdf")
            text = "\n".join(p.get_text() for p in doc)
        except Exception:
            return None
    else:
        text = raw.decode("utf-8", "replace")
        text = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", text)
        text = re.sub(r"(?s)<[^>]+>", " ", text)
        text = html.unescape(text)
        # JSON blobs (Next.js etc.) often carry the article text with escapes
        text = text.replace("\\u2019", "’").replace("\\u201c", "“").replace("\\u201d", "”").replace('\\"', '"')
    open(path + ".txt", "w", encoding="utf-8").write(text)
    return text


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[‘’‛′`´]", "'", s)
    s = re.sub(r"[“”„″]", '"', s)
    s = re.sub(r"[‐-―−]", "-", s)
    s = s.replace("­", "")
    s = re.sub(r"-\s*\n\s*", "", s)  # hyphenated line breaks in PDFs
    s = re.sub(r"[^\w%$.,'\"-]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def check(fact):
    url, quote = fact.get("url", ""), fact.get("quote", "")
    if not url or not quote:
        return "missing", 0.0
    text = fetch(url)
    if text is None:
        return "unfetched", 0.0
    t, q = norm(text), norm(quote)
    if q in t:
        return "verified", 1.0
    # strip punctuation entirely and retry
    t2, q2 = re.sub(r"[^\w% ]", "", t), re.sub(r"[^\w% ]", "", q)
    t2, q2 = re.sub(r"\s+", " ", t2), re.sub(r"\s+", " ", q2)
    if q2 in t2:
        return "verified", 1.0
    w = q2.split()
    if len(w) < 5:
        return "missing", 0.0
    runs = [" ".join(w[i:i + 5]) for i in range(len(w) - 4)]
    hit = sum(1 for r in runs if r in t2) / len(runs)
    return ("close" if hit >= 0.85 else "missing"), round(hit, 2)


def sources():
    """Every data file that carries facts: issues, explainers and benchmarks."""
    out = []
    for sub, prefix in (("issues", ""), ("explainers", "x-")):
        d = os.path.join(ROOT, "data", sub)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.endswith(".json"):
                    out.append((prefix + f[:-5], os.path.join(d, f)))
    b = os.path.join(ROOT, "data", "benchmarks.json")
    if os.path.exists(b):
        out.append(("benchmarks", b))
    return out


def main():
    slugs = sys.argv[1:]
    jobs = []
    for key, path in sources():
        if slugs and key not in slugs and key.removeprefix("x-") not in slugs:
            continue
        data = json.load(open(path, encoding="utf-8"))
        for fact in data.get("facts", []):
            jobs.append((key, fact))
    rp = os.path.join(ROOT, "build", "verify-report.json")
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(lambda j: check(j[1]), jobs))
    import fcntl
    with open(rp + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        report = json.load(open(rp)) if os.path.exists(rp) else {}
        if slugs:  # drop stale rows for the files re-checked
            keys = {k for k, _ in jobs}
            report = {k: v for k, v in report.items() if k.split(":")[0] not in keys}
        for (slug, fact), (st, score) in zip(jobs, res):
            report[f"{slug}:{fact['id']}"] = {"status": st, "score": score, "url": fact.get("url"),
                                               "quote": fact.get("quote"), "claim": fact.get("claim")}
        tmp = rp + ".tmp"
        json.dump(report, open(tmp, "w"), indent=1, ensure_ascii=False)
        os.replace(tmp, rp)
    for (slug, fact), (st, score) in zip(jobs, res):
        if st not in ("verified", "close"):
            print(f"  {st:9} {slug}:{fact['id']}  {fact.get('url','')[:90]}")
    by = {}
    for (slug, _), (st, _) in zip(jobs, res):
        by.setdefault(slug, {}).setdefault(st, 0)
        by[slug][st] += 1
    for slug, c in sorted(by.items()):
        print(slug, c)


if __name__ == "__main__":
    main()
