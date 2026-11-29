# CareFlow Intelligence — UX & Visual Design Specification

## 1. Design Philosophy

CareFlow Intelligence maintains a **Clinical Decision-Intelligence Aesthetic** focused on analytical clarity, honest methodological transparency, and executive scannability—preserving the six-tab layout, Slate Navy / Medical Teal palette, and responsive grid cards without decorative clutter.

---

## 2. Color System & Semantic Tokens

| Role | Hex Token | Usage |
| :--- | :--- | :--- |
| **Deep Slate Navy** | `#0F172A` | Hero gradient anchor, primary text, dark high-contrast hover cards |
| **Deep Clinical Teal** | `#134E4A` | Hero gradient endpoint, SDG 12 notice typography |
| **Medical Teal (Primary)** | `#0D9488` | Active tabs, KPI top accent border, primary focus country line, SDG 12 pill |
| **SDG 12 Tint Surface** | `#F0FDFA` / `#99F6E4` | SDG 12 operational resource-efficiency alignment notice box |
| **Canvas & Card Surfaces** | `#F8FAFC` / `#FFFFFF` | Light page canvas (`config.toml`) and elevated KPI/insight/chart cards |
| **Favorable Delta (Emerald)** | `#059669` | Positive performance deltas and favourable scenario shifts |
| **Alert / Pressure (Crimson)** | `#E11D48` / `#DC2626` | Acute pandemic shading, unfavourable deltas, `85% ICU` line, extrapolation warnings |
| **Caution / Recovery (Amber)** | `#D97706` | Recovery phase shading, `76% ED` benchmark line, outer-tail scenario notices |
| **Peer Benchmark (Royal Blue)** | `#1D4ED8` | Peer cohort comparison lines and workforce callout stripes |

---

## 3. Responsive Layout & Chart Standards

- **KPI Grid (`.cf-kpi-grid`)**: CSS Grid `repeat(auto-fit, minmax(158px, 1fr))` with `white-space: nowrap` values and equal card heights across desktop (`1440px`) and narrow split-pane (`735px`) viewports.
- **Insight Grid (`.cf-insight-grid`)**: CSS Grid `repeat(auto-fit, minmax(225px, 1fr))` with `4px` semantic left borders.
- **Plotly Standards**: `width="stretch"`, `t=98px` top margins separating left-aligned titles (`y=0.98`) from top horizontal legends (`y=1.01`), concise non-overlapping phase band labels (`Pre`, `Acute`, `Recov.`, `Post`), explicit axis units, and contextual hover tooltips.
- **5-Pillar Polar Radar**: Generous horizontal margins (`l=72, r=72`) with wrapped two-line dimension titles so labels never clip.

---

## 4. Analytical Transparency & UX Guardrails

1. **Dual Banner Clarity**: Historical/synthetic dataset notice (stating latest period **2024 Q4**, simulated regions, aggregation caveats, and crude vs. age-adjusted rates) paired with the explicit **SDG 12 Operational Resource Efficiency** scope box.
2. **Physical Constraints & Extrapolation Alerts**: Simulator sliders enforce non-negative physical limits and `0–100%` percentage bounds; out-of-range inputs trigger red extrapolation alerts and a full input-vs-training-range diagnostic table.
3. **Graceful Empty-Filter Handling**: Empty cohort/date selections display clear `st.warning` / `st.info` messages (including when a selected quarter window contains no annual Q4 workforce survey).
4. **Honest Export Labelling**: Distinguishes **Curated Performance Data Export (17 selected fields)** from **Full Merged Performance Dataset Export (all 35 fields)**.
