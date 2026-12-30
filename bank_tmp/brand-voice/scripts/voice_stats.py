"""Measure the habits in writing samples, and compare a draft with them. Standard library only.

Usage:  python voice_stats.py sample1.md sample2.txt
        python voice_stats.py sample1.md sample2.txt --draft new.md --never "solutions,leverage"

Numbers describe habits that can be counted. They say nothing about humour, warmth
or judgement, so the quotes in the profile still come from reading.
"""
import argparse
import collections
import re
import statistics
import sys

W = r"[A-Za-z\u00c0-\u024f0-9]+(?:['\u2019-][A-Za-z\u00c0-\u024f0-9]+)*"
CONTR = re.compile(r"\b\w+(?:n['\u2019]t|['\u2019](?:re|ll|ve|m|d))\b|\b(?:it|that|there|here|what|who|let|he|she)['\u2019]s\b", re.I)
STOP = set("""a about after all also am an and any are as at be because been before but by can could did do does for from had has have
he her here him his how i if in into is it its just like more most my new no not now of on one only or other our out over own she so some
such than that the their them then there these they this those to too up us very was we were what when where which who why will with would you your""".split())


def clean(text):
    text = re.sub(r"\A---\n.*?\n---\n", "", text.replace("\r\n", "\n"), flags=re.S)
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"https?://\S+", "", text)


def split_sentences(par):
    return [s for s in re.split(r"(?<=[.!?])[\"\u201d')]*\s+(?=[\"\u201c'(]?[A-Z0-9\u00c0-\u00de])", par) if re.search(W, s)]


def measure(raw):
    text = clean(raw)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    heads = [b for b in blocks if b.startswith("#")]
    items = len(re.findall(r"(?m)^\s*(?:[-*+]|\d+[.)])\s+", text))
    pars = [" ".join(b.split()) for b in blocks if not re.match(r"#|\||[-*+]\s|\d+[.)]\s", b)]
    sents = [s for p in pars for s in split_sentences(p)]
    lens = [len(re.findall(W, s)) for s in sents] or [0]
    low = [w.lower().replace("\u2019", "'") for w in re.findall(W, text)]
    n = max(len(low), 1)
    k = lambda c: round(c * 1000 / n, 1)
    count = lambda rx: len(re.findall(rx, text))
    mean = statistics.mean(lens)
    return {
        "words": len(low),
        "sentences": len(sents),
        "typical sentence": statistics.median(lens),
        "longest sentence": max(lens),
        "short ones, 6 words or fewer, %": round(100 * sum(x <= 6 for x in lens) / len(lens)),
        "length variation": round(statistics.pstdev(lens) / mean, 2) if mean else 0,
        "sentences per paragraph": round(len(sents) / max(len(pars), 1), 1),
        "headings": len(heads),
        "list items": items,
        "questions, % of sentences": round(100 * sum(s.rstrip("\"'\u201d)").endswith("?") for s in sents) / max(len(sents), 1)),
        "exclamation marks /1000": k(count("!")),
        "long dashes /1000": k(count(r"\u2014|\s\u2013\s|\s--?\s")),
        "brackets /1000": k(count(r"\(")),
        "semicolons /1000": k(count(";")),
        "colons /1000": k(count(r":(?=\s)")),
        "contractions /1000": k(len(CONTR.findall(text))),
        "I, me, my /1000": k(sum(w.split("'")[0] in ("i", "me", "my") for w in low)),
        "we, us, our /1000": k(sum(w.split("'")[0] in ("we", "us", "our") for w in low)),
        "you, your /1000": k(sum(w.split("'")[0] in ("you", "your") for w in low)),
        "numbers /1000": k(sum(bool(re.search(r"\d", w)) for w in low)),
        "starts with And, But, So, %": round(100 * sum(bool(re.match(r"\W*(And|But|So|Or)\b", s)) for s in sents) / max(len(sents), 1)),
    }, sents, low, pars


def main():
    ap = argparse.ArgumentParser(description="Measure writing habits and compare a draft.")
    ap.add_argument("samples", nargs="+")
    ap.add_argument("--draft")
    ap.add_argument("--never", default="", help="comma separated words the profile bans")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    read = lambda p: open(p, encoding="utf-8-sig").read()
    got = [measure(read(p)) for p in a.samples]
    draft = measure(read(a.draft)) if a.draft else None
    for i, p in enumerate(a.samples, 1):
        print(f"sample {i}  {p}")
    if draft:
        print(f"draft     {a.draft}")
    print("\n" + "habit".ljust(34) + "".join(f"s{i}".rjust(8) for i in range(1, len(got) + 1)) + ("   draft" if draft else ""))
    outside = []
    for key in got[0][0]:
        vals = [g[0][key] for g in got]
        row = key.ljust(34) + "".join(str(v).rjust(8) for v in vals)
        if draft:
            d = draft[0][key]
            row += str(d).rjust(8)
            lo, hi = min(vals), max(vals)
            slack = max((hi - lo) * 0.5, abs(hi) * 0.25, 1 if key != "length variation" else 0.1)
            if key not in ("words", "sentences", "headings", "list items") and not lo - slack <= d <= hi + slack:
                outside.append(f"{key}: samples {lo} to {hi}, draft {d}")
                row += "   <"
        print(row)

    print("\nopening and closing lines")
    for i, (_, sents, _, _) in enumerate(got, 1):
        if sents:
            print(f"  s{i} opens  {sents[0][:110]}\n  s{i} closes {sents[-1][:110]}")
    starts = collections.Counter(re.findall(W, s)[0].lower() for g in got for s in g[1])
    print("\nmost common first words  " + ", ".join(f"{w} {c}" for w, c in starts.most_common(8)))
    in_samples = collections.Counter(w for g in got for w in {x for x in g[2] if x not in STOP and len(x) > 3})
    total = collections.Counter(w for g in got for w in g[2] if w not in STOP and len(w) > 3)
    need = 2 if len(got) > 1 else 1
    print("words they return to     " + ", ".join(f"{w} {c}" for w, c in total.most_common(60) if in_samples[w] >= need and c > 1)[:400])

    words = sum(g[0]["words"] for g in got)
    print(f"\n{len(got)} samples, {words} words in all")
    if len(got) < 3 or words < 1000:
        print("Thin. Treat every number as a hint and mark the profile low confidence.")
    if draft:
        print("\ndraft outside the range of the samples")
        for o in outside or ["nothing"]:
            print("  " + o)
        body = clean(read(a.draft))
        for w in filter(None, (x.strip() for x in a.never.split(","))):
            for m in re.finditer(rf"\b{re.escape(w)}\b", body, re.I):
                print(f"  never list: \"{w}\" in ...{' '.join(body[max(0, m.start() - 40):m.end() + 40].split())}...")
        known = {w for g in got for w in g[2]}
        fresh = collections.Counter(w for w in draft[2] if w not in known and w not in STOP and len(w) > 6)
        print("  long words not seen in any sample: " + (", ".join(w for w, _ in fresh.most_common(25)) or "none"))
        print("Outside the range is a reason to look, not a fault. The subject changes some of these numbers.")


if __name__ == "__main__":
    main()
