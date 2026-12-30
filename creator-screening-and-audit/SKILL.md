---
name: creator-screening-and-audit
description: Screen creator shortlists using organic reach, audience fit and budget, flag fragile decisions, replay historical reach estimates and review scripts or rough cuts.
---

# Creator screening and rough-cut review

> 先剔除加热帖，限制单条爆款对典型播放量的影响，再结合镜头表现、受众和预算筛选。删去一条记录就可能跨过关键门槛时，转人工复核。审片时记录观众第一次看到问题、操作和结果的时间。
>
> All prices, views and cutoffs below are synthetic examples. Use anonymous IDs. Override the defaults to match the brief. A recommendation requires human review and does not predict performance.

## Agent Execution Spec

### 1. Input Contract
- **Mode A — Creator Shortlist Screening (`csv_path`)**:
  CSV with columns:
  - `creator_handle`, `platform`, `niche`, `quote_usd`
  - `presence_score` (`0.0`–`10.0` rubric: Hook Energy & Eye Contact `0–4` + Natural Pacing vs. Stiff Script-Reading `0–3` + On-Screen Demo Clarity `0–3`)
  - `audience_fit` (`0.00`–`1.00`, or `NA` when backend demographics screenshot is unverified)
  - `audience_verified` (`true` | `false`)
  - `recent_views_pipe` (pipe-delimited recent post views, e.g. `42000|39500|...`)
  - `boosted_flags_pipe` (`0` = organic post, `1` = paid boost / Spark / heated post)
- **Mode B — 3-Anchor Script & Rough-Cut Audit**:
  Draft creator script or timestamped rough-cut log audited against 3 mandatory retention & paid-amplification anchors:
  1. **`First 5s Pain/Result Visual Hook`** (`<= 00:05` short-form `<= 60s` / `<= 00:15` mid-form `> 60s` — strong on-camera presence + visual contrast problem/result on screen; zero throat-clearing desk monologue)
  2. **`First Real Product Action`** (`<= 00:10` short-form / `<= 00:25` mid-form — live cursor, tap, or real workflow interaction; never static landing-page or store-listing talk)
  3. **`Promise-to-Proof Payoff`** (`<= 00:18` short-form / `<= 00:45` mid-form — visible before/after output fulfilling the 5s hook, plus separating creator re-signing from single-clip paid ad licensing)

### 2. Example decision rules
Run the zero-dependency CLI evaluator first — never compute averages or tiers mentally:
```bash
python3 skills/creator-screening-and-audit/scripts/evaluate_creators.py \
  <path/to/creator_shortlist.csv> \
  --format markdown
```

#### Check the sample first

Count recent organic posts after excluding paid posts. The default minimum is **5**. Set `--min-organic-posts N` to a positive integer appropriate for the brief. This is a configurable example, not a statistical guarantee.

If the count falls short, return `REQUEST_MORE_ORGANIC_POSTS` and state how many are missing. Treat reach and CPM as provisional. Defer the decision matrix, including clip licensing, until enough posts are available. A historical hit does not add to the recent sample.

#### Estimate repeatable reach

1. Match every view count to one binary paid flag. Exclude paid posts before computing any organic statistic. Keep comparable platforms, formats and observation windows together.
2. Sort the organic counts. Replace **one** maximum with the second-highest value for the mean only. Retain the original maximum for clip review. This one-sided winsorized mean limits one exceptional hit. It can underestimate rising accounts and cannot remove several spikes.
3. The mean/median skew flag is diagnostic. Changing `--skew-threshold` affects this flag and the historical comparator. It no longer switches the live estimator. For four posts at 10,000 views and a fifth at either 85,000 or 85,001, the estimate stays at 10,000.
4. Compare `quote_usd × 1000 / organic_baseline` to the configured CPM cap. Read `floor_margin_views` for distance from the minimum reach. Zero reach has no meaningful CPM.

#### Check decision stability

