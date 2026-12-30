"""Pull out everything in a draft that has to be checked. Standard library only.

Usage:  python copy_facts.py page.html          (html, md or txt; use - for stdin)
        python copy_facts.py draft.md --json

Lists figures, superlatives, promises, urgency, quotes, contact details, prices,
placeholders, buttons and links, and the text hidden behind a page (title, meta
description, alt text, form labels, schema descriptions). It lists. It does not
decide whether a line is true.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser

RULES = [
    ("phone", r"(?<!\d)\+?\(?\d{2,5}\)?[ .-]\d{3,4}[ .-]?\d{3,5}(?!\d)"),
    ("figure", r"(?<![\w/#-])(?:[$\u00a3\u20ac]\s?)?\d[\d,.]*\d?(?:\s?(?:%|percent|per cent|x\b|times|k\b|m\b|million|billion|minutes?|hours?|days?|weeks?|months?|years?|clients?|customers?|users?|reviews?|stars?))?"),
    ("superlative", r"\b(?:best|leading|largest|fastest|cheapest|lowest|highest|only|first|top|number one|no\.? ?1|#1|unrivall?ed|unmatched|unbeatable|world[- ]class|award[- ]winning|most (?:trusted|popular|advanced|reliable))\b"),
    ("promise", r"\b(?:guarantee[sd]?|always|never|100 ?%|risk[- ]free|no risk|certain(?:ly)?|every time|will (?:save|double|triple|increase|boost|eliminate|cure)|proven|instant(?:ly)?|zero)\b"),
    ("urgency", r"\b(?:only \d+ (?:left|spots?|slots?|places?|seats?)[\w ]{0,12}|last chance|limited (?:time|offer|spots?|places?)|ends (?:today|tonight|soon|\w+day)|hurry|act now|today only|while stocks last|before it['\u2019]s too late|don['\u2019]t miss)\b"),
    ("authority", r"\b(?:studies|research|experts?|surveys?|scientists|doctors) (?:show|shows|say|says|agree|suggest|suggests|prove|proves|recommend|recommends)\b|\b(?:clinically|scientifically) \w+\b|\bcertified\b|\baccredited\b|\blicen[sc]ed\b|\binsured\b|\bas seen (?:in|on)\b|\btrusted by\b"),
    ("sensitive topic", r"\b(?:cure[sd]?|heals?|treat(?:s|ment)?|pain|weight loss|disease|anxiety|safe|safety|toxic|chemical[- ]free|returns?|profit|income|invest(?:ment|ing)?|tax|legal|compliant|compliance|secure|eco[- ]friendly|sustainable|carbon neutral|organic|natural)\b"),
    ("comparison", r"\b(?:better|faster|cheaper|safer|easier|more \w+|less \w+) than\b|\bunlike\b|\bcompared (?:to|with)\b|\bvs\.?\b"),
    ("placeholder", r"\[[^\]\n]{2,60}\](?!\()|\blorem\b|\bipsum\b|\bTBD\b|\bTBC\b|\bXXX+\b|\{\{[^}]*\}\}|\byour (?:company|brand|text) here\b|\bneeds proof\b"),
    ("email", r"[\w.+-]+@[\w-]+\.[\w.]{2,}"),
    ("quote", r"[\"\u201c][^\"\u201c\u201d\n]{25,}[\"\u201d]"),
]
WEAK_BUTTON = re.compile(r"^(?:submit|click here|learn more|read more|more|go|send|next|continue|get started|here)$", re.I)
SKIP = {"script", "style", "noscript", "template"}
BLOCK = {"p", "div", "li", "br", "section", "tr", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "header", "footer", "nav",
         "button", "a", "label", "summary", "details", "figcaption", "blockquote", "option", "article", "main", "form"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.hidden, self.buttons, self.heads = [], [], [], []
        self.stack, self.cap, self.ld = [], None, None

    def note(self, where, text):
        if text and text.strip():
            self.hidden.append((where, " ".join(text.split()), self.getpos()[0]))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key in ("description", "og:title", "og:description", "twitter:title", "twitter:description"):
                self.note(key, a.get("content"))
        if tag == "script" and "ld+json" in (a.get("type") or ""):
            self.ld = []
        if tag == "img":
            if a.get("alt") is None:
                self.note("img with no alt attribute", a.get("src") or "?")
            self.note("alt", a.get("alt"))
        for k in ("placeholder", "aria-label", "title", "data-tooltip"):
            self.note(k, a.get(k))
        if tag == "input" and (a.get("type") or "").lower() in ("submit", "button"):
            self.buttons.append((a.get("value") or "", "form", self.getpos()[0]))
        if tag in SKIP:
            self.stack.append(tag)
        if tag in ("title", "a", "button", "h1", "h2", "h3"):
            self.cap = (tag, a.get("href"), [], self.getpos()[0])
        if tag in BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag == "script" and self.ld is not None:
            blob, self.ld = "".join(self.ld), None
            for m in re.finditer(r'"(description|name|text|telephone|email|price|slogan)"\s*:\s*"((?:[^"\\]|\\.)*)"', blob):
                self.note("schema " + m.group(1), m.group(2))
        if tag in SKIP and self.stack and self.stack[-1] == tag:
            self.stack.pop()
        if self.cap and self.cap[0] == tag:
            t, href, parts, ln = self.cap
            text = " ".join("".join(parts).split())
            if t == "title":
                self.note("title tag", text)
            elif t in ("a", "button"):
                self.buttons.append((text, href if t == "a" else "button", ln))
            else:
                self.heads.append((t, text, ln))
            self.cap = None
        if tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if self.ld is not None:
            self.ld.append(data)
        if self.stack:
            self.out.append("\n" * data.count("\n"))
            return
        if self.cap:
            self.cap[2].append(data)
            if self.cap[0] == "title":
                return
        self.out.append(data)


def gather(raw, is_html):
    hidden, buttons, heads = [], [], []
    if is_html:
        p = Page()
        p.feed(raw)
        p.close()
        text, hidden, buttons, heads = "".join(p.out), p.hidden, p.buttons, p.heads
    else:
        text = raw
        for i, line in enumerate(raw.split("\n"), 1):
            m = re.match(r"(#{1,3})\s+(.*)", line)
            if m:
                heads.append((f"h{len(m.group(1))}", m.group(2), i))
            for m in re.finditer(r"!\[([^\]]*)\]\([^)]*\)", line):
                hidden.append(("alt", m.group(1), i))
            for m in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)]*)\)", line):
                buttons.append((m.group(1), m.group(2), i))
            m = re.match(r"\W*(button|cta|primary cta|secondary cta)\W+(.+)", line, re.I)
            if m:
                buttons.append((m.group(2).strip(" *\"`"), "draft", i))
            m = re.match(r"\W*(meta title|title tag|meta description|alt text)\W+(.+)", line, re.I)
            if m:
                hidden.append((m.group(1).lower(), m.group(2).strip(" *\""), i))
    text = re.sub(r"(?m)^(\s*)\d+\.(?=\s)", r"\1", text)  # list numbers are not figures
    lines = [l for l in text.split("\n")]
    found = []

    def look(where, s):
        spans = {}
        for kind, rx in RULES:
            for m in re.finditer(rx, s, re.I):
                if kind == "figure" and any(a <= m.start() < b for a, b in spans.get("phone", [])):
                    continue
                spans.setdefault(kind, []).append(m.span())
                a, b = max(0, m.start() - 45), min(len(s), m.end() + 45)
                found.append({"kind": kind, "hit": " ".join(m.group(0).split())[:90], "where": where, "context": " ".join(s[a:b].split())})
    for i, l in enumerate(lines, 1):
        if l.strip():
            look(f"text line {i}" if not is_html else "body", l)
    for where, s, ln in hidden:
        look(f"{where}, line {ln}", s)
    words = re.findall(r"[\w'\u2019]+", text)
    low = [w.lower() for w in words]
    you = sum(w in ("you", "your", "yours", "you're", "you\u2019re", "you'll", "you\u2019ll") for w in low)
    we = sum(w in ("we", "our", "us", "ours", "we're", "we\u2019re", "we've", "we\u2019ve") for w in low)
    flags = []
    dest = {}
    for t, href, ln in buttons:
        if WEAK_BUTTON.match(t.strip()):
            flags.append(f"line {ln}: button text \"{t}\" does not say what happens")
        if not t.strip():
            flags.append(f"line {ln}: a link or button has no text")
        if href is not None and (href.strip() in ("", "#") or href.lower().startswith("javascript:")):
            flags.append(f"line {ln}: \"{t}\" goes nowhere ({href or 'empty'})")
        dest.setdefault((href or "").split("?")[0], set()).add(t.strip().lower())
    h1 = [h for h in heads if h[0] == "h1"]
    if len(h1) != 1:
        flags.append(f"{len(h1)} main headings (h1) found")
    for kind in ("email", "phone"):
        vals = {re.sub(r"[^\w@+.]", "", f["hit"]).lower().rstrip(".") for f in found if f["kind"] == kind}
        if len(vals) > 1:
            flags.append(f"{len(vals)} different {kind} values: {', '.join(sorted(vals))}")
    return {
        "counts": {"words": len(words), "you": you, "we": we,
                   "first 60 words": " ".join(words[:60])},
        "headings": [f"{t} {x}" for t, x, _ in heads],
        "actions": [f"line {ln}: \"{t}\" -> {href}" for t, href, ln in buttons],
        "behind the page": [f"line {ln}: {w} ({len(s)} characters) \"{s}\"" for w, s, ln in hidden],
        "flags": flags,
        "to check": found,
    }


def main():
    ap = argparse.ArgumentParser(description="List every line in a draft that needs checking.")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raw = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8-sig").read()
    res = gather(raw, bool(re.search(r"(?i)<(html|body|div|p|h1|section)\b", raw)))
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return
    for k, v in res["counts"].items():
        print(f"{k:<16} {v}")
    for part in ("headings", "actions", "behind the page", "flags"):
        print(f"\n== {part} ({len(res[part])})")
        for x in res[part]:
            print("  " + x)
    kinds = {}
    for f in res["to check"]:
        kinds.setdefault(f["kind"], []).append(f)
    for kind, _ in RULES:
        if kind in kinds:
            print(f"\n== {kind} ({len(kinds[kind])})")
            for f in kinds[kind]:
                print(f"  {f['hit']}  |  {f['where']}  |  ...{f['context']}...")
    print("\nA list to check, not a list of faults. Read each line in place.")


if __name__ == "__main__":
    main()
