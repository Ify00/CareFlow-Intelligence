# CareFlow Intelligence — User Guide

## 1. Launching the Application

From the `CareFlow-Intelligence` repository root:

```powershell
pip install -r requirements.txt
python -m streamlit run application/app.py
```

Open `http://localhost:8501` in your browser. The dashboard analyses historical and simulated healthcare records spanning **2018 Q1 to 2024 Q4** (latest available reporting period: **2024 Q4**).

---

## 2. Persistent Sidebar Controls

All six dashboard tabs respond interactively to the left sidebar filters:

1. **Time Horizon**: Select any quarter window between `2018 Q1` and `2024 Q4` and filter by pandemic phases (`Pre-Pandemic`, `Acute Pandemic`, `Recovery`, `Post-Pandemic`).
2. **Cohort & Country Selection**: Choose from 8 quick presets (e.g., *All 32 Dataset Countries*, *UK & High-Income Peers (19)*, *EU Members + UK (11)*, *OECD Members (21)*) or combine WHO Region, Income Group, Healthcare Model, and individual country selectors.
3. **Aggregation Method**: Toggle between **Population-Weighted Regional Average** (weighted by `population_thousands`) and **Unweighted Regional Mean**.
   - *Note:* For `elective_wait_weeks`, weighted rollups represent a **population-weighted average of regional median waiting times** (not a true national patient-level median), and weighted regional rates do not recreate pooled patient-level denominators.

---

## 3. Navigating the Six Analytical Tabs

### Tab 1 — 📊 Executive Command
- **Headline KPI Grid (6 cards)** & **Dynamic Dashboard Insights (4 cards)** calculated directly from the active filtered data, showing the latest selected quarter (and latest Q4 workforce survey) versus the cohort's Pre-Pandemic baseline.
- **32-Country Comparative Healthcare Map**: Visualises the 32 reference countries in this dataset (unshaded nations are outside the dataset) alongside a Top-12 ranking bar chart.
- **Historical Pandemic Phase Trajectory**: Dual quarterly line charts with shaded phase bands (`Pre`, `Acute`, `Recov.`, `Post`).

### Tab 2 — 🇬🇧 UK & Global Benchmarking
- Compare a **Focus Country** (defaults to United Kingdom) against selectable peer cohorts across the **5-Pillar Relative Comparison Profile** (*Emergency & Elective Access*, *Hospital Capacity*, *Clinical Quality*, *Workforce Density*, *Workforce Wellbeing*).
- Healthcare expenditure per capita is displayed independently as a financial context metric and excluded from the radar so higher spend does not automatically inflate a country's comparative score.
- Expand **Weighted vs. Unweighted Aggregation Comparison** to compare both rollup methods side by side.

### Tab 3 — 🏥 Hospital Operations & Strain
- Inspect the **Project-Defined Operational Strain Index (0–100)** (expand the info box for exact weights and limitations — it is a comparative decision-support index, not a clinically validated risk score).
- Analyse ICU occupancy vs. ED 4-hr compliance, bed capacity vs. average regional elective waits, and drill into **212 simulated regional health systems** (fictional sub-national identifiers, not real administrative regions).

### Tab 4 — 👩‍⚕️ Workforce & Burnout
- Tracks **annual Q4 staff survey** indicators (`2018–2024 Q4`; 1 survey per year, not quarterly).
- Displays the recalculated **Vacancy Rate vs. Burnout Index observational association** (`r = +0.580` across all 1,484 Q4 records — labelled as an association, not causal proof), cross-indicator Q4 scatter plots, and foreign-trained doctor shares.

### Tab 5 — 🧬 Disease Burden & Spend
- Pairs **Healthcare Spend / Capita** (independent financial indicator) against operational outcomes, tracks quarterly respiratory consultations, displays an explicit **measurement definition box** for each chronic disease indicator (`Crude all-age` vs. `Age-adjusted 20–79`, plus cancer screening/diagnosis/age/reporting caveats), and shows an interactive Q4-matched Pearson correlation heatmap.

### Tab 6 — 🎛️ What-If Simulator & Data
- **Bounded What-If Scenario Simulator**: Start from any country's **2024 Q4** baseline and adjust physically bounded sliders (no negative beds/staff or out-of-range percentages). The app flags out-of-range extrapolations, displays **Ridge Regression ($\alpha = 1.5$)** validation metrics (**5-Fold GroupKFold by `system_id`**, **Chronological Holdout `2018–2022 → 2023–2024`**, and **Training $R^2$** separately, preserving negative $R^2$), and frames all outputs as exploratory observational scenarios.
- **Data Explorer & CSV Export**: Choose between **Curated Performance Data Export (17 selected fields)**, **Full Merged Performance Dataset Export (all 35 fields)**, **Annual Q4 Workforce Survey Export**, **Country Reference Table (32)**, and **Simulated Health System Regions (212)**, plus the embedded `DATA_DICTIONARY.md`.
