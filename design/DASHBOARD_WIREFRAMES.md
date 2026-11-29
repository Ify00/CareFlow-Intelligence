# CareFlow Intelligence — Information Architecture & Wireframes

## 1. Decision-Flow Architecture

```mermaid
flowchart TD
    SB["Persistent Sidebar Controls\n2018 Q1–2024 Q4 · Pandemic Phases · Presets\nWHO / Income / Model / 32 Countries · Weighted Toggle"] --> T1
    T1["Tab 1: Executive Command\n32-Country Map · KPIs · Dynamic Insights"] --> T2["Tab 2: UK & Global Benchmarking\n5-Pillar Radar (ex-Spend) · Weighted vs Unweighted"]
    T2 --> T3["Tab 3: Hospital Operations & Strain\nProject Strain Index · 212 Simulated Regions"]
    T3 --> T4["Tab 4: Workforce & Burnout\nAnnual Q4 Survey · Observational Associations"]
    T4 --> T5["Tab 5: Disease Burden & Spend\nIndependent Spend · Crude vs Age-Adj Definitions"]
    T5 --> T6["Tab 6: What-If Simulator & Data\nBounded Ridge (alpha=1.5) · GroupKFold/Chrono · CSV Exports"]
```

---

## 2. Master Shell Wireframe

```text
+------------------+------------------------------------------------------------------+
| SIDEBAR          | HERO BANNER (Dark Navy -> Deep Teal Gradient)                    |
|                  | 🏥 CareFlow Intelligence — Performance & Operational Efficiency  |
| 1. Time Horizon  | [32 Ref Countries] [212 Sim Regions] [Latest: 2024 Q4] [SDG 12]  |
|  [2018Q1..2024Q4]+------------------------------------------------------------------+
|  [Phases Multi]  | Historical & Synthetic Notice (2024 Q4, Aggregation, Crude/Adj)  |
|                  | SDG 12 Alignment Box (Operational Proxies; No Direct Waste/CO2)  |
| 2. Cohort (32)   +------------------------------------------------------------------+
|  [Preset Select] | [Exec] [UK Bench] [Operations] [Workforce] [Burden] [What-If]    |
|  [WHO/Inc/Model] +------------------------------------------------------------------+
|  [Countries]     |                                                                  |
| 3. Aggregation   |                 ACTIVE TAB ANALYTICAL CANVAS                     |
|  [x] Pop-Wtd Avg |                                                                  |
+------------------+------------------------------------------------------------------+
```

---

## 3. Tab-by-Tab Summary Blueprints

- **Tab 1 — Executive Command**: 6-card KPI grid (vs. Pre-Pandemic) → 4 dynamic insight cards → **32-Country Comparative Healthcare Map** + Top-12 bar → Dual shaded pandemic-phase trajectories.
- **Tab 2 — UK & Global Benchmarking**: Focus country + peer cohort + independent spend/capita context → **5-Pillar Relative Comparison Radar** (spending excluded) + peer trend overlay → Expandable *Weighted vs. Unweighted* table → Pre- vs. Post-Pandemic dumbbell + financing model boxplot.
- **Tab 3 — Hospital Operations & Strain**: Expandable *Project-Defined Operational Strain Index* definition → ICU vs. ED 4-Hr quadrant + Beds vs. Avg Regional Elective Wait scatter → **212 Simulated Regions** heatmap & scorecard (with synthetic geography note).
- **Tab 4 — Workforce & Burnout**: Annual Q4 measurement frequency info banner → 5 Q4 workforce KPI cards → Recalculated Vacancy–Burnout observational association caption (`r = +0.580`) → Burnout & vacancy timelines → Q4 observational scatter + foreign-trained doctor bar.
- **Tab 5 — Disease Burden & Spend**: Independent spend vs. outcomes scatter + quarterly respiratory surge → Chronic burden Top-12 bar with explicit `Crude all-age` vs. `Age-adjusted 20–79` definition box & cancer caveat → 12×12 Q4-matched Pearson correlation heatmap.
- **Tab 6 — What-If Simulator & Data**: Mandatory observational scenario disclaimer → Physically bounded sliders + extrapolation warning banners → 4 scenario estimate KPIs + relative shift bar → Validation transparency table (`Ridge α=1.5`, `GroupKFold R²/RMSE`, `Chronological R²/RMSE`, `Training R²`, negative $R^2$ preserved) + input-vs-training-range table → Data Explorer supporting both **Curated (17-field)** and **Full Merged (35-field)** CSV exports + `DATA_DICTIONARY.md`.
