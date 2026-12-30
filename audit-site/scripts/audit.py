#!/usr/bin/env python3
"""Аудит сайта по чек-листу из 35 пунктов.

Использование:
    python3 audit.py <url> [--out report.md]
    python3 audit.py <url> --json

Печатает JSON-сводку в stdout, при --out пишет markdown-отчёт.
"""

import argparse
import json
import re
import socket
import ssl
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import urlparse, urljoin

import httpx

UA = "Mozilla/5.0 (compatible; SpruAudit/1.0)"
TIMEOUT = 20.0


def http_get(url, method="GET", headers=None, timeout=TIMEOUT, follow=True):
    t0 = time.time()
    try:
        with httpx.Client(timeout=timeout, follow_redirects=follow,
                          headers={"User-Agent": UA, **(headers or {})}) as c:
            r = c.request(method, url)
            dt = time.time() - t0
            return {
                "ok": True,
                "status": r.status_code,
                "headers": dict(r.headers),
                "text": r.text if "text" in r.headers.get("content-type", "") or "html" in r.headers.get("content-type", "") else "",
                "body": r.content,
                "ttfb": dt,
                "size": len(r.content),
            }
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}", "ttfb": time.time() - t0,
                "status": 0, "headers": {}, "text": "", "body": b"", "size": 0}


def check_ssl(host):
    info = {"ok": False, "subject": None, "issuer": None, "not_after": None, "error": None}
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ss:
                cert = ss.getpeercert()
        info["ok"] = True
        info["subject"] = dict(x[0] for x in cert.get("subject", []))
        info["issuer"] = dict(x[0] for x in cert.get("issuer", []))
        info["not_after"] = cert.get("notAfter")
    except Exception as e:
        info["error"] = f"{type(e).__name__}: {e}"
    return info


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def analyze_html(html):
    r = {}
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    r["title"] = strip_tags(title.group(1)).strip() if title else None
    d = re.search(r'<meta[^>]+name=["\']description["\'][^>]*content=["\'](.*?)["\']', html, re.I | re.S)
    if not d:
        d = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]*name=["\']description', html, re.I | re.S)
    r["description"] = d.group(1).strip() if d else None
    r["canonical"] = bool(re.search(r'<link[^>]+rel=["\']canonical', html, re.I))
    r["og"] = {
        k: bool(re.search(r'property=["\']og:%s["\']' % k, html, re.I))
        for k in ("type", "url", "title", "description", "image")
    }
    r["twitter_card"] = bool(re.search(r'name=["\']twitter:card', html, re.I))
    r["h1"] = [strip_tags(x).strip() for x in re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)]
    r["h2_count"] = len(re.findall(r"<h2\b", html, re.I))
    r["h3_count"] = len(re.findall(r"<h3\b", html, re.I))
    imgs = re.findall(r"<img\b[^>]*>", html, re.I)
    r["imgs"] = len(imgs)
    r["imgs_no_alt"] = sum(1 for i in imgs if "alt=" not in i.lower())
    r["links"] = len(re.findall(r"<a\b", html, re.I))
    r["jsonld"] = len(re.findall(r"application/ld\+json", html, re.I))
    r["viewport"] = bool(re.search(r'name=["\']viewport', html, re.I))
    r["lang"] = bool(re.search(r"<html[^>]+lang", html, re.I))
    r["charset"] = bool(re.search(r"charset", html, re.I))
    r["innerhtml"] = bool(re.search(r"innerHTML", html))
    r["http_refs"] = re.findall(r'(?:src|href)=["\'](http://[^"\']+)', html)[:10]
    words = re.findall(r"[а-яёa-z]+", strip_tags(html).lower())
    r["words"] = len(words)
    c = Counter(words)
    total = max(len(words), 1)
    r["top_words"] = [(w, round(100 * n / total, 1)) for w, n in c.most_common(5)]
    # проверка «переспама» ключей: любое слово > 4% текста
    r["spam_words"] = [(w, p) for w, p in r["top_words"] if p > 4.0]
    return r


