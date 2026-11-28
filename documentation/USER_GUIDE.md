# CareFlow Intelligence — User Guide

## 1. Launching the Application

From the `CareFlow-Intelligence` repository root:

```powershell
pip install -r requirements.txt
python -m streamlit run application/app.py
```

Open `http://localhost:8501` in your browser.

---

## 2. Persistent Sidebar Controls

All six dashboard tabs respond live to the left sidebar filters:

1. **Time Horizon**
   - **Quarter Range Slider**: Narrow the analysis anywhere between `2018 Q1` and `2024 Q4`.
   - **Pandemic Phases**: Include or isolate `Pre-Pandemic`, `Acute Pandemic`, `Recovery`, and `Post-Pandemic` quarters.
2. **Cohort & Geography**
   - **Quick Country Preset**: One-click cohorts including *All 32 Countries*, *UK & High-Income Peers (19)*, *G7 + Nordic Benchmark (11)*, *OECD Members (21)*, *EU Members + UK (11)*, *Low & Middle Income (13)*, *Beveridge Systems (12)*, and *Bismarck Systems (8)*.
   - **Granular Filters**: Refine by WHO Region, World Bank Income Group, Healthcare Financing Model, or individual Countries.
3. **Methodology**
   - **Population-Weighted Averages** toggle: Switch between population-weighted rollups (recommended default) and simple regional means.

---

## 3. Navigating the Six Analytical Tabs

### Tab 1 — 📊 Executive Command
- **Headline KPI Grid (6 cards)**: Shows latest selected quarter values alongside color-coded deltas versus the selected cohort's **Pre-Pandemic (2018 Q1–2020 Q1)** baseline (green = favorable shift, red = unfavorable shift).
- **Live Insight Cards (4 cards)**: Automatically highlight the highest-strain system, most resilient system, post-pandemic elective wait shift, and Q4 workforce burnout hotspot for your active filter set.
- **Global Footprint**: Interactive ISO-3 choropleth map paired with a Top-12 horizontal ranking bar chart; choose any performance, strain, or workforce metric and toggle *Latest Selected Quarter* vs. *Selected Period Average*.
- **Pandemic Phase Trajectory**: Dual side-by-side quarterly line charts with shaded phase bands (`Pre`, `Acute`, `Recov.`, `Post`), grouped by Income Group, Healthcare Model, WHO Region, or Top Countries.

### Tab 2 — 🇬🇧 UK & Global Benchmarking
- Pick any **Focus Country** (defaults to **United Kingdom**) and compare it against *Same Income Group*, *Same Healthcare Model*, *OECD Members*, *EU Members*, or *All Other Selected Countries*.
- Inspect the **6-Dimension Resilience Profile** radar chart, multi-quarter peer overlay, **Pre- vs. Post-Pandemic dumbbell shift chart**, and **Healthcare Financing Model boxplot**.

### Tab 3 — 🏥 Hospital Operations & Strain
- **ICU Occupancy vs. ED 4-Hr Access Quadrant**: Bubble size reflects country population; dashed reference lines mark `85% ICU Strain` and `76% ED Benchmark`.
- **Bed Capacity vs. Elective Wait Backlog**: Bubble size reflects Average Length of Stay with a fitted OLS trendline and Pearson $r$.
- **Regional Sub-System Drill-Down**: Select any country to inspect its constituent health regions (`GBR-R01`–`GBR-R12`, etc.) via a quarter-by-quarter heatmap and sortable scorecard.

### Tab 4 — 👩‍⚕️ Workforce & Burnout
- Tracks annual Q4 staff survey KPIs (`Doctors / 1k`, `Nurses / 1k`, `Vacancy Rate`, `Burnout Index`, `Int'l Recruit %`) from 2018–2024.
- **Workforce-to-Outcome Explorer**: Pair any workforce driver against any hospital outcome at *Country-Year* or *All Regions* granularity with live Pearson $r$, $R^2$, and OLS trendline.
- **Foreign-Trained Doctor Reliance**: Ranks systems by share of physicians trained abroad.

### Tab 5 — 🧬 Disease Burden & Spend
- **Spend vs. Outcomes Frontier**: Compare `Health Spend / Capita (USD)` (with optional log-scale toggle) against access, strain, or mortality indicators.
- **Respiratory Illness Surge**: Tracks the COVID-19 respiratory consultation wave across income groups.
- **Chronic Burden & Correlation Matrix**: Ranks chronic indicators (with inline crude vs. age-adjusted caveats) alongside a full 11×11 Pearson correlation heatmap.

### Tab 6 — 🎛️ What-If Simulator & Data
- **What-If Capacity & Workforce Simulator**: Select any country's 2024 Q4 baseline and adjust six policy sliders (`Δ Beds/1k`, `Δ Doctors/1k`, `Δ Nurses/1k`, `Δ Vacancy Rate`, `Δ Burnout Index`, `Δ Health Spend %`) to inspect projected shifts across ED 4-hr compliance, elective waits, ICU occupancy, and 30-day readmissions (with transparent model $R^2$).
- **Interactive Data Explorer & CSV Export**: Browse filtered Performance, Workforce, Country, or Health System tables, download CSV slices with one click, and expand the embedded `DATA_DICTIONARY.md`.
