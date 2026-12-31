#!/usr/bin/env python3
"""Поиск DESIGN.md-гайдов по 500+ приложениям (репозиторий 21ar/open-ui, MIT).

Использование:
  python open_ui.py --list                # показать все приложения
  python open_ui.py --app stripe          # найти путь к DESIGN.md
  python open_ui.py --app stripe --fetch  # скачать сам DESIGN.md в stdout
  python open_ui.py --search bot          # найти приложения по подстроке

Индекс guides/index.json (≈800 КБ) качается один раз и кэшируется в
%TEMP%/open_ui_index.json. Содержимое DESIGN.md забирается по требованию,
репозиторий целиком (5+ ГБ) клонировать не нужно.
"""
import json
import os
import re
import sys
import urllib.request

INDEX_URL = "https://raw.githubusercontent.com/21ar/open-ui/main/guides/index.json"
RAW = "https://raw.githubusercontent.com/21ar/open-ui/main/"


def cache_path():
    base = os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp"
    return os.path.join(base, "open_ui_index.json")


def load_index():
    p = cache_path()
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    with urllib.request.urlopen(INDEX_URL, timeout=60) as r:
        data = json.load(r)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return data


def apps(idx):
    return idx.get("apps", {})


def main():
    a = sys.argv[1:]
    if not a or "--help" in a:
        print(__doc__)
        return
    idx = load_index()
    table = apps(idx)
    if "--list" in a:
        for name in sorted(table):
            print(name)
        return
    if "--search" in a:
        q = a[a.index("--search") + 1].lower()
        for name in sorted(table):
            if q in name.lower():
                print(name, "->", table[name])
        return
    if "--app" in a:
        name = a[a.index("--app") + 1]
        hit = None
        for key, path in table.items():
            if key.lower() == name.lower():
                hit = (key, path)
                break
        if not hit:
            cand = [(k, v) for k, v in table.items() if name.lower() in k.lower()]
            if not cand:
                print("не найдено:", name)
                sys.exit(1)
            hit = cand[0]
            print("точное совпадение не найдено, беру:", hit[0])
        key, path = hit
        print(key, "->", path)
        if "--fetch" in a:
            with urllib.request.urlopen(RAW + path, timeout=60) as r:
                sys.stdout.write(r.read().decode("utf-8", "replace"))
        return
    print("неизвестные аргументы; --help")


if __name__ == "__main__":
    main()