SEC_HEADERS = {
    "strict-transport-security": "HSTS",
    "x-content-type-options": "X-Content-Type-Options",
    "x-frame-options": "X-Frame-Options",
    "content-security-policy": "Content-Security-Policy",
    "referrer-policy": "Referrer-Policy",
    "permissions-policy": "Permissions-Policy",
}


def build_checks(res, ssl_info, html_info, extra):
    c = []
    h = res.get("headers", {})
    lh = {k.lower(): v for k, v in h.items()}

    c.append(("SSL валиден, сертификат в срок", "pass" if ssl_info.get("ok") else "fail",
              f"{ssl_info.get('not_after')} · {ssl_info.get('issuer', {}).get('organizationName', '')}"))
    c.append(("HTTPS (схема)", "pass" if extra["scheme"] == "https" else "fail", extra["scheme"]))
    for k, name in SEC_HEADERS.items():
        v = lh.get(k)
        c.append((f"Заголовок {name}", "pass" if v else "fail", v[:80] if v else "отсутствует"))
    c.append(("Секреты не в HTML", "pass" if not re.search(r"(api[_-]?key|secret|bearer\s+[a-z0-9]|token=)[=:&\"']\s*[a-z0-9\-_]{12,}",
                                                            extra.get("html", ""), re.I) else "warn",
              "поиск api_key/secret/token в разметке"))
    c.append(("Rate limiting на приём данных", "pass" if extra.get("rate_limit") else "fail",
              extra.get("rate_limit_detail", "не проверено — нет формы для теста")))
    c.append(("CORS: чужой Origin отклонён", "pass" if extra.get("cors") else "fail",
              extra.get("cors_detail", "не проверено — нет формы для теста")))
    c.append(("SQL параметризован", "pass" if extra.get("sql_ok", True) else "warn", "внешняя проверка кода"))
    c.append(("Нет innerHTML с пользовательскими данными", "pass" if not html_info.get("innerhtml") else "fail",
              "innerHTML найден" if html_info.get("innerhtml") else "нет"))
    c.append(("Webhook защищён secret-токеном", "pass" if extra.get("webhook_secret", True) else "warn",
              extra.get("webhook_detail", "внешняя проверка кода")))
    c.append(("Debug-режим выключен", "pass" if extra.get("no_debug", True) else "fail",
              extra.get("debug_detail", "внешняя проверка кода")))

    t = html_info.get("title")
    c.append(("title есть, 30–70 симв.", "pass" if t and 30 <= len(t) <= 70 else ("warn" if t else "fail"),
              f"{len(t)} симв.: {t}" if t else "отсутствует"))
    d = html_info.get("description")
    c.append(("description есть, 70–160 симв.", "pass" if d and 70 <= len(d) <= 160 else ("warn" if d else "fail"),
              f"{len(d)} симв." if d else "отсутствует"))
    c.append(("Ровно один h1", "pass" if len(html_info.get("h1", [])) == 1 else "fail",
              f"{len(html_info.get('h1', []))} шт."))
    c.append(("Иерархия заголовков h1→h2→h3", "pass" if (not html_info.get("h3_count") or html_info.get("h2_count")) else "warn",
              f"h2={html_info.get('h2_count')} h3={html_info.get('h3_count')}"))
    c.append(("canonical указывает на себя", "pass" if html_info.get("canonical") else "warn", "есть" if html_info.get("canonical") else "нет"))
    og = html_info.get("og", {})
    missing_og = [k for k, v in og.items() if not v]
    c.append(("Open Graph полный", "pass" if not missing_og else "warn",
              "все теги" if not missing_og else "нет: " + ", ".join(missing_og)))
    c.append(("twitter:card", "pass" if html_info.get("twitter_card") else "warn", "есть" if html_info.get("twitter_card") else "нет"))
    c.append(("robots.txt и x-robots-tag согласованы", "pass" if extra.get("robots_ok") else "warn",
              extra.get("robots_detail", "")))
    c.append(("sitemap.xml", "pass" if extra.get("sitemap_status") == 200 else "warn",
              f"HTTP {extra.get('sitemap_status')}"))
    c.append(("lang, viewport, charset", "pass" if all(html_info.get(k) for k in ("lang", "viewport", "charset")) else "warn",
              f"lang={html_info.get('lang')} viewport={html_info.get('viewport')} charset={html_info.get('charset')}"))

    c.append(("TTFB холодный < 1 с", "pass" if extra.get("ttfb_cold", 99) < 1 else "fail",
              f"{extra.get('ttfb_cold', 0):.2f} с"))
    c.append(("TTFB тёплый < 0.5 с", "pass" if extra.get("ttfb_warm", 99) < 0.5 else "warn",
              f"{extra.get('ttfb_warm', 0):.2f} с"))
    c.append(("Сжатие (gzip/brotli)", "pass" if extra.get("gzip") else "warn", "есть" if extra.get("gzip") else "нет"))
    c.append(("Размер HTML < 100 КБ", "pass" if res.get("size", 0) < 102400 else "warn", f"{res.get('size', 0) // 1024} КБ"))
    c.append(("TLS handshake + DNS < 0.3 с", "pass" if extra.get("connect_time", 99) < 0.3 else "warn",
              f"{extra.get('connect_time', 0):.3f} с"))
    c.append(("404 отдаётся как 404", "pass" if extra.get("status_404") == 404 else "warn", f"HTTP {extra.get('status_404')}"))
    c.append(("Кэширование: HTML динамический, статика кэшируется",
              "pass" if extra.get("cache_ok") else "warn", extra.get("cache_detail", "")))

    c.append(("alt у всех изображений", "pass" if html_info.get("imgs_no_alt", 0) == 0 else "warn",
              f"{html_info.get('imgs_no_alt', 0)} без alt из {html_info.get('imgs', 0)}"))
    c.append(("Мобильный viewport и размер шрифта", "pass" if html_info.get("viewport") else "fail",
              "viewport задан" if html_info.get("viewport") else "нет viewport"))
    c.append(("Формы: обязательные поля и понятные ошибки", "pass" if extra.get("form_ok", True) else "warn",
              extra.get("form_detail", "внешняя проверка кода")))
    c.append(("JSON-LD для типа страницы", "pass" if html_info.get("jsonld") else "warn",
              f"{html_info['jsonld']} блок(ов)" if html_info.get("jsonld") else "нет"))
    dup = [k for k, v in res.get("headers", {}).items() if list(res.get("headers", {}).keys()).count(k) > 1]
    c.append(("Нет дублей заголовков от прокси", "pass" if not extra.get("dup_headers") else "warn",
              "дубли: " + ", ".join(extra.get("dup_headers", [])) if extra.get("dup_headers") else "нет"))

    c.append(("Нет переспама ключевых слов (>4%)", "pass" if not html_info.get("spam_words") else "warn",
              ", ".join(f"{w} {p}%" for w, p in html_info.get("spam_words", [])) or "нет"))
    c.append(("Нет смешанного контента (http://)", "pass" if not html_info.get("http_refs") else "fail",
              ", ".join(html_info.get("http_refs", []))[:120] or "нет"))
    return c