The report gives the lowest and highest baseline after removing any one organic observation. This measures sensitivity to this specific sample. It is not a forecast interval. The minimum sample check applies to the full history before this diagnostic. With sufficient data, `sensitivity_fee_range_usd` translates the range into fee ceilings at the configured CPM, rounded down to cents. For example, 11,250–12,750 views at $38 CPM gives $427.50–$484.50. Keep any unstable deal on hold even if the quote fits.

If this range crosses the reach floor, or crosses the CPM cap for a strict-budget decision, return **`REVIEW_UNSTABLE`**. Request more comparable data. A premium candidate can negotiate above the cap and only receives a warning for CPM sensitivity. Use the final `decision` for actions. The JSON field `provisional_decision` explains the route before sensitivity checks.

#### Replay history when ordered data are available

Run from the repository root. Specify the true order of the paired columns. Skip replay if order is unknown. Use a fixed policy and comparable measurement windows.

```sh
python3 skills/creator-screening-and-audit/scripts/evaluate_creators.py \
  skills/creator-screening-and-audit/examples/creator_shortlist.csv \
  --backtest oldest-first --format json
```

For each creator, predict each next organic post using only earlier organic counts, starting after the minimum sample. Use `newest-first` for reversed data. The minimal backtest CSV needs only `creator_handle`, `recent_views_pipe` and `boosted_flags_pipe`. Rows without holdouts appear in `skipped`.

Compare mean and median absolute errors in views, plus counts of wrong calls on each side of the floor. Each holdout receives equal weight. The original mean/median switch and the plain median are included for comparison. Do not infer conversion, revenue, licensing value or incremental lift from reach. Use a fresh period for evaluation after tuning thresholds.

#### Provisional decision matrix with default thresholds

| Priority Order | `organic_baseline` | `presence_score` (`0–10`) | `audience_fit` (`0–1` or `NA`) | Additional Condition | Exact Emitted Decision Tag | Operational Action |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **1a** | `< 12,000` | `>= 8.0` | Any | `max_organic_views >= 50,000` | `LICENSE_SINGLE_CLIP_ONLY` | Baseline fails `12,000` floor, so do **not** pay full custom post quote; review the hit for brand fit, permissions and licensing cost separately. |
| **1b** | `< 12,000` | Any | Any | `max_organic_views < 50,000` OR `presence_score < 8.0` | `PASS_BELOW_FLOOR` | Reject: fails hard `12,000` organic volume floor without a licensable high-presence hit clip. |
| **2** | `>= 12,000` | `< 7.5` | Any (even `>= 0.70`) | — | `PASS_WEAK_PRESENCE` | Reject or require re-audition: the performance needs a second review. |
| **3** | `>= 12,000` | `>= 7.5` | `NA` or `audience_verified = false` | — | `REQUEST_AUDIENCE_PROOF` | Hold contract signature until first-party backend audience demographics screenshot is verified. |
| **4** | `>= 12,000` | `>= 7.5` | `< 0.35` (verified) | — | `PASS_AUDIENCE_MISMATCH` | Reject: audience overlap `< 0.35` is too off-target even for broad paid amplification. |
| **5 (Tier 1)** | `>= 12,000` | `>= 8.0` | `>= 0.70` (verified) | Any CPM (`> $40.00` flags negotiable) | `PRIORITY_SIGN_NEGOTIABLE` | **Core Priority Sign (核心优先签约，价格可谈 / 长期复投)**: vertical audience + top on-camera presence. Above `$40.00` organic CPM is **negotiable** (counter-anchor or bundle whitelisting rights), never auto-rejected. |
| **6a (Tier 2)** | `>= 12,000` | `>= 8.0` | `0.35 <= fit < 0.70` (verified) | `organic_cpm <= $40.00` | `SIGN_FOR_PAID_AMPLIFICATION` | **Sign for Paid Amplification (可签约并靠后期投流定向放大)**: broader audience (`0.35–0.69`, e.g. `0.65`) is acceptable for a limited test under the example budget. |
| **6b (Tier 2)** | `>= 12,000` | `>= 8.0` | `0.35 <= fit < 0.70` (verified) | `organic_cpm > $40.00` | `PASS_OVER_CPM_BUDGET` | Hold/Pass unless quote drops to `<= $40.00` organic CPM cap so budget remains for post-publish paid amplification. |
| **7a** | `>= 12,000` | `7.5 <= score < 8.0` | `>= 0.70` (verified) | `organic_cpm <= $40.00` | `TRIAL_SIGN_STRICT_CAP` | Single-video organic test at strict `<= $40.00` CPM cap; unlock paid amplification budget only if live 5s hook retention clears. |
| **7b** | `>= 12,000` | `7.5 <= score < 8.0` | `>= 0.70` (verified) | `organic_cpm > $40.00` | `PASS_OVER_CPM_BUDGET` | Reject/counter-offer: `< 8.0` presence does not qualify for Tier 1 premium fee flexibility. |
| **7c** | `>= 12,000` | `7.5 <= score < 8.0` | `0.35 <= fit < 0.70` (verified) | — | `PASS_WEAK_PRESENCE` | Reject: broad audience (`< 0.70`) relies on paid amplification, which strictly requires `presence_score >= 8.0`. |

