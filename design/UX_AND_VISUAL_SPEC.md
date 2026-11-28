# CareFlow Intelligence — UX & Visual Design Specification

## 1. Design Philosophy

CareFlow Intelligence is designed as a **Clinical Decision-Intelligence Platform** — prioritizing high information density without visual clutter, instant scannability for health system executives, and strict analytical transparency (explicit units, polarity cues, baselines, and epidemiological caveats).

---

## 2. Color System & Semantic Tokens

| Role | Token / Hex | Usage |
| :--- | :--- | :--- |
| **Deep Slate Navy** | `#0F172A` | Hero gradient anchor, primary typography, high-contrast hover tooltips |
| **Deep Clinical Teal** | `#134E4A` | Hero gradient endpoint |
| **Medical Teal (Primary)** | `#0D9488` | Active tabs, KPI top accents, primary focus series (e.g., United Kingdom) |
| **Canvas Surface** | `#F8FAFC` | Application background (`config.toml` `backgroundColor`) |
| **Card Surface** | `#FFFFFF` | KPI cards, insight cards, sidebar, chart backgrounds |
| **Muted Slate Border / Text** | `#E2E8F0` / `#64748B` | Card hairlines, uppercase KPI labels, axis annotations |
| **Favorable Delta (Emerald)** | `#059669` | Improvements in KPIs & What-If simulation gains |
| **Alert / Strain (Crimson)** | `#E11D48` / `#DC2626` | Acute pandemic shading, unfavorable deltas, `85% ICU` threshold, high-strain callouts |
| **Caution / Recovery (Amber)** | `#D97706` | Recovery phase shading, `76% ED` benchmark line, structural-shift alerts |
| **Secondary Peer (Royal Blue)** | `#1D4ED8` | Peer cohort benchmark lines and workforce callout accents |

### Categorical Chart Palette (10-Color Accessible Sequence)
`#0D9488`, `#1D4ED8`, `#E11D48`, `#D97706`, `#7C3AED`, `#059669`, `#0284C7`, `#DB2777`, `#475569`, `#65A30D`

### Sequential / Diverging Scales
- **Higher-is-Better metrics** (e.g., `ed_4hr_pct`, `beds_per_1000`): `Tealgrn`
- **Lower-is-Better / Strain metrics** (e.g., `strain_index`, `elective_wait_weeks`, `burnout_index`): `YlOrRd`
- **Neutral economic / recruitment metrics** (e.g., `health_spend_per_capita_usd`): `Blues`
- **Correlation Heatmap (`-1` to `+1`)**: `RdBu_r`

---

## 3. Typography & Hierarchy

- **Font Family**: Clean sans-serif stack (`Inter`, `Segoe UI`, system sans-serif).
- **Hero Title**: `1.75rem`, weight `700`, tight tracking (`-0.02em`), white on dark navy-teal gradient.
- **KPI Metric Label**: `0.73rem`, weight `600`, uppercase, `+0.04em` letter-spacing, `#64748B`.
- **KPI Value**: `1.48rem`, weight `700`, `#0F172A`, `white-space: nowrap` to guarantee numbers never wrap mid-digit.
- **KPI Delta**: `0.76rem`, weight `600`, semantically colored by metric polarity (`higher_is_better`).
- **Plotly Titles**: `14px` left-aligned at `y=0.98`, separated from horizontal top legends (`y=1.01`) via `t=98px` top margin.

---

## 4. Responsive Layout Rules

Validated across both full desktop (`1440px` max container) and narrow split-pane viewports (`735px`):
- **KPI Grid (`.cf-kpi-grid`)**: CSS Grid `repeat(auto-fit, minmax(158px, 1fr))` with `0.75rem` gap. Renders 6-up on wide screens, 4+2 or 3×2 on narrow screens, with equalized card heights and zero mid-word label wrapping.
- **Insight Grid (`.cf-insight-grid`)**: CSS Grid `repeat(auto-fit, minmax(225px, 1fr))` with color-coded `4px` left status stripes (`alert`, `positive`, `warn`, `info`).
- **Charts**: Full-width responsive containers (`width="stretch"` in Streamlit 1.50+), top-left horizontal legends to eliminate x-axis tick collisions, concise pandemic band annotations (`Pre`, `Acute`, `Recov.`, `Post`), and two-line wrapped polar labels on the 6-dimension radar chart.

---

## 5. UX Guardrails & Transparency Patterns

1. **Synthetic Disclaimer Banner**: Persistent subtle slate banner directly beneath the hero reminding viewers of synthetic scaling, crude vs. age-adjusted rates, and single-country WHO regions.
2. **Empty-Filter Safety**: If a user's sidebar combination yields zero rows, the app surfaces a friendly `st.warning` and halts gracefully instead of raising empty-frame errors.
3. **Interactive Discovery**: Every Plotly chart includes dark high-contrast hover cards (`#0F172A` background, white text) with contextual metadata (`who_region`, `income_group`, `healthcare_model`).
