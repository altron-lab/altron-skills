"""Run the countable rules on a social post draft. Standard library only.

Usage:  python post_lint.py post.txt --facts facts.txt --earlier old1.txt old2.txt
        python post_lint.py post.txt --max-chars 280 --max-hashtags 3 --no-link --band 80 200

Channel limits are never assumed. Pass the ones that apply today. Rule names match
references/rules.md. A clean run is not a pass, because facts, brand safety and
the critic's scores need a reader.
"""
import argparse
import collections
import difflib
import math
import re
import statistics
import sys

W = r"[\w'\u2019]+"
STOP = set("a an and are as at be but by do for from has have he i if in is it its me my not of on or our she so that the their them they this to was we were what when who will with you your".split())
OPENERS = r"(?:moreover|furthermore|additionally|in addition|that said|ultimately|importantly|also|plus|however)"


def words(t):
    return [w.lower().replace("\u2019", "'") for w in re.findall(W, re.sub(r"https?://\S+", "", t))]


def sents(t):
    return [s.strip() for s in re.split(r"(?<=[.!?])[\"\u201d')]*\s+|\n+", t) if re.search(r"\w", s)]


def paras(t):
    return [p.strip() for p in re.split(r"\n\s*\n", t) if re.search(r"\w", p) and not re.fullmatch(r"(?:\s*#\w+)+\s*", p)]


def cosine(a, b):
    x, y = (collections.Counter(w for w in words(t) if w not in STOP) for t in (a, b))
    top = sum(x[w] * y[w] for w in x)
    size = math.sqrt(sum(v * v for v in x.values()) * sum(v * v for v in y.values()))
    return top / size if size else 0.0


def shape(t):
    out = []
    for p in paras(t):
        n = len(words(p))
        out.append(("Q" if p.endswith("?") else "L" if re.match(r"[-*\u2022\d]", p) else "P") + ("s" if n <= 12 else "m" if n <= 40 else "l"))
    return out


def tags(t):
    return {h.lower() for h in re.findall(r"(?<!\w)#\w+", t)}


def variation(ns):
    m = statistics.mean(ns)
    return statistics.pstdev(ns) / m if m else 0