### 3. Apply the review

Use the configured thresholds in the CLI report. For a short history, a sensitive decision or missing audience proof, say what evidence would change the verdict. A clip-only decision invites separate review of the actual creative and its rights. All recommendations require a human decision.

### 4. Output Schema
```markdown
## 1. Creator Shortlist Verdict Table
<Embed exact Markdown table from evaluate_creators.py>

## 2. Deal, Negotiation & Paid-Amplification Directives
- **`creator ID` (`<DECISION_TAG>`)**: `[OBSERVED FACT]` <Boosted Excluded, Organic Mean/Median, Skew Ratio, Organic Baseline, Presence Score, Audience Fit, Organic CPM> -> **Concrete Action** (Sign + paid-amp plan, Tier 1 fee/whitelisting negotiation anchor, single-clip licensing offer, or audience proof request).

## 3. 3-Anchor Script / Rough-Cut Audit (When Script/Video Provided)
| Anchor | Short / Mid Target | Observed Timestamp | Status | Frame-Level Rewrite / Cut |
| :--- | :---: | :---: | :---: | :--- |
| First 5s Pain/Result Visual Hook | `<= 00:05` / `<= 00:15` | `<MM:SS>` | `PASS/FAIL` | `<exact hook & on-camera visual cut>` |
| First Real Product Action | `<= 00:10` / `<= 00:25` | `<MM:SS>` | `PASS/FAIL` | `<exact live UI interaction>` |
| Promise-to-Proof Payoff | `<= 00:18` / `<= 00:45` | `<MM:SS>` | `PASS/FAIL` | `<exact before/after result + paid-amp clip verdict>` |
```

### 5. Reference Examples & Self-Test Verification
- 8-creator de-branded shortlist covering every tier & boundary (`0.65` Tier 2 paid-amp, Tier 1 within/above CPM, viral outlier single-clip license, weak presence reject, boosted `< 12k` reject, unverified audience hold, over-budget Tier 2): [creator_shortlist.csv](examples/creator_shortlist.csv)
- 18-second edit review: [script_cut_review_case.md](examples/script_cut_review_case.md)
- Run CLI screening & built-in boundary self-tests:
  ```bash
  python3 skills/creator-screening-and-audit/scripts/evaluate_creators.py --self-test
  python3 -m unittest discover -s skills/creator-screening-and-audit/tests
  python3 skills/creator-screening-and-audit/scripts/evaluate_creators.py \
    skills/creator-screening-and-audit/examples/creator_shortlist.csv
  ```
