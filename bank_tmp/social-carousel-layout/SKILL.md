---
name: social-carousel-layout
description: Check social carousel and poster JSON specs for missing translations, overlapping text boxes, low contrast, small type, platform overlays and estimated text overflow before export.
---

# Social Carousel & Poster Layout Linter

> **干什么的**：对 `1:1`、`4:5`、`9:16` 社媒多图（Carousel）与功能发布海报的 JSON 排版规范做确定性几何、可读性与多语言完整性校验——强制根级 `"locales"` 非空声明与每个文本元素 **100% 语种非空覆盖**（漏翻、删空或未翻译原样粘贴直接 `BLOCKED` 并以退出码 `1` 拦截），同时精确计算 WCAG 2.1 十六进制对比度、手机信息流 `375px` 真实渲染字号、竖版 UI 遮挡安全区、单页单变量（Single-Delta）认知预算、文本框重叠及多语言换行高度溢出。
> **适用落地场景与交付物**：适用于多语言产品发布轮播图、小红书 / Instagram / LinkedIn / Reels / Shorts / TikTok 图文与竖版海报排产前质检；交付逐变体逐页的 `EXPORT_READY` / `BLOCKED` 校验矩阵与像素级修复坐标。

## Agent Execution Spec

### 1. Input Contract
- **`spec_json_path`** *(required)*: Path to a JSON carousel specification declaring:
  - `product` *(string)* and `campaign` *(string)*
  - `locales` *(required non-empty array of unique locale strings, e.g. `["en", "de", "ja"]`)*
  - `variants` *(non-empty array of `1:1` = `1080x1080`, `4:5` = `1080x1350`, or `9:16` = `1080x1920` canvases)*, where each slide defines `slide_index`, `background_hex`, `visual_deltas`, `focal_elements`, and non-empty `elements[]` (`id`, `role` in `headline|body|badge`, `font_px`, `font_weight`, `line_height`, `max_lines`, `fg_hex`, `bg_hex`, `box: {x, y, width, height}`, `copy_by_locale`, and optional `"allow_identical_i18n": true` for universal brand/version strings).

### 2. Step-by-Step Workflow & Exact Invariants (`0.00` Doc-Code Drift)
1. **Run Deterministic Layout, Contrast & i18n Linter**
   Never eyeball contrast ratios, mobile font sizes, or locale completeness manually. Execute:
   ```bash
   python3 skills/social-carousel-layout/scripts/lint_carousel_spec.py \
     <path/to/carousel_spec.json> \
     --mobile-viewport-px 375 \
     --require-locales en,de,ja \
     --format markdown
   ```
2. **Audit All 7 Checks (`FAIL` -> `BLOCKED` + Exit Code `1`)**
   - **`LOCALE_COMPLETENESS & DUPLICATE_GUARD`**:
     - Root `"locales"` must be a non-empty array of unique non-empty strings (`INVALID_ROOT_LOCALES` on empty/missing/duplicate).
     - When `--require-locales` is passed, every required locale must appear in root `"locales"` (`MISSING_REQUIRED_LOCALE`).
     - Every element on every slide across every variant must provide a non-empty, non-whitespace string in `copy_by_locale` for **100% of declared/required locales** (`MISSING_LOCALE_COPY`).
     - Distinct locales on the same element must not contain identical copy unless `"allow_identical_i18n": true` is explicitly set (`UNTRANSLATED_DUPLICATE_COPY`).
   - **`WCAG_CONTRAST`**: IEC 61966-2-1 relative luminance contrast must be `>= 4.5:1` (`AA`) for normal text, or `>= 3.0:1` for large text (`>= 24.0px` rendered at `375px` viewport, or `>= 18.66px` with `font_weight >= 700`).
   - **`MOBILE_375_FONT_SIZE`**: Scaled size `font_px * (375 / canvas_width)` must satisfy `headline >= 20.0px`, `body >= 13.5px`, `badge >= 11.0px`.
   - **`SAFE_ZONE_MARGINS`**:
     - `1:1` (`1080x1080`): `top >= 72px`, `right >= 64px`, `bottom >= 96px`, `left >= 64px`
     - `4:5` (`1080x1350`): `top >= 80px`, `right >= 64px`, `bottom >= 110px`, `left >= 64px`
     - `9:16` (`1080x1920`): `top >= 220px`, `right >= 132px`, `bottom >= 380px`, `left >= 64px` (clears Reels/Shorts/TikTok top chrome, right engagement rail, and bottom caption drawer)
   - **`TEXT_BOX_OVERLAP`**: Use finite coordinates and positive dimensions. Two text boxes on the same slide may share an edge. Any positive intersection blocks export. Report both IDs and the intersection, reposition or resize one box, then repeat the checks. Inspect the rendered artwork separately for glyphs, images and shadows outside the declared boxes.
   - **`COGNITIVE_LOAD_BUDGET`**: `0 <= visual_deltas <= 1` per slide, `1 <= focal_elements <= 3`, and slide word count `<= 28` in every locale (`WARN` at `24–28`, `FAIL` at `> 28`).
   - **`LOCALE_OVERFLOW`**: CJK-aware glyph width projection across all `copy_by_locale` strings must fit within `max_lines` and `box.height` (`est_lines * font_px * line_height <= box.height`).
