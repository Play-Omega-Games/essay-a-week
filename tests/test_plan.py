#!/usr/bin/env python3
"""Plan checks for Essay a Week. Run from the repo root: python3 tests/test_plan.py
Uses the source texts in src/ (download with: python3 scripts/check_links.py --save-src)."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open(os.path.join(ROOT, "plans", "essays.json"), encoding="utf-8"))
fails, n = [], 0
def ck(ok, msg):
    global n
    n += 1
    if not ok: fails.append(msg)
norm = lambda s: re.sub(r"\s+", " ", s.replace("\r", "").replace("_", "")).strip()
SRC = {575: os.path.join(ROOT, "src", "pg575.txt"), 2944: os.path.join(ROOT, "src", "pg2944.txt")}
text = {k: open(p, encoding="utf-8").read().replace("\r", "") for k, p in SRC.items()}
for k, t in text.items():
    ck("*** START OF THE PROJECT GUTENBERG EBOOK" in t and "eBook #%d" % k in t, "source %d is the right Gutenberg file" % k)
# essay sections: Bacon headings "Of X" on their own line; Emerson headings in capitals
def sections(k):
    t = text[k]
    body = t[t.index("*** START"):t.index("*** END")]
    lines = body.split("\n")
    if k == 575:
        heads = [i for i, l in enumerate(lines) if re.fullmatch(r"Of [A-Z][A-Za-z ,'-]+", l.strip()) and i > 120]
        key = lambda l: l.strip().lower()
    else:
        heads = [i for i, l in enumerate(lines) if re.fullmatch(r"[A-Z][A-Z -]+", l.strip()) and i > 20]
        key = lambda l: l.strip().lower()
    out = {}
    for a, b in zip(heads, heads[1:] + [len(lines)]):
        out.setdefault(key(lines[a]), "")
        out[key(lines[a])] += norm("\n".join(lines[a + 1:b])) + " "
    return out
SEC = {k: sections(k) for k in SRC}
weeks = plan["weeks"]
ck(len(weeks) == 24, "24 weeks")
ck([w["week"] for w in weeks] == list(range(1, 25)), "weeks numbered 1 to 24")
ck(len({w["id"] for w in weeks}) == 24, "unique ids")
types = [w["type"] for w in weeks]
for t in ("persuasive", "reflective", "compare"):
    ck(types.count(t) == 8, "8 %s weeks" % t)
ck(types == ["persuasive", "reflective", "compare"] * 8, "plan order is the mixed rotation")
ck(len({w["prompt"] for w in weeks}) == 24, "24 different prompts")
for w in weeks:
    ck(len(w["models"]) == (2 if w["type"] == "compare" else 1), "%s model count fits type" % w["id"])
    if w["type"] == "compare":
        ck({m["author"] for m in w["models"]} == {"Francis Bacon", "Ralph Waldo Emerson"}, "%s compares Bacon with Emerson" % w["id"])
    for m in w["models"]:
        sec = SEC[m["gutenberg"]].get(m["essay"].lower())
        ck(sec is not None, "%s essay %r found in source" % (w["id"], m["essay"]))
        ck(sec is not None and norm(m["excerpt"]) in sec, "%s excerpt word for word inside %s" % (w["id"], m["essay"]))
        ck(5 <= len(m["excerpt"].split()) <= 40, "%s excerpt is short (5 to 40 words)" % w["id"])
        ck(m["read_url"] == "https://www.gutenberg.org/cache/epub/%d/pg%d-images.html" % (m["gutenberg"], m["gutenberg"]), "%s read_url" % w["id"])
        ck(m["plain"] and m["plain"] != m["excerpt"], "%s has a plain-words note" % w["id"])
    for f in ("prompt", "go_deeper", "skill", "revision_extra", "title"):
        ck(isinstance(w.get(f), str) and w[f].strip(), "%s has %s" % (w["id"], f))
    ck(len(w["starters"]) == 2, "%s has 2 starters" % w["id"])
meta = plan["meta"]
for t in ("persuasive", "reflective", "compare"):
    ck(len(meta["outline"][t]) == 5, "outline for %s has 5 steps" % t)
    ck(len(meta["revision"][t]) >= 1, "revision item for %s" % t)
ck(set(meta["length_goals"]) == {"300", "500", "800"}, "length goals 300, 500, 800")
ck(len(meta["checkin"]) == 3, "3 check-in lines")
ck(meta["contact"] == "Questions or ideas? Contact Omega Games at john@playomega.games.", "contact line")
ck("never writes the essay" in meta["coaching_rule"], "coaching rule")
# our own words: no em dash, no " -- "
own = json.dumps({k: v for k, v in meta.items() if k != "books"}, ensure_ascii=False) + json.dumps([{k: v for k, v in w.items() if k != "models"} for w in weeks], ensure_ascii=False)
own += json.dumps([m["plain"] for w in weeks for m in w["models"]], ensure_ascii=False)
ck("\u2014" not in own and " -- " not in own, "no em dashes in our own words")
ck(not re.search(r"\b(?:\d{2,}%|\d+ percent of (?:students|teens|writers))", own), "no invented statistics")
print("%d of %d plan checks passed" % (n - len(fails), n))
for f in fails: print("FAIL", f)
sys.exit(1 if fails else 0)
