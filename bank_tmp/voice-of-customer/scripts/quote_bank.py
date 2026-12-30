"""Check and count a table of customer quotes. Standard library only.

Usage:  python quote_bank.py quotes.csv
        python quote_bank.py quotes.csv --raw reviews.txt calls.txt

quotes.csv needs a header row with at least  quote, source, tag, theme
and may have  date, person (an anonymous id such as C14), strength (1 to 3), rating.
--raw checks that every quote really appears, word for word, in the raw files.
"""
import argparse
import collections
import csv
import re
import sys

TAGS = {"pain", "trigger", "outcome", "objection", "alternative", "delight", "category words"}
PERSONAL = [
    ("email address", r"[\w.+-]+@[\w-]+\.\w{2,}"),
    ("phone or account number", r"(?<!\d)(?:\+?\d[ -]?){8,}(?!\d)"),
    ("order or ticket number", r"\b(?:order|ticket|invoice|account|ref)\W{0,3}(?:no\.?|number|#)?\W{0,2}\d{3,}"),
    ("a possible name", r"\b(?:Mr|Mrs|Ms|Dr|my name is|this is|thanks to|spoke (?:to|with))\.? [A-Z][a-z]+"),
]


def flat(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return " ".join(t.split()).lower()


def main():
    ap = argparse.ArgumentParser(description="Check and count customer quotes.")
    ap.add_argument("csv")
    ap.add_argument("--raw", nargs="*", default=[])
    ap.add_argument("--thin", type=int, default=30, help="below this many quotes the sample is called thin")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    with open(a.csv, encoding="utf-8-sig", newline="") as fh:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if isinstance(v, (str, type(None)))} for r in csv.DictReader(fh)]
    if not rows or any(c not in rows[0] for c in ("quote", "source", "tag", "theme")):
        sys.exit("The file needs a header row with quote, source, tag and theme, and at least one row.")

    problems, seen = [], {}
    raw = flat("\n".join(open(p, encoding="utf-8-sig").read() for p in a.raw)) if a.raw else None
    for n, r in enumerate(rows, 2):
        q = flat(r["quote"]).strip('"')
        if not q:
            problems.append(f"row {n}: empty quote")
            continue
        if q in seen:
            problems.append(f"row {n}: same quote as row {seen[q]}, count it once")
        seen.setdefault(q, n)
        if not r["source"]:
            problems.append(f"row {n}: no source")
        for t in re.split(r"[;/]", r["tag"].lower()):
            if t.strip() not in TAGS:
                problems.append(f"row {n}: tag \"{t.strip()}\" is not one of the seven")
        for label, rx in PERSONAL:
            if re.search(rx, r["quote"]):
                problems.append(f"row {n}: may hold {label}, remove or mask it")
        if raw is not None:
            parts = [p.strip(" .") for p in re.split(r"\.\.\.|\u2026|\[[^\]]*\]", q) if p.strip(" .")]
            if not all(p in raw for p in parts):
                problems.append(f"row {n}: not found word for word in the raw files: \"{r['quote'][:70]}\"")

    themes = collections.defaultdict(list)
    for r in rows:
        if r["quote"]:
            themes[(r["theme"].lower() or "no theme", r["tag"].lower())].append(r)

    def voices(rs):
        ids = [x.get("person") or "" for x in rs]
        return len({i for i in ids if i}) + sum(not i for i in ids)

    print("quotes  people  sources  strong  tag             theme")
    order = sorted(themes.items(), key=lambda kv: (-voices(kv[1]), -len({x["source"] for x in kv[1]}), -len(kv[1])))
    for (theme, tag), rs in order:
        strong = sum((x.get("strength") or "") == "3" for x in rs)
        label = "  (a lead, not a pattern)" if voices(rs) < 3 else ""
        print(f"{len(rs):<7} {voices(rs):<7} {len({x['source'] for x in rs}):<8} {strong:<7} {tag:<15} {theme}{label}")
    src = collections.Counter(r["source"] for r in rows)
    print("\nby source  " + ", ".join(f"{s or 'none'} {c}" for s, c in src.most_common()))
    dates = sorted(d for d in (r.get("date", "") for r in rows) if re.match(r"\d{4}-\d{2}", d))
    if dates:
        print(f"dates      {dates[0]} to {dates[-1]}, {len(rows) - len(dates)} with no usable date")
    if len(seen) < a.thin:
        print(f"thin       {len(seen)} different quotes, under {a.thin}. Say so at the top of the report.")
    top = src.most_common(1)[0]
    if len(rows) >= 5 and top[1] / len(rows) > 0.7:
        print(f"one sided  {round(100 * top[1] / len(rows))}% of quotes come from {top[0]}")
    missing = TAGS - {t.strip() for r in rows for t in re.split(r"[;/]", r["tag"].lower())}
    if missing:
        print("no quotes  " + ", ".join(sorted(missing)))
    if raw is None:
        print("raw check  skipped, no raw files given")
    print(f"\nproblems {len(problems)}")
    for p in problems:
        print("  " + p)


if __name__ == "__main__":
    main()