3. **Patch & Re-Run Until `EXPORT_READY` (`exit 0`)**
   Supply missing translations, fix offending `font_px`, `box` coordinates, or hex tokens, and re-run `lint_carousel_spec.py` until `0 FAIL`.

### 3. Hard Guardrails
- **NEVER allow missing or blank locale keys to pass silently**: Deleting `"ja"` copy or leaving `"ja": ""` on even one element triggers `MISSING_LOCALE_COPY`, sets verdict to `BLOCKED`, and exits with code `1`.
- **NEVER copy-paste English strings into non-English locale slots to bypass missing-copy checks**: `UNTRANSLATED_DUPLICATE_COPY` blocks identical strings across locales unless `"allow_identical_i18n": true` is explicitly justified (e.g., pure version numbers).
- **NEVER apply desktop CSS font sizes (`16px`–`24px`) to `1080px` canvases**: `20px` on a `1080px` slide shrinks to `6.9px` on a `375px` mobile feed. Enforce `>= 39px` canvas `body` and `>= 58px` canvas `headline`.
- **NEVER copy `4:5` bottom coordinates onto `9:16` vertical stories**: Keep all `9:16` text boxes above `y = 1540` (`1920 - 380`) and left of `x = 948` (`1080 - 132`).

### 4. Output Schema
```markdown
## 1. Layout & Multi-Locale Lint Verdict
- **Overall Status**: `EXPORT_READY` | `EXPORT_WITH_WARNINGS` | `BLOCKED`
- **Variants Audited**: `<e.g. 4:5 (1080x1350), 9:16 (1080x1920)>`
- **Locales Audited (100% Required)**: `<e.g. en, de, ja>`

## 2. Slide-by-Slide Verification Table
<Embed exact Markdown table from lint_carousel_spec.py>

## 3. Exact Pixel / Hex / Locale Copy Fixes
- **[Variant · Slide N · Element ID]** `<violation code>` -> `<exact replacement coordinate, font_px, hex, or localized string>`.
```

### 5. Reference Example & Self-Test Verification
- 5-slide, 2-variant (`4:5` + `9:16` = 10 audited slides), trilingual (`en`, `de`, `ja`) launch spec for **Notes Demo**: [product_launch_carousel.json](examples/product_launch_carousel.json)
- Run built-in adversarial self-tests & reference verification:
  ```bash
  python3 skills/social-carousel-layout/scripts/lint_carousel_spec.py --self-test
  python3 skills/social-carousel-layout/scripts/lint_carousel_spec.py \
    skills/social-carousel-layout/examples/product_launch_carousel.json \
    --require-locales en,de,ja
  ```