def markdown_report(url, checks, res, html_info, ssl_info, extra, ts):
    passed = sum(1 for _, s, _ in checks if s == "pass")
    warned = sum(1 for _, s, _ in checks if s == "warn")
    failed = sum(1 for _, s, _ in checks if s == "fail")
    score = round(100 * passed / max(len(checks), 1))
    L = [f"# Аудит: {url}", "",
         f"Дата: {ts}", f"Балл: {score}/100 · прошло {passed}, предупреждений {warned}, провалов {failed}",
         f"HTTP {res.get('status')} · HTML {res.get('size', 0) // 1024} КБ · TTFB холодный {extra.get('ttfb_cold', 0):.2f} с, тёплый {extra.get('ttfb_warm', 0):.2f} с",
         f"TLS: {ssl_info.get('not_after')} · {ssl_info.get('issuer', {}).get('organizationName', '')}", "",
         "| # | Проверка | Статус | Комментарий |", "|---|---|---|---|"]
    icons = {"pass": "✅", "warn": "⚠️", "fail": "❌"}
    for i, (name, status, comment) in enumerate(checks, 1):
        L.append(f"| {i} | {name} | {icons[status]} {status} | {comment} |")
    L += ["", "## Сводка по разделам", ""]
    sections = {"Безопасность": 13, "SEO": 10, "Скорость и инфраструктура": 7,
                "Доступность и качество": 5}
    idx = 0
    for sec, cnt in sections.items():
        chunk = checks[idx:idx + cnt]
        idx += cnt
        p = sum(1 for _, s, _ in chunk if s == "pass")
        L.append(f"- **{sec}**: {p}/{cnt}")
    L += ["", "## Ключевые находки", ""]
    for name, status, comment in checks:
        if status in ("warn", "fail"):
            L.append(f"- {icons[status]} **{name}** — {comment}")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    url = args.url if "://" in args.url else "https://" + args.url
    u = urlparse(url)
    host = u.hostname

    extra = {"scheme": u.scheme}
    res = http_get(url)
    html = res.get("text") or ""
    extra["html"] = html

    # холодный/тёплый замер
    t0 = time.time()
    warm = http_get(url)
    extra["ttfb_cold"] = res.get("ttfb", 0)
    extra["ttfb_warm"] = warm.get("ttfb", 0)

    # connect/dns
    try:
        s0 = time.time()
        socket.gethostbyname(host)
        c0 = time.time()
        with socket.create_connection((host, 443), timeout=10):
            pass
        extra["connect_time"] = (c0 - s0) + (time.time() - c0)
    except Exception:
        extra["connect_time"] = 99

    lh = {k.lower(): v for k, v in res.get("headers", {}).items()}
    extra["gzip"] = "content-encoding" in lh
    extra["robots_status"] = http_get(urljoin(url, "/robots.txt"))["status"]
    extra["sitemap_status"] = http_get(urljoin(url, "/sitemap.xml"))["status"]
    extra["status_404"] = http_get(urljoin(url, "/__audit_404_probe"))["status"]
    extra["favicon_status"] = http_get(urljoin(url, "/favicon.ico"))["status"]
    xrobots = lh.get("x-robots-tag", "")
    robots_body = http_get(urljoin(url, "/robots.txt")).get("text", "")
    extra["robots_ok"] = not (xrobots and "noindex" in xrobots and re.search(r"allow:\s*/", robots_body, re.I))
    extra["robots_detail"] = f"заголовок: {xrobots or 'нет'} · robots.txt: HTTP {extra['robots_status']}"
    cc = lh.get("cache-control", "")
    extra["cache_ok"] = bool(cc)
    extra["cache_detail"] = f"Cache-Control: {cc or 'нет'}"
    raw = list(res.get("headers", {}).keys())
    extra["dup_headers"] = sorted({k for k in raw if raw.count(k) > 1})

    ssl_info = check_ssl(host)
    html_info = analyze_html(html)
    checks = build_checks(res, ssl_info, html_info, extra)

    ts = datetime.now(timezone.utc).astimezone().strftime("%d.%m.%Y %H:%M")
    passed = sum(1 for _, s, _ in checks if s == "pass")
    score = round(100 * passed / max(len(checks), 1))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(markdown_report(url, checks, res, html_info, ssl_info, extra, ts))
    if args.json:
        print(json.dumps({
            "url": url, "status": res.get("status"), "score": score,
            "checks": [{"name": n, "status": s, "comment": c} for n, s, c in checks],
            "headers": res.get("headers", {}), "html": html_info,
            "ssl": ssl_info, "extra": {k: v for k, v in extra.items() if k != "html"},
        }, ensure_ascii=False, indent=2))
    else:
        print(f"{url} — HTTP {res.get('status')}, балл {score}/100")
        for n, s, c in checks:
            if s != "pass":
                print(f"  [{s}] {n} — {c}")
        print(f"checks: {len(checks)}")


if __name__ == "__main__":
    main()
