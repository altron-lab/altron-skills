"""Point at likely AI writing tells in a draft. Standard library only.

Usage:  python tell_scan.py draft.md            (md, txt or html; use - for stdin)
        python tell_scan.py draft.md --json

It points and counts. It does not judge. Every hit has to be read in place before
it is reported, because people write these patterns too. Tell numbers match
references/ai-tells.md. Tells that need a reader (6, 27, 30, 33, 36, 38 and
others) are listed at the end so nobody assumes they were checked.
"""
import argparse
import html
import json
import re
import statistics
import sys

W = r"[\w'\u2019-]+"
DASH = "\u2014"

PATTERNS = [
    # (tell number, name, group, regex)
    (1, "stock vocabulary", "words", r"\b(delv(?:e|es|ed|ing)|tapestry|realms?|testament|foster(?:s|ed|ing)?|leverag(?:e|es|ed|ing)|robust|seamless(?:ly)?|pivotal|crucial|vibrant|intricate|multifaceted|nuanced|underscor(?:e|es|ed|ing)|holistic(?:ally)?|landscape|plethora|myriad|bustling|paramount|streamlin(?:e|es|ed|ing)|bespoke|utili[sz](?:e|es|ed|ing))\b"),
    (2, "hype word", "words", r"\b(game[- ]chang(?:er|ers|ing)|revolutionary|revolutioni[sz]e[sd]?|cutting[- ]edge|state[- ]of[- ]the[- ]art|unlock(?:s|ed|ing)?|unleash(?:es|ed|ing)?|elevat(?:e|es|ed|ing)|supercharg(?:e|es|ed|ing)|empower(?:s|ed|ing)?|transformative|next[- ]level|world[- ]class|best[- ]in[- ]class|unparalleled)\b"),
    (3, "empty intensifier", "words", r"\b(truly|really|incredibly|absolutely|fundamentally|deeply|remarkably|exceptionally|undeniably)\b"),
    (4, "filler adverb", "words", r"\b(simply|just|actually|basically|essentially)\b"),
    (7, "vague amount", "words", r"\b(numerous|various|countless|a wide (?:range|array|variety) of|a (?:number|host|variety) of|significant(?:ly)?)\b"),
    (9, "contrast frame", "sentences", r"\b(?:it|this|that|we|they)(?:['\u2019]s| is|['\u2019]re| are)?(?: not|n['\u2019]t)(?: just| only| merely| simply| about)*\b[^.!?\n]{2,90}(?:[.;,!]|\u2014| -)\s*(?:it|this|that|they|we)(?:['\u2019]s|['\u2019]re| is| are)\b"),
    (9, "contrast frame", "sentences", r"\bnot (?:just|only|merely|simply|because)\b[^.!?\n]{2,80}\b(?:but|because)\b"),
    (9, "contrast frame", "sentences", r"\b(?:isn['\u2019]t|aren['\u2019]t|wasn['\u2019]t|is not) (?:just |only |merely |simply )[^.!?\n]{2,80}"),
    (10, "colon reveal", "sentences", r"\b(?:the (?:best part|result|catch|kicker|truth|problem|answer|secret|bottom line|takeaway|goal|twist))\s*:\s*\S[^\n.!?]{0,60}"),
    (12, "trailing ing clause", "sentences", r",\s+(?:thereby |thus |ultimately )?(?:highlight|underscor|emphasi[sz]|reflect|showcas|demonstrat|ensur|enabl|allow|foster|solidify|cement|mak|empower|reinforc|creat|driv|help)ing\b[^.!?\n]{3,90}[.!?]"),
    (13, "announced importance", "sentences", r"\b(?:it(?:['\u2019]s| is) (?:worth|important to) (?:noting|note|mention(?:ing)?|remember(?:ing)?)|importantly|notably|crucially|the key (?:point|takeaway|thing) (?:here )?is)\b"),
    (14, "self answered question", "sentences", r"(?:^|(?<=[.!?]\s))(?:the|and the|so,? why|why|so what|what)\b[^.!?\n]{0,45}\?\s+(?=[A-Z])[^.!?\n]{1,80}[.!]"),
    (15, "faux insight setup", "sentences", r"\b(?:here(?:['\u2019]s| is) (?:what|why|how|where)|what (?:nobody|no one) tells you|what most (?:people|teams|companies|brands) (?:miss|get wrong)|the (?:dirty|little[- ]known) secret)\b"),
    (16, "throat clearing", "sentences", r"\b(?:let me be (?:clear|honest)|here(?:['\u2019]s| is) the (?:thing|deal|kicker)|the (?:truth|reality|fact) is|let['\u2019]s (?:be (?:honest|real)|face it)|make no mistake|at the end of the day|at its core)\b"),
    (17, "inflated verb", "sentences", r"\b(?:serves? as|stands? as|acts? as an?|boasts?)\b"),
    (18, "negative list", "sentences", r"\bno [\w -]{2,30}[.,]\s*no [\w -]{2,30}[.,]"),
    (20, "hedge stack", "sentences", r"\b(?:may|might|could|can)\s+(?:potentially|possibly|perhaps|likely|help(?: to)? (?:possibly|potentially))\b"),
    (21, "warm up opener", "paragraphs", r"\b(?:in today['\u2019]s|in (?:a|the) world (?:of|where)|in the (?:realm|age|era) of|when it comes to|now more than ever|gone are the days)\b"),
    (25, "transition scaffolding", "paragraphs", r"(?:^|(?<=[.!?]\s))(?:moreover|furthermore|additionally|in addition|consequently|as such|that said|with that in mind)\b"),
    (26, "signpost line", "paragraphs", r"\b(?:let['\u2019]s (?:dive|break|explore|unpack|take a (?:closer )?look|look at|get started)|without further ado|buckle up|dive (?:in|into|deeper))\b"),
    (28, "recap ending", "piece", r"(?:^|(?<=[.!?]\s))(?:in conclusion|in summary|to sum up|in short|ultimately|overall|all in all)\b"),
    (31, "intro about the piece", "piece", r"\bin this (?:article|post|guide|blog|piece|section)\b"),
    (32, "chatbot leftover", "piece", r"\b(?:great question|i hope this helps|let me know if|as an ai|feel free to|certainly!|i['\u2019]d be happy to|here(?:['\u2019]s| is) (?:a|the|your) (?:rewritten|revised|polished|updated))\b"),
    (34, "nameless authority", "substance", r"\b(?:studies|research|experts?|data|analysts|surveys?|industry reports?|statistics) (?:have |has )?(?:shows?|shown|suggests?|agrees?|proves?|indicates?|says?|recommends?)\b"),
    (35, "puffed significance", "substance", r"\b(?:marks? a (?:pivotal|significant|turning|new)|plays? an? (?:vital|crucial|key|pivotal|significant|important) role|a testament to|paves? the way|sets? the stage|leaves? a lasting)\b"),
    (37, "figure to source", "substance", r"(?<![\w.])\d[\d,.]*\s?(?:%|percent|per cent|x|times)(?![\w])"),
    (38, "generic example", "substance", r"\b(?:imagine (?:a|you|that|being)|picture this|meet [A-Z][a-z]+[,.]|consider [A-Z][a-z]+, an?)\b"),
    (41, "false range", "sentences", r"\b(?:everything )?from " + W + r"(?: " + W + r"){0,3} to " + W + r"(?: " + W + r"){0,3}(?:, and everything in between)"),
    (41, "false range", "sentences", r"\beverything from\b[^.!?\n]{3,60}\bto\b"),
    (42, "audience sweep", "sentences", r"\bwhether you(?:['\u2019]re| are)\b[^.!?\n]{3,120}\bor\b"),
    (43, "arrival line", "sentences", r"\b(?:that(?:['\u2019]s| is) (?:where|why|when) [\w ]{1,30}(?:comes? in|steps? in|exists?)|enter [A-Z]\w+\.)"),
    (44, "participle opener", "sentences", r"(?:^|(?<=[.!?]\s))(?:Designed|Built|Crafted|Engineered|Created|Tailored|Rooted|Backed|Powered|Packed|Driven)\b[^.!?\n,]{3,80},"),
    (45, "mood adverb", "words", r"\b(quietly|effortlessly|genuinely|thoughtfully|beautifully|meticulously|carefully curated)\b"),
    (48, "evolving future line", "substance", r"\b(?:as \w+(?: \w+){0,3} continues? to (?:evolve|grow|change)|the future of [\w ]{2,30} is|ever[- ](?:evolving|changing|growing))\b"),
    (49, "stock metaphor", "words", r"\b(?:north star|backbone|cornerstone|bedrock|double[- ]edged sword|tip of the iceberg|secret sauce|(?:your|their|our|a|the) journey|heavy lifting|treasure trove|beacon)\b"),
]

