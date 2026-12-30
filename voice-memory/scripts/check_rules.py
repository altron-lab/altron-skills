"""Check a draft against approved banned words, and report the state of the log. Standard library only.

Usage:  python check_rules.py draft.md --memory writing-voice
        python check_rules.py --memory writing-voice --status

Reads the files described in references/file-formats.md. It never writes to them.
Rules that need judgement are listed so that a person or Claude reads for them.
"""
import argparse
import collections
import re
import sys
from pathlib import Path


def table(path):
    """Rows of the first markdown table in a file, as lists of cells. Retired rows are left out."""
    if not path.exists():
        return []
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip().startswith("|")]
    return [r for r in rows[1:] if not all(re.fullmatch(r":?-*:?", c) for c in r) and not re.match(r"retired\b", r[-1], re.I)]


def pattern(entry):
    word = re.sub(r"\([^)]*\)", "", entry).strip().strip("\"\u201c\u201d'")
    core = r"\s+".join(re.escape(p).replace("'", "['\u2019]") for p in word.split())
    if " " not in word and len(word) > 3:  # catch leverage, leverages, leveraged, leveraging
        stem = word[:-1] if word.endswith("e") else word
        core = rf"{re.escape(stem)}(?:e|es|ed|ing|s|ly)?" if word.endswith("e") else rf"{re.escape(word)}(?:s|es|ed|ing|ly)?"
    return rf"(?<!\w){core}(?!\w)"


def check(draft, mem):
    text = draft.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    body = re.sub(r"(?ms)^```.*?^```", blank, text)
    body = re.sub(r"`[^`\n]*`|https?://\S+", blank, body)
    quoted = [m.span() for m in re.finditer(r"[\"\u201c][^\"\u201c\u201d\n]{3,}[\"\u201d]", body)]
    rows, hits, skipped = table(mem / "banned-words.md"), 0, 0
    print(f"{len(rows)} approved banned words and phrases")
    for r in rows:
        r += [""] * (4 - len(r))
        for m in re.finditer(pattern(r[0]), body, re.I):
            line = body.count("\n", 0, m.start()) + 1
            around = " ".join(body[max(0, m.start() - 40):m.end() + 40].split())
            inside = any(a <= m.start() and m.end() <= b for a, b in quoted)
            skipped += inside
            hits += not inside
            print(f"  line {line:<4} {r[0]}  ->  {r[1]}  ({r[2]}){'  [inside quotation marks, leave]' if inside else ''}\n            ...{around}...")
    print(f"{hits} hits, {skipped} inside quotation marks")
    rules = table(mem / "rules.md")
    if rules:
        print("\nread the draft for these, they need judgement")
        for r in rules:
            print("  " + "  ".join(r[:3]))


def status(mem):
    log = mem / "feedback-log.md"
    text = log.read_text(encoding="utf-8-sig") if log.exists() else ""
    entries = re.findall(r"(?m)^##\s+(\d+)\s+(\d{4}-\d{2}-\d{2})", text)
    states = collections.Counter(re.sub(r"\s*\(.*", "", s).strip() for s in re.findall(r"(?mi)^Status\s+(.+)$", text))
    print(f"log        {len(entries)} entries" + (f", {entries[0][1]} to {entries[-1][1]}" if entries else ""))
    for s, n in states.most_common():
        print(f"           {n} {s}")
    dup = [n for n, c in collections.Counter(int(e[0]) for e in entries).items() if c > 1]
    if dup:
        print(f"           number used twice: {dup}")
    if len(entries) != sum(states.values()):
        print("           an entry has no status line")
    if states.get("new", 0) >= 5:
        print("           five or more new entries, time to group them into proposals")
    prop = mem / "proposed-rules.md"
    ptext = prop.read_text(encoding="utf-8-sig") if prop.exists() else ""
    waiting = re.findall(r"(?m)^###\s+(R-\d+\s+.+)$", ptext.split("## Decided")[0])
    print(f"waiting    {len(waiting)} proposals")
    for w in waiting:
        print("           " + w)
    print(f"approved   {len(table(mem / 'rules.md'))} rules, {len(table(mem / 'banned-words.md'))} banned words")


def main():
    ap = argparse.ArgumentParser(description="Check a draft against approved writing rules.")
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--memory", default="writing-voice")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mem = Path(a.memory)
    if not mem.is_dir():
        sys.exit(f"No folder named {a.memory}. Nothing has been remembered here yet.")
    if a.draft:
        check(Path(a.draft), mem)
    if a.status or not a.draft:
        status(mem)


if __name__ == "__main__":
    main()