def main():
    ap = argparse.ArgumentParser(description="Run the countable post rules.")
    ap.add_argument("draft")
    ap.add_argument("--facts", help="file with the facts supplied for this post")
    ap.add_argument("--earlier", nargs="*", default=[], help="earlier posts, newest first, ten are used")
    ap.add_argument("--max-chars", type=int)
    ap.add_argument("--band", type=int, nargs=2, metavar=("LOW", "HIGH"), help="length band in words")
    ap.add_argument("--max-hashtags", type=int)
    ap.add_argument("--no-link", action="store_true", help="links may not sit in the post itself")
    ap.add_argument("--cut", type=int, help="characters shown before the see more cut")
    ap.add_argument("--never", default="", help="comma separated words the brand bans")
    ap.add_argument("--brands", default="", help="comma separated other companies to look for")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    read = lambda p: open(p, encoding="utf-8-sig").read().replace("\r\n", "\n").strip()
    t = read(a.draft)
    if not re.search(r"\w", t):
        sys.exit("The draft is empty.")
    hits, skipped = [], []
    hit = lambda rule, sev, quote, msg="": hits.append((rule, sev, " ".join(quote.split())[:110], msg))
    ss, pp, ww = sents(t), paras(t), words(t)

    facts = read(a.facts) if a.facts else ""
    fact_figs = {re.sub(r"[,.]+$", "", f).replace(",", "") for f in re.findall(r"\d[\d,.]*", facts)}
    for m in re.finditer(r"\d[\d,.]*", re.sub(r"https?://\S+", "", t)):
        f = re.sub(r"[,.]+$", "", m.group(0)).replace(",", "")
        if f not in fact_figs:
            s = next((x for x in ss if m.group(0).rstrip(".,") in x), m.group(0))
            hit("unsupported-figure", "error", s, f"{f} is not in the facts supplied" if facts else "no facts were supplied")
    if facts:
        fw, run, i = words(facts), 0, 0
        for b in difflib.SequenceMatcher(None, ww, fw, autojunk=False).get_matching_blocks():
            if b.size >= 9:
                hit("pasted-evidence", "error" if b.size >= 14 else "warn", " ".join(ww[b.a:b.a + b.size]), f"{b.size} words in a row from the source")
    else:
        skipped.append("pasted-evidence, no facts file")

    def look(rule, sev, rx, msg=""):
        for m in re.finditer(rx, t, re.I | re.M):
            hit(rule, sev, m.group(0), msg)

    look("contrast frame", "error", r"\b(?:it|this|that)(?:['\u2019]s| is)(?: not|n['\u2019]t) [^.!?\n]{2,70}[.,;]\s*(?:it|this|that)(?:['\u2019]s| is)\b|\b(?:isn['\u2019]t|is not) [^.!?\n]{2,70}[.,;]\s*(?:it|this|that)(?:['\u2019]s| is)\b", "state the second half")
    look("not just X but Y", "warn", r"\bnot (?:just|only)\b[^.!?\n]{2,70}\bbut\b")
    look("fear or guarantee", "error", r"\b(?:guarantee[sd]?|never (?:again|miss|worry)|100 ?%|risk[- ]free|before it['\u2019]s too late|disaster|nightmare|will destroy|can['\u2019]t afford (?:to|not to))\b")
    look("signpost or drum roll", "warn", r"\b(?:here['\u2019]s (?:the thing|what|why)|let that sink in|read that again|nobody (?:is )?talk(?:s|ing) about|unpopular opinion|this changes everything|i['\u2019]ll say it louder)\b")
    look("nameless authority", "error", r"\b(?:studies|research|experts?|data) (?:show|shows|say|says|suggest|suggests|agree)\b", "name the source or cut")
    if len(pp) >= 3 and re.match(r"(?:in short|ultimately|bottom line|the takeaway|in the end|to sum up|the lesson|moral)\b", pp[-1], re.I):
        hit("restating-closer", "warn", pp[-1])
    elif len(ss) >= 3 and re.match(r"(?:in short|ultimately|bottom line|to sum up)\b", ss[-1], re.I):
        hit("restating-closer", "warn", ss[-1])
    short = [s for s in ss if len(words(s)) <= 3 and not s.startswith("#")]
    if len(short) >= 3:
        hit("fragments", "warn", " / ".join(short), f"{len(short)} sentences of 3 words or fewer")
    ns = [len(words(s)) for s in ss]
    if len(ns) >= 6 and variation(ns) < 0.2:
        hit("ladder-rhythm", "warn", ss[0], f"variation {variation(ns):.2f}")
    ps = [len(words(p)) for p in pp]
    if len(ps) >= 4 and variation(ps) < 0.15:
        hit("uniform-paragraphs", "warn", pp[0], f"variation {variation(ps):.2f}")
    for s in ss:
        if len(words(s)) > 40 and len(re.findall(r"\b(?:and|but|because)\b", s, re.I)) >= 3:
            hit("chained-sentence", "warn", s, f"{len(words(s))} words")
    trip = re.findall(rf"{W}(?: {W}){{0,3}}, {W}(?: {W}){{0,3}},? and {W}", t)
    if len(trip) >= 3:
        hit("habitual-triples", "warn", " / ".join(trip), f"{len(trip)} lists of three")
    ops = [s for s in ss if re.match(OPENERS + r"\b", s, re.I)]
    if len(ops) >= 2:
        hit("repeated transition openers", "warn", " / ".join(ops))
    fives = collections.Counter(tuple(ww[i:i + 5]) for i in range(len(ww) - 4))
    for f, n in fives.items():
        if n > 1:
            hit("repeated-phrase", "warn", " ".join(f), f"{n} times")
    for label, given in (("banned word", a.never), ("other-brand", a.brands)):
        for w in filter(None, (x.strip() for x in given.split(","))):
            look(label, "error", rf"\b{re.escape(w)}\b")

    chars, tg = len(t), tags(t)
    if a.max_chars and chars > a.max_chars:
        hit("length", "error", t[-60:], f"{chars} characters, limit {a.max_chars}")
    if a.band:
        lo, hi = a.band
        if len(ww) > 1.5 * hi:
            hit("length", "error", ss[-1], f"{len(ww)} words, over 1.5 times the band")
        elif not lo <= len(ww) <= hi:
            hit("length", "warn", ss[-1], f"{len(ww)} words, band {lo} to {hi}")
    if not a.max_chars and not a.band:
        skipped.append("length, no limit given")
    if a.max_hashtags is None:
        skipped.append("hashtag-count, no limit given")
    elif len(tg) > a.max_hashtags:
        hit("hashtag-count", "error" if a.max_hashtags == 0 else "warn", " ".join(sorted(tg)), f"{len(tg)}, limit {a.max_hashtags}")
    if a.no_link:
        look("link-in-body", "error", r"https?://\S+")

    if a.earlier:
        old = [read(p) for p in a.earlier[:10]]
        ask = lambda x: next((s for s in reversed(sents(x)) if s.endswith("?")), "")
        for p, o in zip(a.earlier, old):
            pairs = [("similarity", cosine(t, o), 0.55), ("same opening", cosine(ss[0], (sents(o) or [""])[0]), 0.5),
                     ("same closing question", cosine(ask(t), ask(o)), 0.6)]
            if len(shape(t)) >= 3 and len(shape(o)) >= 3:
                pairs.append(("same structure", difflib.SequenceMatcher(None, shape(t), shape(o)).ratio(), 0.9))
            if tg and tags(o):
                pairs.append(("same hashtags", len(tg & tags(o)) / len(tg | tags(o)), 0.6))
            for name, v, limit in pairs:
                if v >= limit:
                    hit(name, "flag", ss[0] if name != "same closing question" else ask(t), f"{v:.2f} against {p}, threshold {limit}")
        grams = lambda x: {tuple(words(x)[i:i + 4]) for i in range(len(words(x)) - 3)}
        seen = collections.Counter(g for o in old for g in grams(o))
        for g in grams(t):
            if seen[g] >= 2 and sum(w not in STOP for w in g) >= 2:
                hit("phrase reuse", "flag", " ".join(g), f"in {seen[g]} earlier posts")
    else:
        skipped.append("sameness, no earlier posts given")

    print(f"{len(ww)} words, {chars} characters, {len(ss)} sentences, {len(pp)} paragraphs, {len(tg)} hashtags")
    print(f"first line  {t.splitlines()[0][:160]}")
    if a.cut:
        print(f"before cut  {t[:a.cut]}")
    order = {"error": 0, "flag": 1, "warn": 2}
    for rule, sev, q, msg in sorted(hits, key=lambda h: order[h[1]]):
        print(f"{sev:<6} {rule:<28} \"{q}\"  {msg}")
    c = collections.Counter(h[1] for h in hits)
    print(f"\n{c['error']} errors, {c['flag']} flags, {c['warn']} warnings")
    for s in skipped:
        print("skipped  " + s)
    print("Still to read for: claims with no figure in them, brand safety, tone, and the six critic scores.")


if __name__ == "__main__":
    main()