NEEDS_A_READER = "6 synonym rotation, 8 noun piles, 19 things doing human verbs, 24 wise last line, 27 mirror structure, 30 no position, 33 portable sentence, 36 telling for showing, 40 lists for prose, 46 coined label, 50 brochure quote"


def load(path):
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8-sig").read()
    if path.lower().endswith((".html", ".htm")):
        text = re.sub(r"(?is)<(script|style)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), text)
        text = re.sub(r"(?i)</?(?:p|div|li|h[1-6]|br|section|tr|td|button|summary|details)\b[^>]*>", "\n\n", text)
        text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return text.replace("\r\n", "\n")


def mask(text):
    """Blank out code and frontmatter while keeping every line number."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.S)
    text = re.sub(r"(?ms)^```.*?^```", blank, text)
    text = re.sub(r"`[^`\n]*`", blank, text)
    return re.sub(r"https?://\S+", blank, text)


def paragraphs(text):
    out, pos = [], 0
    for block in re.split(r"(\n\s*\n)", text):
        lead = block.strip()
        if lead and not re.match(r"[#|>*+-]|\d+\.", lead):
            out.append((text.count("\n", 0, pos + block.find(lead[0])) + 1, " ".join(lead.split())))
        pos += len(block)
    return out


def sentences(par):
    return [s for s in re.split(r"(?<=[.!?])[\"\u201d']?\s+(?=[\"\u201c'(A-Z0-9])", par) if re.search(r"\w", s)]


def nwords(s):
    return len(re.findall(W, s))


def scan(text):
    body = mask(text)
    hits = []

    def add(line, no, name, group, quote, note=""):
        hits.append({"line": line, "tell": no, "name": name, "group": group,
                     "quote": " ".join(quote.split())[:140], "note": note})

    quoted = [m.span() for m in re.finditer(r"[\"\u201c][^\"\u201c\u201d\n]{3,}[\"\u201d]", body)]
    taken = set()
    for no, name, group, rx in PATTERNS:
        for m in re.finditer(rx, body, re.M if no in (44, 43) else re.I | re.M):
            line = body.count("\n", 0, m.start()) + 1
            if (no, m.start() // 25, line) in taken:
                continue
            taken.add((no, m.start() // 25, line))
            inside = any(a <= m.start() and m.end() <= b for a, b in quoted)
            add(line, no, name, group, m.group(0), "inside quotation marks" if inside else "")

    pars = paragraphs(body)
    sents = [(ln, s) for ln, p in pars for s in sentences(p)]
    for ln, p in pars:
        dashes = p.count(DASH) + len(re.findall(r"\s--?\s|\s\u2013\s", p))
        if dashes:
            add(ln, 11, "dash as a pause", "sentences", p[:100], f"{dashes} in this paragraph")
        run = 0
        for s in sentences(p) + ["x " * 9]:
            if nwords(s) <= 3:
                run += 1
            else:
                if run >= 2:
                    add(ln, 23, "staccato fragments", "paragraphs", p[:100], f"{run} in a row")
                run = 0
        for m in re.finditer(rf"\b{W}(?: {W}){{0,3}}, {W}(?: {W}){{0,3}},? and {W}(?: {W}){{0,2}}", p):
            add(ln, 22, "list of three", "paragraphs", m.group(0), "count these across the piece")

    lines = body.split("\n")
    lead_bullets = [i + 1 for i, l in enumerate(lines) if re.match(r"\s*(?:[-*+]|\d+\.)\s+\*\*[^*]+\*\*", l)]
    if len(lead_bullets) >= 3:
        add(lead_bullets[0], 39, "bold phrase starts every bullet", "format", lines[lead_bullets[0] - 1], f"{len(lead_bullets)} bullets")
    for i, l in enumerate(lines):
        h = re.match(r"#{1,6}\s+(.*)", l)
        if not h:
            continue
        head = h.group(1)
        if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", head):
            add(i + 1, 39, "emoji in heading", "format", head)
        ws = [w for w in re.findall(r"[A-Za-z]+", head) if len(w) > 3]
        if len(ws) >= 3 and all(w[0].isupper() for w in ws):
            add(i + 1, 40, "title case heading", "format", head)
        nxt = next((x for x in lines[i + 1:i + 4] if x.strip()), "")
        first = {w.lower() for w in re.findall(r"[A-Za-z]{4,}", re.split(r"[.!?]", nxt)[0])}
        key = {w.lower() for w in re.findall(r"[A-Za-z]{4,}", head)}
        if len(key) >= 2 and len(key & first) / len(key) >= 0.75:
            add(i + 1, 47, "first line echoes the heading", "paragraphs", head + " / " + nxt[:80])

    lens = [nwords(s) for _, s in sents]
    words = nwords(body)
    stats = {"words": words, "sentences": len(lens), "paragraphs": len(pars)}
    if len(lens) >= 5:
        mean = statistics.mean(lens)
        stats.update(mean_sentence=round(mean, 1), shortest=min(lens), longest=max(lens),
                     sentence_variation=round(statistics.pstdev(lens) / mean, 2))
        if len(lens) >= 8 and stats["sentence_variation"] < 0.35:
            add(sents[0][0], 29, "uniform rhythm", "piece", sents[0][1], f"variation {stats['sentence_variation']}, read it aloud")
    starts = {}
    for ln, s in sents:
        w = re.findall(W, s)[:1]
        if w:
            starts[w[0].lower()] = starts.get(w[0].lower(), 0) + 1
    stats["top_sentence_starts"] = sorted(starts.items(), key=lambda t: -t[1])[:5]
    hits.sort(key=lambda h: (h["line"], h["tell"]))
    live = [h for h in hits if not h["note"].startswith("inside")]
    stats["pointers"] = len(live)
    stats["pointers_per_300_words"] = round(len(live) * 300 / max(words, 1), 1)
    by = {}
    for h in live:
        by[f"{h['tell']} {h['name']}"] = by.get(f"{h['tell']} {h['name']}", 0) + 1
    stats["by_tell"] = dict(sorted(by.items(), key=lambda t: -t[1]))
    return hits, stats


def main():
    ap = argparse.ArgumentParser(description="Point at likely AI writing tells.")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    hits, stats = scan(load(a.file))
    if a.json:
        print(json.dumps({"stats": stats, "hits": hits}, ensure_ascii=False, indent=1))
        return
    for h in hits:
        note = f"  [{h['note']}]" if h["note"] else ""
        print(f"line {h['line']:<4} tell {h['tell']:<3} {h['name']:<24} \"{h['quote']}\"{note}")
    print()
    for k, v in stats.items():
        print(f"{k:<24} {v}")
    print("\nPointers only. Read each one in place before reporting it.")
    if stats["words"] < 100:
        print("Under 100 words, so the rate per 300 words means little. Use the list, not the rate.")
    print("Not checked by this script, read for them:", NEEDS_A_READER)


if __name__ == "__main__":
    main()
