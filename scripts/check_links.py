#!/usr/bin/env python3
"""Live checks for Essay a Week.

1. Download both source texts fresh (Gutenberg, with mirrors) and confirm every excerpt is word for word in the live text.
2. GET every URL in the plan (read links, rights pages, Next shelf links) with retries, and confirm each Gutenberg
   book page still shows "Public domain in the USA".
--raw: also confirm the plan served at the raw GitHub URL the bot loads equals plans/essays.json (after the repo is pushed).
--save-src: write the downloaded texts to src/ (used by tests/test_plan.py).
Run from the repo root: python3 scripts/check_links.py [--raw] [--save-src]
"""
import hashlib, json, os, re, sys, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_plan import MIRRORS  # noqa: E402
RAW = "https://raw.githubusercontent.com/Play-Omega-Games/essay-a-week/main/plans/essays.json"
UAS = ["Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
       "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"]


def get(url, tries=4, timeout=90):
    last = None
    for i in range(tries):
        for ua in UAS:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua}), timeout=timeout) as r:
                    return r.status, r.read()
            except urllib.error.HTTPError as e:
                last = e.code
            except Exception as e:
                last = str(e)[:80]
        time.sleep(6 * (i + 1))
    return last, b""


norm = lambda s: re.sub(r"\s+", " ", s.replace("\r", "").replace("_", "")).strip()
plan = json.load(open(os.path.join(ROOT, "plans", "essays.json"), encoding="utf-8"))
bad, lines = [], []
live = {}
for n in (575, 2944):
    for m in MIRRORS:
        st, b = get(m.format(n=n), tries=2)
        if st == 200 and b"*** START OF THE PROJECT GUTENBERG EBOOK" in b:
            live[n] = b.decode("utf-8")
            lines.append("OK  text #%d from %s" % (n, m.format(n=n)))
            if "--save-src" in sys.argv:
                open(os.path.join(ROOT, "src", "pg%d.txt" % n), "w", encoding="utf-8").write(live[n])
            break
        lines.append("..  text #%d failed at %s (%s)" % (n, m.format(n=n), st))
    if n not in live:
        bad.append("could not download text #%d" % n)
L = {k: norm(v) for k, v in live.items()}
ex = [(w["id"], m) for w in plan["weeks"] for m in w["models"]]
miss = [i for i, m in ex if m["gutenberg"] in L and norm(m["excerpt"]) not in L[m["gutenberg"]]]
lines.append("%s excerpts: %d of %d word for word in the live texts" % ("OK " if not miss else "BAD", len(ex) - len(miss), len(ex)))
bad += ["excerpt %s not in live text" % i for i in miss]
urls = {m["read_url"] for _, m in ex} | {p["url"] for p in plan["meta"]["next_shelf"]["picks"]}
urls |= {re.search(r"https://\S+", r).group(0) for r in plan["meta"]["rights"].values()}
for u in sorted(urls):
    st, b = get(u)
    ok = st in (200, 206)
    if ok and u.endswith(".rdf"):
        pd = b"<dcterms:rights>Public domain in the USA." in b
        lines.append("%s %s %s (catalog rights \"Public domain in the USA.\" %s)" % ("OK " if pd else "BAD", st, u, "found" if pd else "MISSING"))
        if not pd: bad.append(u + " rights marking missing")
        continue
    lines.append("%s %s %s" % ("OK " if ok else "BAD", st, u))
    if not ok: bad.append(u)
if "--raw" in sys.argv:
    st, b = get(RAW, tries=2)
    same = st == 200 and hashlib.sha256(b).hexdigest() == hashlib.sha256(open(os.path.join(ROOT, "plans", "essays.json"), "rb").read()).hexdigest()
    lines.append("%s raw plan %s (%s)" % ("OK " if same else "BAD", RAW, st))
    if not same: bad.append("raw plan differs or is missing")
lines.append("%d URLs checked, %d problems" % (len(urls), len(bad)))
print("\n".join(lines))
for x in bad: print("  PROBLEM", x)
json.dump({"checked": time.strftime("%Y-%m-%d %H:%M %Z"), "lines": lines, "problems": bad}, open(os.path.join(ROOT, "link-report.json"), "w"), indent=1)
sys.exit(1 if bad else 0)
