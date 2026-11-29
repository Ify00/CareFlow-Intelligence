# CareFlow Intelligence — CareFlow V2 UX, Typography & WCAG 2.2 AA Specification

## 1. Design Philosophy

CareFlow Intelligence V2 refines the clinical decision-support interface for executive legibility at standard laptop/desktop zoom (`1366×768`, `1440×900`, `1920×1080`) and mobile widths (`390px`), replacing faint blue-grey text with darker, AAA/AA-verified typography and enlarged readable font sizes while preserving all six modules and analytical calculations.

---

## 2. CareFlow V2 WCAG 2.2 AA Verified Colour System (`application/ui_components.py`)

| Token | Hex | Contrast on `#FFFFFF` | Contrast on `#F5F8FA` | Usage |
| :--- | :---: | :---: | :---: | :--- |
| **Brand Primary** | `#153B5B` | `11.61:1` (AAA) | `10.89:1` (AAA) | Page & section headings, active nav, KPI values, primary chart series |
| **Brand Teal (Graphic / Text)** | `#087E83` / `#076B70` | `4.86:1` / `6.28:1` (AA+) | `4.56:1` / `5.88:1` (AA+) | Teal kickers, line icons, secondary chart series |
| **V2 Primary Text** | `#172B3A` | `14.55:1` (AAA) | `13.64:1` (AAA) | Body copy, form labels, nav labels, legends, table values |
| **V2 Secondary Text** | `#405568` | `7.73:1` (AAA) | `7.25:1` (AAA) | Subtitles, KPI labels, chart ticks, captions, notice bodies |
| **V2 Supporting Text** | `#526579` | `6.01:1` (AA+) | `5.63:1` (AA+) | Metadata footnotes, units, comparison subtext |
| **V2 Muted Text** | `#5B6875` | `5.70:1` (AA+) | `5.35:1` (AA+) | Subtle secondary hints |
| **Positive Text (on `#EAF6F0`)** | `#126E4B` | `6.25:1` (AA+) | `5.86:1` (AA+) | Favourable changes (paired with `▲`/`▼` directional glyph) |
| **Negative Text (on `#FDEFEF`)** | `#A33B39` | `6.48:1` (AA+) | `6.07:1` (AA+) | Unfavourable changes & pressure thresholds |
| **Warning Text (on `#FBF4E6`)** | `#8A560F` | `6.14:1` (AA+) | `5.76:1` (AA+) | Cautionary notices & outer-tail alerts |
| **Page / Card Surface** | `#F5F8FA` / `#FFFFFF` | — | — | Calm clinical light canvas & crisp bordered cards (`#D4DFE6`) |

---

## 3. CareFlow V2 Typography Scale

| Element | Implemented Size | Weight & Colour |
| :--- | :---: | :--- |
| Main page heading (`.cf-page-title`) | `29px` (`1.8125rem`) | `600`, `#153B5B` |
| Section headings (`.cf-section-title`) | `20px` (`1.25rem`) | `600`, `#153B5B` |
| Card headings (`.cf-insight-finding`) | `17px` (`1.0625rem`) | `600`, `#153B5B` |
| Body & explanatory text | `15px` (`0.9375rem`) | `400`, `#172B3A` / `#405568` |
| Sidebar navigation items | `15px` (`0.9375rem`) | `500`, `min-height: 44px` |
| Form labels & filter controls | `14.4px` (`0.9rem`) | `500`, `#172B3A` |
| KPI values (`.cf-kpi-val`) | `30px` (`1.875rem`) | `600`, `#153B5B`, `tabular-nums` |
| KPI labels (`.cf-kpi-label`) | `14px` (`0.875rem`) | `600`, `#405568` |
| Chart axis labels & legends | `13–13.5px` | `#172B3A` / `#405568`, bottom legend (`b=114px`) |
| Footnotes, captions & metadata | `13–13.5px` | `#405568` / `#526579` |
