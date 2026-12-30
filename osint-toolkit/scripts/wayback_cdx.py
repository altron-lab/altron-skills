#!/usr/bin/env python3
"""Список архивных снимков URL через Wayback CDX API. Без ключей, только stdlib.

Использование:
    python wayback_cdx.py example.com
    python wayback_cdx.py example.com --limit 20 --filter statuscode:200
"""
import argparse
import json
import sys
import urllib.request
import urllib.parse

CDX = "https://web.archive.org/cdx/search/cdx"


def fetch(url, limit, flt, timeout=30):
    params = {
        "url": url,
        "output": "json",
        "limit": str(limit),
        "collapse": "timestamp:8",
        "fl": "timestamp,original,statuscode,mimetype,digest",
    }
    if flt:
        params["filter"] = flt
    full = CDX + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(full, headers={"User-Agent": "osint-toolkit/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", "replace")
    data = json.loads(raw)
    if not data:
        return []
    head, *rows = data
    return [dict(zip(head, row)) for row in rows]


def main():
    ap = argparse.ArgumentParser(description="Wayback CDX: архивные снимки URL")
    ap.add_argument("url", help="домен или URL")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--filter", default="", help="например statuscode:200")
    ap.add_argument("--json", action="store_true", help="вывести JSON")
    a = ap.parse_args()
    try:
        rows = fetch(a.url, a.limit, a.filter)
    except Exception as e:
        print("ОШИБКА запроса к archive.org:", e, file=sys.stderr)
        sys.exit(1)
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    if not rows:
        print("Снимков не найдено")
        return
    for r in rows:
        print("%s  %s  %s  %s" % (r.get("timestamp"), r.get("statuscode"),
                                  r.get("mimetype"), r.get("original")))


if __name__ == "__main__":
    main()
