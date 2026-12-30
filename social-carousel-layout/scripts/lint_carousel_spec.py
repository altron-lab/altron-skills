#!/usr/bin/env python3
"""Deterministic Social Carousel & Launch Poster Layout Spec Linter.

Validates across 1:1 (1080x1080), 4:5 (1080x1350), and 9:16 (1080x1920):
1. Strict Root & Per-Element Multi-Locale Completeness:
   - Root JSON must declare a non-empty "locales" array of unique locale codes.
   - Optional --require-locales enforces required locale presence in root "locales".
   - Every text element on every slide across every variant MUST provide a non-empty,
     non-whitespace string for 100% of declared/required locales (MISSING_LOCALE_COPY -> FAIL).
   - Untranslated duplicate strings across distinct locales fail with UNTRANSLATED_DUPLICATE_COPY
     unless the element explicitly declares "allow_identical_i18n": true.
2. WCAG 2.1 relative luminance & hex contrast ratio math (AA / AAA).
3. Mobile 375px-feed minimum rendered font-size legibility.
4. Platform UI overlay safe-zone margins.
5. Single-delta-per-slide cognitive load budget (visual_deltas <= 1, focal_elements <= 3, word count <= 28).
6. Multi-locale (Latin + CJK) bounding-box line & height overflow checks.
7. Pairwise text box intersections within each slide.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
from typing import Dict, List, Optional, Sequence, Tuple


EXPECTED_CANVAS: Dict[str, Tuple[int, int]] = {
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "9:16": (1080, 1920),
}

# Safe-zone insets in canvas pixels: (top, right, bottom, left)
SAFE_ZONES: Dict[str, Tuple[int, int, int, int]] = {
    "1:1": (72, 64, 96, 64),
    "4:5": (80, 64, 110, 64),
    "9:16": (220, 132, 380, 64),
}

# Minimum rendered pixel height at 375px mobile viewport width
MIN_RENDERED_PX: Dict[str, float] = {
    "headline": 20.0,
    "body": 13.5,
    "badge": 11.0,
}


def parse_hex_rgb(hex_color: str) -> Tuple[float, float, float]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"Invalid hex color: {hex_color}")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (r, g, b)


def relative_luminance(hex_color: str) -> float:
    def linearize(c: float) -> float:
        return (c / 12.92) if c <= 0.04045 else (((c + 0.055) / 1.055) ** 2.4)

    r, g, b = parse_hex_rgb(hex_color)
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = relative_luminance(fg_hex)
    l2 = relative_luminance(bg_hex)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def is_cjk_char(ch: str) -> bool:
    return unicodedata.east_asian_width(ch) in {"W", "F"}


def estimate_text_lines(text: str, font_px: float, box_width: float) -> int:
    if not text.strip():
        return 0
    if box_width <= 0:
        return 999
    pixel_width = 0.0
    for ch in text.strip():
        if is_cjk_char(ch):
            pixel_width += 1.02 * font_px
        elif ch.isspace():
            pixel_width += 0.30 * font_px
        elif ch in "iIl1|.,:;!'":
            pixel_width += 0.32 * font_px
        else:
            pixel_width += 0.54 * font_px
    has_spaces = " " in text.strip()
    effective_width = pixel_width * (1.08 if has_spaces else 1.02)
    return max(1, math.ceil(effective_width / box_width))


def count_slide_words(text: str) -> int:
    cjk_chars = sum(1 for ch in text if is_cjk_char(ch))
    non_cjk = "".join(" " if is_cjk_char(ch) else ch for ch in text)
    latin_words = len([w for w in non_cjk.split() if w.strip()])
    return latin_words + math.ceil(cjk_chars / 2.2)


def normalize_for_dup_check(text: str) -> str:
    return " ".join(text.strip().split()).casefold()


def lint_spec(
    spec: Dict[str, object],
    mobile_viewport_px: float = 375.0,
    required_locales: Optional[Sequence[str]] = None,
) -> Dict[str, object]:
    global_fails: List[str] = []

    raw_locales = spec.get("locales")
    locales: List[str] = []
    if not isinstance(raw_locales, list) or len(raw_locales) == 0:
        global_fails.append(
            "INVALID_ROOT_LOCALES: Root JSON must declare a non-empty 'locales' array (e.g. [\"en\", \"de\", \"ja\"])."
        )
    else:
        seen_locales = set()
        for item in raw_locales:
            if not isinstance(item, str) or not item.strip():
                global_fails.append(
                    f"INVALID_ROOT_LOCALES: Locale entry {item!r} must be a non-empty string."
                )
            else:
                code = item.strip()
                if code in seen_locales:
                    global_fails.append(f"INVALID_ROOT_LOCALES: Duplicate locale '{code}' in root 'locales'.")
                else:
                    seen_locales.add(code)
                    locales.append(code)

    if required_locales:
        for req in required_locales:
            req_clean = req.strip()
            if not req_clean:
                continue
            if req_clean not in locales:
                global_fails.append(
                    f"MISSING_REQUIRED_LOCALE: Required locale '{req_clean}' is missing from root 'locales' ({locales})."
                )
                locales.append(req_clean)

    raw_variants = spec.get("variants")
    if not isinstance(raw_variants, list) or len(raw_variants) == 0:
        global_fails.append("EMPTY_SPEC_STRUCTURE: Root JSON must contain a non-empty 'variants' array.")
        variants: List[Dict[str, object]] = []
    else:
        variants = list(raw_variants)

    slide_reports: List[Dict[str, object]] = []
    counts = {"PASS": 0, "WARN": 0, "FAIL": 0}

    for variant in variants:
        ratio = str(variant.get("aspect_ratio", ""))
        canvas_w = int(variant.get("canvas_width", 0))
        canvas_h = int(variant.get("canvas_height", 0))
        scale = (mobile_viewport_px / canvas_w) if canvas_w > 0 else 0.0

        geom_errors: List[str] = list(global_fails)
        if ratio not in EXPECTED_CANVAS:
            geom_errors.append(f"Unsupported aspect_ratio '{ratio}' (expected 1:1, 4:5, or 9:16).")
        elif (canvas_w, canvas_h) != EXPECTED_CANVAS[ratio]:
            exp_w, exp_h = EXPECTED_CANVAS[ratio]
            geom_errors.append(
                f"Canvas {canvas_w}x{canvas_h} mismatches standard {ratio} ({exp_w}x{exp_h})."
            )

        safe_top, safe_right, safe_bottom, safe_left = SAFE_ZONES.get(ratio, (80, 64, 110, 64))
        slides = variant.get("slides")
        if not isinstance(slides, list) or len(slides) == 0:
            counts["FAIL"] += 1
            slide_reports.append(
                {
                    "aspect_ratio": ratio or "UNKNOWN",
                    "canvas": f"{canvas_w}x{canvas_h}",
                    "slide_index": 0,
                    "slide_title": "EMPTY_VARIANT",
                    "status": "FAIL",
                    "min_contrast_ratio": 0.0,
                    "wcag_tier": "LOW",
                    "rendered_375_px": "NA",
                    "visual_deltas": 0,
                    "focal_elements": 0,
                    "max_words": "0 (NA)",
                    "max_line_utilization_pct": 0.0,
                    "fails": geom_errors + [f"EMPTY_SPEC_STRUCTURE: Variant '{ratio}' contains 0 slides."],
                    "warns": [],
                }
            )
            continue

        for slide in slides:
            slide_num = int(slide["slide_index"])
            slide_bg = str(slide["background_hex"])
            visual_deltas = int(slide.get("visual_deltas", 1))
            focal_elements = int(slide.get("focal_elements", 1))

            fails: List[str] = list(geom_errors)
            warns: List[str] = []

            if visual_deltas < 0 or visual_deltas > 1:
                fails.append(
                    f"COGNITIVE_LOAD: visual_deltas={visual_deltas} violates single-delta-per-slide rule (0 <= visual_deltas <= 1)."
                )
            if focal_elements < 1 or focal_elements > 3:
                fails.append(
                    f"COGNITIVE_LOAD: focal_elements={focal_elements} violates focal anchor bounds (1 <= focal_elements <= 3)."
                )

            elements = slide.get("elements")
            if not isinstance(elements, list) or len(elements) == 0:
                fails.append("EMPTY_SPEC_STRUCTURE: Slide contains 0 text/layout elements.")
                elements = []

            min_contrast = float("inf")
            min_rendered_map: Dict[str, float] = {}
            max_line_util = 0.0
            words_by_locale: Dict[str, int] = {loc: 0 for loc in locales}
            boxes: List[Tuple[str, float, float, float, float]] = []

            for el in elements:
                el_id = str(el["id"])
                role = str(el["role"]).lower()
                font_px = float(el["font_px"])
                font_weight = int(el.get("font_weight", 400))
                line_height = float(el.get("line_height", 1.25))
                max_lines = int(el.get("max_lines", 3))
                fg_hex = str(el["fg_hex"])
                bg_hex = str(el.get("bg_hex", slide_bg))
                allow_identical_i18n = el.get("allow_identical_i18n") is True
                box = el["box"]
                bx, by, bw, bh = float(box["x"]), float(box["y"]), float(box["width"]), float(box["height"])
                right, bottom = bx + bw, by + bh
                if bw <= 0 or bh <= 0 or not all(math.isfinite(v) for v in (bx, by, right, bottom)):
                    fails.append(f"INVALID_BOX [{el_id}]: use finite coordinates and positive dimensions.")
                    continue

                # Touching edges have zero area and are valid.
                for other_id, x1, y1, x2, y2 in boxes:
                    left, top = max(x1, bx), max(y1, by)
                    dx, dy = min(x2, right) - left, min(y2, bottom) - top
                    if dx > 0 and dy > 0:
                        fails.append(
                            f"TEXT_BOX_OVERLAP [{other_id} / {el_id}]: "
                            f"{dx:g}×{dy:g}px at x={left:g}, y={top:g}."
                        )
                boxes.append((el_id, bx, by, right, bottom))

                # 1. WCAG Contrast
                cr = contrast_ratio(fg_hex, bg_hex)
                min_contrast = min(min_contrast, cr)
                rendered_px = font_px * scale
                is_large = rendered_px >= 24.0 or (rendered_px >= 18.66 and font_weight >= 700)
                aa_req = 3.0 if is_large else 4.5
                if cr < aa_req:
                    fails.append(
                        f"WCAG_CONTRAST [{el_id}]: {fg_hex} on {bg_hex} = {cr:.2f}:1 (< {aa_req:.1f}:1 AA)."
                    )

                # 2. Mobile 375px legibility
                role_floor = MIN_RENDERED_PX.get(role, 12.0)
                min_rendered_map[role] = min(min_rendered_map.get(role, rendered_px), rendered_px)
                if rendered_px < role_floor:
                    fails.append(
                        f"MOBILE_375_FONT [{el_id}]: {font_px:.0f}px canvas -> {rendered_px:.1f}px @ {mobile_viewport_px:.0f}px (< {role_floor:.1f}px {role} floor)."
                    )

                # 3. Safe-zone check
                if bx < safe_left:
                    fails.append(f"SAFE_ZONE [{el_id}]: x={bx:.0f} encroaches left safe margin ({safe_left}px).")
                if by < safe_top:
                    fails.append(f"SAFE_ZONE [{el_id}]: y={by:.0f} encroaches top UI safe zone ({safe_top}px).")
                if bx + bw > canvas_w - safe_right:
                    fails.append(
                        f"SAFE_ZONE [{el_id}]: right edge {bx + bw:.0f} exceeds max x {canvas_w - safe_right} ({ratio} right inset {safe_right}px)."
                    )
                if by + bh > canvas_h - safe_bottom:
                    fails.append(
                        f"SAFE_ZONE [{el_id}]: bottom edge {by + bh:.0f} exceeds max y {canvas_h - safe_bottom} ({ratio} bottom inset {safe_bottom}px)."
                    )

                # 4. Strict Locale Completeness, Duplicate-Translation Guard & Overflow Check
                raw_copy_map = el.get("copy_by_locale")
                if not isinstance(raw_copy_map, dict):
                    for loc in locales:
                        fails.append(
                            f"MISSING_LOCALE_COPY [{el_id} · {loc}]: 'copy_by_locale' object is missing or invalid."
                        )
                    continue

                valid_locale_texts: List[Tuple[str, str]] = []
                for loc in locales:
                    raw_val = raw_copy_map.get(loc)
                    if not isinstance(raw_val, str) or not raw_val.strip():
                        fails.append(
                            f"MISSING_LOCALE_COPY [{el_id} · {loc}]: missing, null, or whitespace-only copy for declared locale '{loc}'."
                        )
                        continue

                    txt = raw_val.strip()
                    valid_locale_texts.append((loc, txt))
                    words_by_locale[loc] += count_slide_words(txt)
                    est_lines = estimate_text_lines(txt, font_px, bw)
                    req_height = est_lines * font_px * line_height
                    max_line_util = max(max_line_util, (est_lines / max(1, max_lines)) * 100.0)
                    if est_lines > max_lines:
                        fails.append(
                            f"LOCALE_OVERFLOW [{el_id} · {loc}]: estimated {est_lines} lines > max_lines={max_lines} (\"{txt}\")."
                        )
                    elif req_height > bh:
                        fails.append(
                            f"LOCALE_OVERFLOW [{el_id} · {loc}]: {est_lines} lines need {req_height:.0f}px height > box.height={bh:.0f}px."
                        )

                if not allow_identical_i18n and len(valid_locale_texts) > 1:
                    seen_norm: Dict[str, str] = {}
                    for loc, txt in valid_locale_texts:
                        norm = normalize_for_dup_check(txt)
                        if norm in seen_norm:
                            prev_loc = seen_norm[norm]
                            fails.append(
                                f"UNTRANSLATED_DUPLICATE_COPY [{el_id} · {prev_loc}=={loc}]: identical copy \"{txt}\" across locales without allow_identical_i18n=true."
                            )
                        else:
                            seen_norm[norm] = loc

            if words_by_locale:
                max_locale, max_words = max(words_by_locale.items(), key=lambda kv: kv[1])
            else:
                max_locale, max_words = ("NA", 0)

            if max_words > 28:
                fails.append(
                    f"COGNITIVE_LOAD: Slide word count in '{max_locale}' is {max_words} words (> 28 max)."
                )
            elif max_words > 23:
                warns.append(
                    f"COGNITIVE_LOAD: Slide word count in '{max_locale}' is {max_words} words (approaching 28-word cap)."
                )

            if fails:
                status = "FAIL"
            elif warns:
                status = "WARN"
            else:
                status = "PASS"
            counts[status] += 1

            if min_contrast == float("inf"):
                min_contrast = 0.0
            rendered_summary = (
                ", ".join(f"{k}:{v:.1f}px" for k, v in sorted(min_rendered_map.items())) or "NA"
            )
            wcag_tier = "AAA" if min_contrast >= 7.0 else ("AA" if min_contrast >= 4.5 else "LOW")

            slide_reports.append(
                {
                    "aspect_ratio": ratio,
                    "canvas": f"{canvas_w}x{canvas_h}",
                    "slide_index": slide_num,
                    "slide_title": slide.get("title", f"Slide {slide_num}"),
                    "status": status,
                    "min_contrast_ratio": round(min_contrast, 2),
                    "wcag_tier": wcag_tier,
                    "rendered_375_px": rendered_summary,
                    "visual_deltas": visual_deltas,
                    "focal_elements": focal_elements,
                    "max_words": f"{max_words} ({max_locale})",
                    "max_line_utilization_pct": round(max_line_util, 1),
                    "fails": fails,
                    "warns": warns,
                }
            )

    # Ensure global fails still block export even when variants=[] produced 0 slide rows
    if global_fails and counts["FAIL"] == 0:
        counts["FAIL"] += len(global_fails)

    if counts["FAIL"] > 0:
        verdict = "BLOCKED"
    elif counts["WARN"] > 0:
        verdict = "EXPORT_WITH_WARNINGS"
    else:
        verdict = "EXPORT_READY"

    return {
        "product": spec.get("product", "Unnamed Product"),
        "campaign": spec.get("campaign", ""),
        "locales": locales,
        "global_fails": global_fails,
        "mobile_viewport_px": mobile_viewport_px,
        "verdict": verdict,
        "counts": counts,
        "slides": slide_reports,
    }


def format_markdown(spec_path: Path, report: Dict[str, object]) -> str:
    counts = report["counts"]
    locales_list = report["locales"]
    locales_label = ", ".join(locales_list) if locales_list else "NONE (INVALID)"
    lines = [
        f"# Social Carousel Layout Lint Report: `{spec_path.name}`",
        "",
        f"- **Product / Campaign**: **{report['product']}** — `{report['campaign']}`",
        f"- **Export Verdict**: `{report['verdict']}` (`{counts['PASS']} PASS` | `{counts['WARN']} WARN` | `{counts['FAIL']} FAIL`)",
        f"- **Locales Checked**: `{locales_label}` @ `{report['mobile_viewport_px']:.0f}px` mobile feed width",
        "",
        "| Variant | Slide | Status | Min WCAG Contrast | 375px Rendered Sizes | Deltas / Focal | Peak Words | Line Fit |",
        "| :---: | :--- | :---: | :---: | :--- | :---: | :---: | :---: |",
    ]
    for s in report["slides"]:
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{s['aspect_ratio']}`",
                    f"#{s['slide_index']} {s['slide_title']}",
                    f"**{s['status']}**",
                    f"{s['min_contrast_ratio']:.2f}:1 ({s['wcag_tier']})",
                    s["rendered_375_px"],
                    f"{s['visual_deltas']} / {s['focal_elements']}",
                    s["max_words"],
                    f"{s['max_line_utilization_pct']:.0f}%",
                ]
            )
            + " |"
        )

    issues = [
        (s, msg)
        for s in report["slides"]
        for msg in (s["fails"] + s["warns"])
    ]
    global_only = report.get("global_fails", [])
    if issues or global_only:
        lines.extend(["", "## Findings & Required Adjustments", ""])
        if not report["slides"]:
            for gmsg in global_only:
                lines.append(f"- **[GLOBAL]** {gmsg}")
        for s, msg in issues:
            lines.append(f"- **[{s['aspect_ratio']} · Slide #{s['slide_index']}]** {msg}")
    else:
        lines.extend(
            [
                "",
                "## Findings",
                "",
                "- All slides across every aspect ratio and 100% of declared locales satisfy non-empty localized copy, WCAG contrast, 375px mobile font floors, UI overlay safe zones, and single-delta cognitive budgets.",
            ]
        )
    return "\n".join(lines)


def run_self_tests() -> int:
    """Adversarial & boundary regression tests for locale stripping, duplicate i18n, and geometry."""
    base_spec = {
        "product": "Notes Demo",
        "campaign": "self_test",
        "locales": ["en", "de", "ja"],
        "variants": [
            {
                "aspect_ratio": "4:5",
                "canvas_width": 1080,
                "canvas_height": 1350,
                "slides": [
                    {
                        "slide_index": 1,
                        "title": "Cover",
                        "background_hex": "#0F172A",
                        "visual_deltas": 1,
                        "focal_elements": 2,
                        "elements": [
                            {
                                "id": "hero_headline",
                                "role": "headline",
                                "font_px": 64,
                                "font_weight": 800,
                                "line_height": 1.2,
                                "max_lines": 3,
                                "fg_hex": "#F8FAFC",
                                "bg_hex": "#0F172A",
                                "box": {"x": 84, "y": 200, "width": 912, "height": 260},
                                "copy_by_locale": {
                                    "en": "Offline notes merge cleanly.",
                                    "de": "Offline-Notizen sauber zusammenführen.",
                                    "ja": "オフライン開発ノートを瞬時に同期",
                                },
                            }
                        ],
                    }
                ],
            }
        ],
    }

    failures: List[str] = []

    # 1. Valid baseline passes
    r_ok = lint_spec(base_spec, required_locales=["en", "de", "ja"])
    if r_ok["verdict"] != "EXPORT_READY" or r_ok["counts"]["FAIL"] != 0:
        failures.append(f"Baseline valid spec failed: {r_ok}")

    # 2. Adversarial bug test: deleting all 'ja' strings MUST fail & block
    stripped_ja = copy.deepcopy(base_spec)
    del stripped_ja["variants"][0]["slides"][0]["elements"][0]["copy_by_locale"]["ja"]
    r_no_ja = lint_spec(stripped_ja)
    if r_no_ja["verdict"] != "BLOCKED" or r_no_ja["counts"]["FAIL"] == 0:
        failures.append("Adversarial stripped 'ja' copy falsely passed!")
    elif not any("MISSING_LOCALE_COPY" in f for f in r_no_ja["slides"][0]["fails"]):
        failures.append(f"Expected MISSING_LOCALE_COPY on stripped 'ja', got: {r_no_ja['slides'][0]['fails']}")

    # 3. Whitespace-only 'ja' string MUST fail & block
    blank_ja = copy.deepcopy(base_spec)
    blank_ja["variants"][0]["slides"][0]["elements"][0]["copy_by_locale"]["ja"] = "   "
    r_blank_ja = lint_spec(blank_ja)
    if r_blank_ja["verdict"] != "BLOCKED":
        failures.append("Whitespace-only 'ja' copy falsely passed!")

    # 4. Empty root "locales": [] MUST fail & block
    empty_locales = copy.deepcopy(base_spec)
    empty_locales["locales"] = []
    r_empty_loc = lint_spec(empty_locales)
    if r_empty_loc["verdict"] != "BLOCKED":
        failures.append("Empty root 'locales' array falsely passed!")

    # 5. Tampered root "locales" missing 'ja' caught by --require-locales en,de,ja
    tampered_root = copy.deepcopy(stripped_ja)
    tampered_root["locales"] = ["en", "de"]
    r_req = lint_spec(tampered_root, required_locales=["en", "de", "ja"])
    if r_req["verdict"] != "BLOCKED":
        failures.append("--require-locales failed to catch removed 'ja' from root locales!")

    # 6. Copy-pasted English into Japanese without allow_identical_i18n MUST fail
    dup_i18n = copy.deepcopy(base_spec)
    dup_i18n["variants"][0]["slides"][0]["elements"][0]["copy_by_locale"]["ja"] = "Offline notes merge cleanly."
    r_dup = lint_spec(dup_i18n)
    if r_dup["verdict"] != "BLOCKED" or not any(
        "UNTRANSLATED_DUPLICATE_COPY" in f for f in r_dup["slides"][0]["fails"]
    ):
        failures.append("Copy-pasted untranslated duplicate locale string falsely passed!")

    # 7. Identical brand badge WITH allow_identical_i18n=True is allowed
    allowed_dup = copy.deepcopy(dup_i18n)
    allowed_dup["variants"][0]["slides"][0]["elements"][0]["allow_identical_i18n"] = True
    r_allowed = lint_spec(allowed_dup)
    if r_allowed["verdict"] != "EXPORT_READY":
        failures.append(f"allow_identical_i18n=true failed unexpectedly: {r_allowed}")

    geometry_cases = [
        (200, 912, "TEXT_BOX_OVERLAP"),  # same position
        (459, 912, "TEXT_BOX_OVERLAP"),  # one pixel of overlap
        (460, 912, None),                # shared edge
        (480, 0, "INVALID_BOX"),
    ]
    for y, width, expected in geometry_cases:
        spec = copy.deepcopy(base_spec)
        elements = spec["variants"][0]["slides"][0]["elements"]
        second = copy.deepcopy(elements[0])
        second.update(id="caption", role="body")
        second["box"].update(y=y, width=width)
        elements.append(second)
        report = lint_spec(spec)
        errors = report["slides"][0]["fails"]
        if expected is None:
            if report["verdict"] != "EXPORT_READY":
                failures.append(f"Adjacent boxes rejected: {errors}")
        elif report["verdict"] != "BLOCKED" or not any(e.startswith(expected) for e in errors):
            failures.append(f"Expected {expected} at y={y}, width={width}, got {errors}")

    if failures:
        for msg in failures:
            print(f"FAIL: {msg}", file=sys.stderr)
        return 1

    count = 7 + len(geometry_cases)
    print(f"SELF_TEST_OK: {count}/{count} multi-locale adversarial & geometry assertions passed.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic Social Carousel & Poster JSON Layout Linter.")
    ap.add_argument("spec_json_path", nargs="?", type=Path, help="Path to carousel layout JSON spec.")
    ap.add_argument(
        "--mobile-viewport-px",
        type=float,
        default=375.0,
        help="Reference mobile feed viewport width in CSS pixels (default: 375).",
    )
    ap.add_argument(
        "--require-locales",
        type=str,
        default="",
        help="Comma-separated locales required to exist in root 'locales' and on every element (e.g. en,de,ja).",
    )
    ap.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    ap.add_argument(
        "--no-fail-exit",
        action="store_true",
        help="Exit 0 even if FAIL findings are present.",
    )
    ap.add_argument(
        "--self-test",
        action="store_true",
        help="Run built-in adversarial locale & geometry unit tests and exit.",
    )
    args = ap.parse_args()

    if args.self_test:
        return run_self_tests()

    if args.spec_json_path is None:
        ap.error("spec_json_path is required unless --self-test is specified.")
    if not args.spec_json_path.is_file():
        print(f"Error: Spec JSON file not found: {args.spec_json_path}", file=sys.stderr)
        return 2

    required_locales = [s.strip() for s in args.require_locales.split(",") if s.strip()]
    spec = json.loads(args.spec_json_path.read_text(encoding="utf-8"))
    report = lint_spec(
        spec,
        mobile_viewport_px=args.mobile_viewport_px,
        required_locales=required_locales or None,
    )

    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(args.spec_json_path, report))

    if report["verdict"] == "BLOCKED" and not args.no_fail_exit:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
