"""Measure a list of headline options and point at the weak ones. Standard library only.

Usage:  python headline_check.py options.txt --place page
        python headline_check.py options.txt --max 90 --must "roof,leeds"

One option per line. A line may start with an angle and a bar, as in
    outcome | Your books closed by the 5th of every month
--place sets a working range (page, tagline, button, search). --max sets the limit
of the real slot, which you should take from the platform or the design itself.
"""
import argparse
import re
import sys

PLACES = {  # working ranges, not rules: (unit, low, high)
    "page": ("words", 4, 12), "tagline": ("words", 2, 7), "button": ("words", 2, 5), "search": ("characters", 30, 60),
}
HYPE = r"unlock|unleash|elevate|supercharge|revolutioni[sz]e|revolutionary|transform|empower|game[- ]chang\w+|ultimate|next[- ]level|effortless(?:ly)?|seamless(?:ly)?|cutting[- ]edge|world[- ]class|reimagin\w+|redefin\w+"
SOFT = r"solutions?|innovative|quality|excellence|passion(?:ate)?|trusted|leading|best|better|smarter|success|potential|experience|journey|future"
STOP = set("a an and are as at be by do for from get has have how if in is it its of on or our so that the their this to we what when who why with you your".split())


def key(text):
    return {re.sub(r"(ing|ed|es|s)$", "", w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def main():
    ap = argparse.ArgumentParser(description="Measure headline options.")
    ap.add_argument("file")
    ap.add_argument("--place", choices=PLACES)
    ap.add_argument("--max", type=int, help="character limit of the real slot")
    ap.add_argument("--must", default="", help="comma separated words the headline should hold, such as the ad's words")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raw = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8-sig").read()
    rows = []
    for line in raw.splitlines():
        line = re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", line).strip()
        if line:
            angle, _, text = line.rpartition("|")
            rows.append((angle.strip(), text.strip().strip("\"\u201c\u201d")))
    must = [m.strip().lower() for m in a.must.split(",") if m.strip()]
    print("no  words  chars  headline")
    for i, (angle, text) in enumerate(rows, 1):
        words, chars, notes = len(text.split()), len(text), []
        if a.max and chars > a.max:
            notes.append(f"{chars - a.max} characters over the limit")
        if a.place:
            unit, lo, hi = PLACES[a.place]
            n = words if unit == "words" else chars
            if not lo <= n <= hi:
                notes.append(f"outside the usual {lo} to {hi} {unit}")
        for label, rx in (("hype", HYPE), ("says little", SOFT)):
            hits = sorted({m.group(0).lower() for m in re.finditer(rf"\b(?:{rx})\b", text, re.I)})
            if hits:
                notes.append(f"{label}: {', '.join(hits)}")
        if re.match(r"(?:do|does|are|is|can|could|would|want|need|ready|looking|have|tired)\b.*\?$", text, re.I):
            notes.append("the reader can answer no")
        if re.search(r"\bnot (?:just|only)\b|\bmore than (?:just )?an?\b|\bisn['\u2019]t (?:just|about)\b", text, re.I):
            notes.append("contrast frame")
        if re.search(r"\w[:\u2014]\s", text):
            notes.append("set up and reveal, try it as one line")
        if text.count(".") >= 2 and words <= 8:
            notes.append("staccato")
        if re.search(r"\d|%", text):
            notes.append("figure, needs its source")
        if "!" in text:
            notes.append("exclamation mark")
        missing = [m for m in must if m not in text.lower()]
        if missing:
            notes.append("missing: " + ", ".join(missing))
        for j in range(i - 1):
            x, y = key(text), key(rows[j][1])
            if x and y and len(x & y) / min(len(x), len(y)) >= 0.6:
                notes.append(f"close to option {j + 1}")
        print(f"{i:<3} {words:<6} {chars:<6} {('[' + angle + '] ') if angle else ''}{text}")
        for n in notes:
            print(f"                 - {n}")
    angles = {r[0].lower() for r in rows if r[0]}
    if angles:
        print(f"\n{len(rows)} options, {len(angles)} angles")
    print("Notes are reasons to look. A person decides whether a headline is clear, true and worth reading.")


if __name__ == "__main__":
    main()
