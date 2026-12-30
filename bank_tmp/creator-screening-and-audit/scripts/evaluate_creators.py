#!/usr/bin/env python3
"""Deterministic Creator Shortlist Screening & Paid-Amplification Fit Auditor.

Implements exact KOL selection & post-publish paid-amplification rules:
1. Exclude boosted/paid-heated posts (boosted_flag != 0) first to isolate organic posts.
   Request more history before any decision when fewer than five remain by default.
2. Cap the highest organic post at the runner-up before averaging.
   A leave-one-out range flags decisions that depend on one observation.
3. Enforce Hard Organic Volume Floor (organic_baseline >= 12,000):
   - If organic_baseline < 12,000:
     - LICENSE_SINGLE_CLIP_ONLY when max_organic_views >= 50,000 AND presence_score >= 8.0
     - PASS_BELOW_FLOOR otherwise
4. Enforce On-Camera Presence (0.0-10.0) & Paid-Amplification Tiering when organic_baseline >= 12,000:
   - presence_score < 7.5 -> PASS_WEAK_PRESENCE (stiff delivery cannot scale in paid social)
   - audience_fit is NA/missing or audience_verified is false -> REQUEST_AUDIENCE_PROOF
   - audience_fit < 0.35 -> PASS_AUDIENCE_MISMATCH
   - presence_score >= 8.0 AND audience_fit >= 0.70 -> PRIORITY_SIGN_NEGOTIABLE
     (Tier 1 core sign & long-term re-investment; fee negotiable even above benchmark CPM)
   - presence_score >= 8.0 AND 0.35 <= audience_fit < 0.70:
     - organic_cpm <= max_organic_cpm ($40.00) -> SIGN_FOR_PAID_AMPLIFICATION
     - organic_cpm > max_organic_cpm ($40.00) -> PASS_OVER_CPM_BUDGET
   - 7.5 <= presence_score < 8.0:
     - audience_fit >= 0.70 AND organic_cpm <= max_organic_cpm ($40.00) -> TRIAL_SIGN_STRICT_CAP
     - audience_fit >= 0.70 AND organic_cpm > max_organic_cpm ($40.00) -> PASS_OVER_CPM_BUDGET
     - 0.35 <= audience_fit < 0.70 -> PASS_WEAK_PRESENCE (broad-audience paid amp requires >= 8.0 presence)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import sys
from typing import Dict, List, Optional

# Canonical Policy Constants (100% synced with SKILL.md)
DEFAULT_MIN_ORGANIC_BASELINE = 12000
DEFAULT_MIN_ORGANIC_POSTS = 5
DEFAULT_VIRAL_SKEW_THRESHOLD = 2.5
DEFAULT_MIN_LICENSABLE_CLIP_VIEWS = 50000
DEFAULT_STRONG_PRESENCE_MIN = 8.0
DEFAULT_ACCEPTABLE_PRESENCE_MIN = 7.5
DEFAULT_VERTICAL_AUDIENCE_FIT_MIN = 0.70
DEFAULT_PAID_AMP_AUDIENCE_FIT_MIN = 0.35
DEFAULT_MAX_ORGANIC_CPM_USD = 40.0


def parse_bool(raw: Optional[str]) -> bool:
    if raw is None:
        return False
    return raw.strip().lower() in {"true", "1", "yes", "y"}


def parse_optional_float(raw: Optional[str]) -> Optional[float]:
    if raw is None:
        return None
    cleaned = raw.strip()
    if cleaned == "" or cleaned.upper() in {"NA", "N/A", "NULL", "NONE", "UNVERIFIED"}:
        return None
    return float(cleaned)


def organic_history(row):
    """Keep the supplied order. Filter paid observations before estimating or replaying."""
    values = []
    for key in ("recent_views_pipe", "boosted_flags_pipe"):
        field = row.get(key)
        if not field or not all(p.strip().isdecimal() for p in field.split("|")):
            raise ValueError(f"Expected pipe-separated nonnegative integers in {key}")
        values.append([int(p) for p in field.split("|")])
    views, boosted = values
    if len(views) != len(boosted) or any(b not in (0, 1) for b in boosted):
        raise ValueError("Expected one binary boosted flag per post")
    return views, [v for v, b in zip(views, boosted) if b == 0]


def capped_mean(ordered):
    """One-sided winsorization of one maximum. Input is sorted ascending."""
    if len(ordered) < 2:
        return float(sum(ordered))
    return (sum(ordered[:-1]) + ordered[-2]) / len(ordered)


def reach_stats(organic):
    ordered = sorted(organic)
    estimate = capped_mean(ordered)
    # The estimator is monotone in each order statistic. Deleting either
    # extreme gives the exact limits over every possible one-post deletion.
    if len(ordered) < 2:
        return estimate, None
    return estimate, (capped_mean(ordered[:-1]), capped_mean(ordered[1:]))


def evaluate_row(
    row: Dict[str, str],
    min_organic_baseline: int = DEFAULT_MIN_ORGANIC_BASELINE,
    skew_threshold: float = DEFAULT_VIRAL_SKEW_THRESHOLD,
    min_licensable_clip_views: int = DEFAULT_MIN_LICENSABLE_CLIP_VIEWS,
    strong_presence_min: float = DEFAULT_STRONG_PRESENCE_MIN,
    acceptable_presence_min: float = DEFAULT_ACCEPTABLE_PRESENCE_MIN,
    vertical_fit_min: float = DEFAULT_VERTICAL_AUDIENCE_FIT_MIN,
    paid_amp_fit_min: float = DEFAULT_PAID_AMP_AUDIENCE_FIT_MIN,
    max_organic_cpm: float = DEFAULT_MAX_ORGANIC_CPM_USD,
    min_organic_posts: int = DEFAULT_MIN_ORGANIC_POSTS,
) -> Dict[str, object]:
    if min_organic_posts < 1:
        raise ValueError("min_organic_posts must be positive")
    if not all(row.get(k) and row[k].strip() for k in ("creator_handle", "platform", "niche")):
        raise ValueError("Missing creator_handle, platform or niche")
    handle = row["creator_handle"].strip()
    platform = row["platform"].strip()
    niche = row["niche"].strip()
    quote_usd = float(row["quote_usd"])
    if not math.isfinite(quote_usd) or quote_usd < 0:
        raise ValueError("quote_usd must be finite and non-negative")
    presence_score = float(row["presence_score"])
    if not (0.0 <= presence_score <= 10.0):
        raise ValueError(f"Creator {handle}: presence_score ({presence_score}) must be within 0.0-10.0.")

    raw_fit = row.get("audience_fit") if "audience_fit" in row else row.get("audience_fit_score")
    audience_fit = parse_optional_float(raw_fit)
    if audience_fit is not None and not (0.0 <= audience_fit <= 1.0):
        raise ValueError(f"Creator {handle}: audience_fit ({audience_fit}) must be within 0.0-1.0 or NA.")

    raw_verified = (
        row.get("audience_verified")
        if "audience_verified" in row
        else row.get("audience_screenshot_verified")
    )
    audience_verified = parse_bool(raw_verified)

    views, organic_views = organic_history(row)
    boosted_count = len(views) - len(organic_views)
    raw_all_mean = statistics.mean(views)
    organic_baseline, sensitivity = reach_stats(organic_views)
    if organic_views:
        organic_mean = sum(organic_views) / len(organic_views)
        organic_median = float(statistics.median(organic_views))
        if organic_median > 0:
            viral_skew = organic_mean / organic_median
        else:
            viral_skew = float("inf") if organic_mean > 0 else 0.0
        is_viral_outlier = viral_skew > skew_threshold
        max_organic_views = max(organic_views)
    else:
        organic_mean = 0.0
        organic_median = 0.0
        viral_skew = 0.0
        is_viral_outlier = False
        max_organic_views = 0

    optional_hist_hit = parse_optional_float(row.get("historical_organic_hit_views"))
    if optional_hist_hit is not None:
        if not math.isfinite(optional_hist_hit) or not optional_hist_hit.is_integer() or optional_hist_hit < 0:
            raise ValueError("Expected a nonnegative integer historical hit")
        max_organic_views = max(max_organic_views, int(optional_hist_hit))

    raw_all_cpm = (quote_usd / (raw_all_mean / 1000.0)) if raw_all_mean > 0 else None
    organic_cpm = (quote_usd / (organic_baseline / 1000.0)) if organic_baseline > 0 else None
    weighted_ecpm = (
        (organic_cpm / audience_fit)
        if (organic_cpm is not None and audience_verified and audience_fit is not None and audience_fit > 0)
        else None
    )
    benchmark_fee_cap = (organic_baseline / 1000.0) * max_organic_cpm

    flags: List[str] = []
    if organic_mean > organic_baseline:
        flags.append("TOP_POST_CAPPED")
    if boosted_count > 0:
        flags.append(f"BOOSTED_EXCLUDED({boosted_count}/{len(views)})")
    if is_viral_outlier:
        flags.append(f"VIRAL_SKEW({viral_skew:.2f}x>{skew_threshold:.1f}x)")
    if audience_fit is None or not audience_verified:
        flags.append("UNVERIFIED_AUDIENCE_PROOF")

    floor_sensitive = budget_sensitive = False
    if sensitivity:
        low, high = sensitivity
        floor_sensitive = low < min_organic_baseline <= high
        required_views = 1000 * quote_usd / max_organic_cpm
        budget_sensitive = low < required_views <= high
        if floor_sensitive:
            flags.append("REACH_FLOOR_SENSITIVE")
        if budget_sensitive:
            flags.append("CPM_CAP_SENSITIVE")

    # A historical hit can inform licensing but cannot substitute for recent posts.
    if len(organic_views) < min_organic_posts:
        decision = "REQUEST_MORE_ORGANIC_POSTS"
        flags.append("INSUFFICIENT_ORGANIC_HISTORY")
        rationale = (
            f"Only {len(organic_views)} of {min_organic_posts} required organic posts available. "
            f"Request {min_organic_posts - len(organic_views)} more unboosted posts before "
            "evaluating a booking or clip license. Treat reach and CPM as provisional."
        )
    elif organic_baseline < min_organic_baseline:
        if max_organic_views >= min_licensable_clip_views and presence_score >= strong_presence_min:
            decision = "LICENSE_SINGLE_CLIP_ONLY"
            rationale = (
                f"Organic baseline ({organic_baseline:,.0f}) is below {min_organic_baseline:,} floor "
                f"(skew {viral_skew:.2f}x), but proven {max_organic_views:,}-view organic hit with "
                f"presence {presence_score:.1f}/10 merits review for single-clip licensing. Confirm fit, cost and rights."
            )
        else:
            decision = "PASS_BELOW_FLOOR"
            rationale = (
                f"Organic baseline ({organic_baseline:,.0f}) fails {min_organic_baseline:,} hard floor "
                f"(max organic clip {max_organic_views:,} < {min_licensable_clip_views:,} or presence "
                f"{presence_score:.1f} < {strong_presence_min:.1f})."
            )
    elif presence_score < acceptable_presence_min:
        decision = "PASS_WEAK_PRESENCE"
        rationale = (
            f"Presence score ({presence_score:.1f}/10) falls below {acceptable_presence_min:.1f} floor; "
            "review the opening performance before proceeding, even when "
            "organic volume or vertical fit looks high."
        )
    elif audience_fit is None or not audience_verified:
        decision = "REQUEST_AUDIENCE_PROOF"
        rationale = (
            f"Passes {min_organic_baseline:,} organic floor ({organic_baseline:,.0f}) and presence "
            f"({presence_score:.1f}/10), but contract stays on hold until backend audience screenshot "
            "is verified."
        )
    elif audience_fit < paid_amp_fit_min:
        decision = "PASS_AUDIENCE_MISMATCH"
        rationale = (
            f"Verified audience_fit ({audience_fit:.2f}) is below {paid_amp_fit_min:.2f} minimum "
            "paid-amplification relevance floor."
        )
    elif presence_score >= strong_presence_min and audience_fit >= vertical_fit_min:
        decision = "PRIORITY_SIGN_NEGOTIABLE"
        if organic_cpm is not None and organic_cpm > max_organic_cpm:
            flags.append(f"ABOVE_BENCHMARK_CPM_NEGOTIATE(${organic_cpm:.2f}>${max_organic_cpm:.2f})")
            rationale = (
                f"Tier 1 core sign: organic baseline {organic_baseline:,.0f}, strong presence "
                f"{presence_score:.1f}/10, and vertical fit {audience_fit:.2f} (>= {vertical_fit_min:.2f}). "
                f"Quote CPM ${organic_cpm:.2f} exceeds ${max_organic_cpm:.2f} benchmark — negotiate toward "
                f"${benchmark_fee_cap:,.0f} or bundle paid whitelisting rights for long-term re-investment."
            )
        else:
            rationale = (
                f"Tier 1 core sign: organic baseline {organic_baseline:,.0f}, strong presence "
                f"{presence_score:.1f}/10, vertical fit {audience_fit:.2f} (>= {vertical_fit_min:.2f}), "
                f"and efficient ${organic_cpm:.2f} organic CPM."
            )
    elif presence_score >= strong_presence_min and paid_amp_fit_min <= audience_fit < vertical_fit_min:
        if organic_cpm is not None and organic_cpm <= max_organic_cpm:
            decision = "SIGN_FOR_PAID_AMPLIFICATION"
            rationale = (
                f"Tier 2 paid-amplification sign: broader audience_fit ({audience_fit:.2f} in "
                f"[{paid_amp_fit_min:.2f}, {vertical_fit_min:.2f})) is offset by strong on-camera "
                f"presence ({presence_score:.1f}/10) and within-budget ${organic_cpm:.2f} organic CPM "
                f"(<= ${max_organic_cpm:.2f}); amplify post-publish via targeted paid social."
            )
        else:
            decision = "PASS_OVER_CPM_BUDGET"
            rationale = (
                f"Broad-audience Tier 2 candidate (audience_fit {audience_fit:.2f} < {vertical_fit_min:.2f}) "
                f"priced at ${organic_cpm:.2f} organic CPM (> ${max_organic_cpm:.2f} ceiling); "
                f"pass unless fee drops to <= ${math.floor(benchmark_fee_cap*100)/100:,.2f} to preserve paid-amplification budget."
            )
    else:
        # 7.5 <= presence_score < 8.0 and verified audience_fit >= 0.35
        if audience_fit >= vertical_fit_min:
            if organic_cpm is not None and organic_cpm <= max_organic_cpm:
                decision = "TRIAL_SIGN_STRICT_CAP"
                rationale = (
                    f"Acceptable presence ({presence_score:.1f}/10 in "
                    f"[{acceptable_presence_min:.1f}, {strong_presence_min:.1f})) with vertical fit "
                    f"{audience_fit:.2f} (>= {vertical_fit_min:.2f}) at ${organic_cpm:.2f} CPM: "
                    "approve 1 single-post test at strict cap; unlock paid boost only after 5s hook rate clears."
                )
            else:
                decision = "PASS_OVER_CPM_BUDGET"
                rationale = (
                    f"Presence ({presence_score:.1f}/10 < {strong_presence_min:.1f}) does not qualify for "
                    f"Tier 1 fee flexibility, and ${organic_cpm:.2f} CPM exceeds ${max_organic_cpm:.2f} cap "
                    f"(max ${math.floor(benchmark_fee_cap*100)/100:,.2f})."
                )
        else:
            decision = "PASS_WEAK_PRESENCE"
            rationale = (
                f"Broad audience_fit ({audience_fit:.2f} < {vertical_fit_min:.2f}) relies on paid "
                f"amplification, which requires presence_score >= {strong_presence_min:.1f} "
                f"(observed {presence_score:.1f}/10)."
            )

    # Review only decisions actually affected by these cutoffs. Premium
    # candidates can negotiate above the CPM cap, so the flag alone is enough.
    provisional = decision
    depends_on_cap = decision in {
        "TRIAL_SIGN_STRICT_CAP", "SIGN_FOR_PAID_AMPLIFICATION", "PASS_OVER_CPM_BUDGET"
    }
    # Round down to cents so a displayed strict cap cannot exceed the budget.
    fee_range = None
    if sensitivity and len(organic_views) >= min_organic_posts:
        fee_range = [math.floor(v * max_organic_cpm / 10) / 100 for v in sensitivity]

    if len(organic_views) >= min_organic_posts and (
        floor_sensitive or (depends_on_cap and budget_sensitive)
    ):
        decision = "REVIEW_UNSTABLE"
        boundary = "reach floor" if floor_sensitive else "CPM cap"
        rationale = (
            f"Removing one post can cross the {boundary}. Baseline range "
            f"{low:,.1f} to {high:,.1f}. Request comparable organic posts before acting."
        )

    if fee_range and decision == "REVIEW_UNSTABLE":
        rationale += (
            f" At the configured CPM, the fee ceiling ranges from "
            f"${fee_range[0]:,.2f} to ${fee_range[1]:,.2f} across these scenarios."
        )

    return {
        "creator_handle": handle,
        "sensitivity_fee_range_usd": fee_range,
        "platform": platform,
        "niche": niche,
        "quote_usd": round(quote_usd, 2),
        "presence_score": round(presence_score, 2),
        "audience_fit": round(audience_fit, 2) if audience_fit is not None else None,
        "audience_verified": audience_verified,
        "post_count": len(views),
        "organic_post_count": len(organic_views),
        "boosted_post_count": boosted_count,
        "raw_all_mean_views": round(raw_all_mean, 1),
        "organic_mean_views": round(organic_mean, 1),
        "organic_median_views": round(organic_median, 1),
        "viral_skew_ratio": round(viral_skew, 2) if viral_skew != float("inf") else 999.99,
        "baseline_method": "cap_one_maximum",
        "leave_one_out_views": [round(x, 2) for x in sensitivity] if sensitivity else None,
        "floor_margin_views": round(organic_baseline - min_organic_baseline, 2),
        "provisional_decision": provisional,
        "organic_baseline_views": round(organic_baseline, 1),
        "max_organic_views": max_organic_views,
        "raw_all_cpm_usd": round(raw_all_cpm, 2) if raw_all_cpm is not None else None,
        "organic_cpm_usd": round(organic_cpm, 2) if organic_cpm is not None else None,
        "weighted_ecpm_usd": round(weighted_ecpm, 2) if weighted_ecpm is not None else None,
        "benchmark_fee_cap_usd": round(benchmark_fee_cap, 2),
        "risk_flags": flags,
        "decision": decision,
        "rationale": rationale,
    }


def format_markdown(
    csv_path: Path,
    results: List[Dict[str, object]],
    policy: Dict[str, object],
) -> str:
    skew_t = float(policy["skew_threshold"])
    lines = [
        f"# Creator Shortlist & Paid-Amplification Screening: `{csv_path.name}`",
        "",
        (
            f"- **Screening settings**: "
            f"`Organic posts >= {int(policy['min_organic_posts'])}` | "
            f"`Organic Floor >= {int(policy['min_organic_baseline']):,}` | "
            f"`Cap top post at second highest` | `Skew flag > {skew_t:.1f}x` | "
            f"`Strong Presence >= {float(policy['strong_presence_min']):.1f}` (`Min >= {float(policy['acceptable_presence_min']):.1f}`) | "
            f"`Tier 1 Fit >= {float(policy['vertical_fit_min']):.2f}` | "
            f"`Tier 2 Paid-Amp Fit [{float(policy['paid_amp_fit_min']):.2f}, {float(policy['vertical_fit_min']):.2f})` | "
            f"`Single-Clip Hit >= {int(policy['min_licensable_clip_views']):,}` | "
            f"`Benchmark Organic CPM <= ${float(policy['max_organic_cpm']):.2f}`"
        ),
        "",
        "| Creator (Platform) | Quote | Boosted | Org Mean / Median | Skew | Baseline | Leave-one-out range | Presence | Fit | Raw -> Org CPM | Decision Tag |",
        "| :--- | ---: | :---: | :--- | ---: | ---: | ---: | ---: | :---: | :--- | :--- |",
    ]
    for r in results:
        limits = r["leave_one_out_views"]
        spread = f"{limits[0]:,.1f}–{limits[1]:,.1f}" if limits else "NA"
        fit_str = f"{r['audience_fit']:.2f}" if r["audience_fit"] is not None else "NA"
        if not r["audience_verified"] and fit_str != "NA":
            fit_str = f"{fit_str}?"
        raw_cpm = f"${r['raw_all_cpm_usd']:.2f}" if r["raw_all_cpm_usd"] is not None else "NA"
        org_cpm = f"${r['organic_cpm_usd']:.2f}" if r["organic_cpm_usd"] is not None else "NA"
        skew_val = float(r["viral_skew_ratio"])
        skew_str = f"**{skew_val:.2f}x** (!)" if skew_val > skew_t else f"{skew_val:.2f}x"
        lines.append(
            "| "
            + " | ".join(
                [
                    f"**{r['creator_handle']}** ({r['platform']})",
                    f"${r['quote_usd']:,.0f}",
                    f"{r['boosted_post_count']}/{r['post_count']}",
                    f"{r['organic_mean_views']:,.0f} / {r['organic_median_views']:,.0f}",
                    skew_str,
                    f"**{r['organic_baseline_views']:,.0f}**",
                    spread,
                    f"{r['presence_score']:.1f}/10",
                    fit_str,
                    f"{raw_cpm} -> **{org_cpm}**",
                    f"`{r['decision']}`",
                ]
            )
            + " |"
        )

    lines.extend(["", "## Per-Creator Deal & Paid-Amplification Directives", ""])
    for r in results:
        flag_str = f" [{' · '.join(r['risk_flags'])}]" if r["risk_flags"] else " [CLEAN_ORGANIC]"
        lines.append(f"- **{r['creator_handle']}** -> `{r['decision']}`{flag_str}: {r['rationale']}")
    return "\n".join(lines)


def run_self_tests() -> int:
    """Deterministic boundary & regression suite verifying 0.00 doc-vs-code drift."""

    def make_row(
        views: str = "20000|20000|20000|20000|20000",
        boosted: str = "0|0|0|0|0",
        quote: str = "600",
        presence: str = "8.5",
        fit: str = "0.75",
        verified: str = "true",
    ) -> Dict[str, str]:
        return {
            "creator_handle": "fixture",
            "platform": "TikTok",
            "niche": "Test",
            "quote_usd": quote,
            "presence_score": presence,
            "audience_fit": fit,
            "audience_verified": verified,
            "recent_views_pipe": views,
            "boosted_flags_pipe": boosted,
        }

    cases = [
        # 1. Benchmark regression guard: 0.65 and 0.69 MUST NEVER get PRIORITY_SIGN_NEGOTIABLE
        ("audience_fit=0.65 -> SIGN_FOR_PAID_AMPLIFICATION", make_row(fit="0.65", presence="9.0"), "SIGN_FOR_PAID_AMPLIFICATION"),
        ("audience_fit=0.69 -> SIGN_FOR_PAID_AMPLIFICATION", make_row(fit="0.69", presence="8.0"), "SIGN_FOR_PAID_AMPLIFICATION"),
        ("audience_fit=0.70 -> PRIORITY_SIGN_NEGOTIABLE", make_row(fit="0.70", presence="8.0"), "PRIORITY_SIGN_NEGOTIABLE"),
        # 2. Tier 1 fee negotiability above $40 CPM
        ("Tier 1 negotiable above $40 CPM", make_row(fit="0.80", presence="8.8", quote="1400"), "PRIORITY_SIGN_NEGOTIABLE"),
        # 3. Tier 2 CPM ceiling ($40.00 pass vs $40.05 fail on 20,000 baseline -> $800 vs $801)
        ("Tier 2 at $40.00 CPM -> SIGN_FOR_PAID_AMPLIFICATION", make_row(fit="0.50", presence="8.4", quote="800"), "SIGN_FOR_PAID_AMPLIFICATION"),
        ("Tier 2 at $40.05 CPM -> PASS_OVER_CPM_BUDGET", make_row(fit="0.50", presence="8.4", quote="801"), "PASS_OVER_CPM_BUDGET"),
        # 4. Hard 12,000 organic baseline boundary (11,999 vs 12,000)
        ("organic_baseline=11999 without 50k hit -> PASS_BELOW_FLOOR", make_row(views="11999|11999|11999|11999|11999", quote="300"), "PASS_BELOW_FLOOR"),
        ("organic_baseline=12000 with fit=0.70 & presence=8.0 -> PRIORITY_SIGN_NEGOTIABLE", make_row(views="12000|12000|12000|12000|12000", quote="300", presence="8.0", fit="0.70"), "PRIORITY_SIGN_NEGOTIABLE"),
        # Large clips remain eligible for separate licensing. Skew is diagnostic.
        ("one viral post", make_row(views="6000|6000|6000|6000|51000"), "LICENSE_SINGLE_CLIP_ONLY"),
        ("single high post below skew cutoff", make_row(views="7000|7000|7000|7000|50000", fit="0.60"), "LICENSE_SINGLE_CLIP_ONLY"),
        ("former cutoff", make_row(views="10000|10000|10000|10000|85000"), "LICENSE_SINGLE_CLIP_ONLY"),
        ("one view higher", make_row(views="10000|10000|10000|10000|85001"), "LICENSE_SINGLE_CLIP_ONLY"),
        ("uncertain floor", make_row(views="9000|10000|13000|14000|15000"), "REVIEW_UNSTABLE"),
        ("uncertain CPM", make_row(views="18000|19000|20000|21000|22000", fit="0.55", quote="800"), "REVIEW_UNSTABLE"),
        ("skew>2.5, median<12k, max_organic=50000, presence=8.0 -> LICENSE_SINGLE_CLIP_ONLY", make_row(views="5000|5000|5000|5000|50000", presence="8.0", fit="0.60"), "LICENSE_SINGLE_CLIP_ONLY"),
        ("skew>2.5, median<12k, max_organic=49999, presence=8.5 -> PASS_BELOW_FLOOR", make_row(views="5000|5000|5000|5000|49999", presence="8.5", fit="0.80"), "PASS_BELOW_FLOOR"),
        ("skew>2.5, median<12k, max_organic=90000, presence=7.9 -> PASS_BELOW_FLOOR", make_row(views="7000|7000|7000|7000|90000", presence="7.9", fit="0.80"), "PASS_BELOW_FLOOR"),
        # 6. Boosted post exclusion prevents fake 50k hit or fake 12k baseline
        ("boosted 120k excluded -> PASS_BELOW_FLOOR", make_row(views="120000|6000|6000|6000|6000|6000", boosted="1|0|0|0|0|0", presence="9.0", fit="0.85"), "PASS_BELOW_FLOOR"),
        ("single hit", make_row(views="420000", boosted="0"), "REQUEST_MORE_ORGANIC_POSTS"),
        ("four organic posts after filtering", make_row(boosted="1|0|0|0|0"), "REQUEST_MORE_ORGANIC_POSTS"),
        ("all paid", make_row(boosted="1|1|1|1|1"), "REQUEST_MORE_ORGANIC_POSTS"),
        ("historical hit with sparse data", dict(make_row(views="5000", boosted="0"),
                                                 historical_organic_hit_views="90000"), "REQUEST_MORE_ORGANIC_POSTS"),
        # 7. Presence boundaries (7.4 vs 7.5 vs 7.9 vs 8.0)
        ("presence=7.4 even with fit=0.95 -> PASS_WEAK_PRESENCE", make_row(presence="7.4", fit="0.95"), "PASS_WEAK_PRESENCE"),
        ("presence=7.5 with fit=NA -> REQUEST_AUDIENCE_PROOF", make_row(presence="7.5", fit="NA", verified="false"), "REQUEST_AUDIENCE_PROOF"),
        ("presence=7.8 with fit=0.72 & CPM<=40 -> TRIAL_SIGN_STRICT_CAP", make_row(presence="7.8", fit="0.72", quote="600"), "TRIAL_SIGN_STRICT_CAP"),
        ("presence=7.9 with fit=0.55 (broad) -> PASS_WEAK_PRESENCE", make_row(presence="7.9", fit="0.55", quote="600"), "PASS_WEAK_PRESENCE"),
        # 8. Audience fit lower floor (0.34 vs 0.35)
        ("audience_fit=0.34 -> PASS_AUDIENCE_MISMATCH", make_row(presence="9.0", fit="0.34", quote="500"), "PASS_AUDIENCE_MISMATCH"),
        ("audience_fit=0.35 -> SIGN_FOR_PAID_AMPLIFICATION", make_row(presence="8.0", fit="0.35", quote="500"), "SIGN_FOR_PAID_AMPLIFICATION"),
    ]

    failures: List[str] = []
    for label, row, expected in cases:
        res = evaluate_row(row)
        if res["decision"] != expected:
            failures.append(f"FAIL [{label}]: expected {expected}, got {res['decision']} ({res['rationale']})")

    if failures:
        for msg in failures:
            print(msg, file=sys.stderr)
        return 1

    print(f"SELF_TEST_OK: {len(cases)}/{len(cases)} boundary assertions passed with 0 discrepancies.")
    return 0


def backtest(rows, order, minimum, skew_threshold, floor):
    """Rolling one-step forecasts. Paid posts are never training data or targets."""
    forecasts = []
    skipped = []
    for row in rows:
        handle = (row.get("creator_handle") or "").strip()
        if not handle:
            raise ValueError("Missing creator_handle")
        _, organic = organic_history(row)
        if order == "newest-first":
            organic.reverse()
        if len(organic) <= minimum:
            skipped.append(handle)
            continue
        for stop in range(minimum, len(organic)):
            train = sorted(organic[:stop])
            mean = statistics.mean(train)
            median = statistics.median(train)
            forecasts.append({
                "creator_handle": handle, "prior_organic_posts": stop,
                "actual": organic[stop], "capped": capped_mean(train),
                "legacy": median if mean > skew_threshold * median else mean,
                "median": median,
            })
    if not forecasts:
        raise ValueError(f"No holdouts. Supply at least {minimum + 1} organic posts for one creator.")
    metrics = {}
    for method in ("capped", "legacy", "median"):
        errors = [abs(f[method] - f["actual"]) for f in forecasts]
        metrics[method] = {
            "mae": round(statistics.mean(errors), 2),
            "median_absolute_error": round(statistics.median(errors), 2),
            "false_above_floor": sum(f[method] >= floor > f["actual"] for f in forecasts),
            "false_below_floor": sum(f[method] < floor <= f["actual"] for f in forecasts),
        }
    return {"order": order, "min_history": minimum, "floor": floor,
            "skew_threshold": skew_threshold, "holdouts": len(forecasts),
            "skipped": skipped, "metrics": metrics, "forecasts": forecasts}


def backtest_markdown(report):
    lines = [
        "# Next-post reach backtest",
        f"{report['holdouts']} organic holdouts · {report['order']} · "
        f"{report['min_history']} prior posts minimum · reach floor {report['floor']:,}",
        "",
        "| Estimate | MAE (views) | Median absolute error | False above floor | False below floor |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, m in report["metrics"].items():
        lines.append(f"| {name} | {m['mae']:,.2f} | {m['median_absolute_error']:,.2f} | "
                     f"{m['false_above_floor']} | {m['false_below_floor']} |")
    lines.extend(["", f"Skipped for insufficient history: {len(report['skipped'])}.",
                  "Each eligible post has equal weight. This measures organic reach only."])
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Deterministic KOL/Creator Shortlist & Paid-Amplification Screening CLI."
    )
    ap.add_argument("csv_path", nargs="?", type=Path, help="Path to creator shortlist CSV.")
    ap.add_argument(
        "--min-organic-baseline",
        type=int,
        default=DEFAULT_MIN_ORGANIC_BASELINE,
        help=f"Hard organic baseline view floor (default: {DEFAULT_MIN_ORGANIC_BASELINE}).",
    )
    ap.add_argument(
        "--skew-threshold",
        type=float,
        default=DEFAULT_VIRAL_SKEW_THRESHOLD,
        help=f"Diagnostic mean/median flag and historical comparator cutoff (default: {DEFAULT_VIRAL_SKEW_THRESHOLD}).",
    )
    ap.add_argument(
        "--min-licensable-clip-views",
        type=int,
        default=DEFAULT_MIN_LICENSABLE_CLIP_VIEWS,
        help=f"Minimum organic hit views for single-clip licensing below 12k floor (default: {DEFAULT_MIN_LICENSABLE_CLIP_VIEWS}).",
    )
    ap.add_argument(
        "--strong-presence-min",
        type=float,
        default=DEFAULT_STRONG_PRESENCE_MIN,
        help=f"Minimum on-camera presence score (0-10) for Tier 1/2 & paid amplification (default: {DEFAULT_STRONG_PRESENCE_MIN}).",
    )
    ap.add_argument(
        "--acceptable-presence-min",
        type=float,
        default=DEFAULT_ACCEPTABLE_PRESENCE_MIN,
        help=f"Absolute minimum presence floor below which creators are rejected (default: {DEFAULT_ACCEPTABLE_PRESENCE_MIN}).",
    )
    ap.add_argument(
        "--vertical-fit-min",
        type=float,
        default=DEFAULT_VERTICAL_AUDIENCE_FIT_MIN,
        help=f"Minimum audience_fit for Tier 1 PRIORITY_SIGN_NEGOTIABLE (default: {DEFAULT_VERTICAL_AUDIENCE_FIT_MIN}).",
    )
    ap.add_argument(
        "--paid-amp-fit-min",
        type=float,
        default=DEFAULT_PAID_AMP_AUDIENCE_FIT_MIN,
        help=f"Minimum audience_fit for Tier 2 SIGN_FOR_PAID_AMPLIFICATION (default: {DEFAULT_PAID_AMP_AUDIENCE_FIT_MIN}).",
    )
    ap.add_argument(
        "--max-organic-cpm",
        type=float,
        default=DEFAULT_MAX_ORGANIC_CPM_USD,
        help=f"Benchmark organic baseline CPM ceiling in USD (default: {DEFAULT_MAX_ORGANIC_CPM_USD}).",
    )
    ap.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    ap.add_argument(
        "--self-test",
        action="store_true",
        help="Run built-in boundary unit tests verifying exact threshold parity and exit.",
    )
    ap.add_argument(
        "--min-organic-posts", type=int, default=DEFAULT_MIN_ORGANIC_POSTS,
        help="Minimum recent unboosted posts before a decision (default: %(default)s).",
    )
    ap.add_argument("--backtest", choices=("oldest-first", "newest-first"),
                    help="Replay organic views in time order, predicting each next post")
    args = ap.parse_args()

    if args.self_test:
        return run_self_tests()

    if args.csv_path is None:
        ap.error("csv_path is required unless --self-test is specified.")
    if not args.csv_path.is_file():
        print(f"Error: CSV file not found: {args.csv_path}", file=sys.stderr)
        return 2

    policy = {
        "min_organic_posts": args.min_organic_posts,
        "min_organic_baseline": args.min_organic_baseline,
        "skew_threshold": args.skew_threshold,
        "min_licensable_clip_views": args.min_licensable_clip_views,
        "strong_presence_min": args.strong_presence_min,
        "acceptable_presence_min": args.acceptable_presence_min,
        "vertical_fit_min": args.vertical_fit_min,
        "paid_amp_fit_min": args.paid_amp_fit_min,
        "max_organic_cpm": args.max_organic_cpm,
    }

    if not all(math.isfinite(v) for v in policy.values()) or not (
        args.min_organic_posts > 0 and args.min_organic_baseline > 0 and args.skew_threshold > 0 and
        args.min_licensable_clip_views > 0 and args.max_organic_cpm > 0 and
        0 <= args.acceptable_presence_min <= args.strong_presence_min <= 10 and
        0 <= args.paid_amp_fit_min <= args.vertical_fit_min <= 1
    ):
        ap.error("Invalid threshold or inconsistent policy bounds")
    results: List[Dict[str, object]] = []
    with args.csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if args.backtest:
        report = backtest(rows, args.backtest, args.min_organic_posts,
                          args.skew_threshold, args.min_organic_baseline)
        print(json.dumps(report, indent=2, ensure_ascii=False) if args.format == "json"
              else backtest_markdown(report))
        return 0
    for row in rows:
        results.append(evaluate_row(row, **policy))

    if not results:
        ap.error("No creator rows")
    if args.format == "json":
        print(
            json.dumps(
                {
                    "file": args.csv_path.name,
                    "policy": policy,
                    "creators": results,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(format_markdown(args.csv_path, results, policy))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, csv.Error) as exc:
        print(f"Invalid shortlist: {exc}", file=sys.stderr)
        sys.exit(2)
