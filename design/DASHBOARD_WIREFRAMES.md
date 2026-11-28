# CareFlow Intelligence — Information Architecture & Wireframes

## 1. Decision-Flow Architecture

The dashboard progresses intentionally from **macro situational awareness** down to **root-cause operational & workforce diagnostics**, and culminates in **forward-looking scenario simulation and raw data export**:

```mermaid
flowchart TD
    SB["Persistent Sidebar Filters\nQuarter Range · Pandemic Phases · Presets\nWHO / Income / Model / Countries · Weighting"] --> T1
    T1["Tab 1: Executive Command\nWhere is strain highest right now?"] --> T2["Tab 2: UK & Global Benchmarking\nHow does UK compare vs peers?"]
    T2 --> T3["Tab 3: Hospital Operations & Strain\nWhich regions & bottlenecks drive pressure?"]
    T3 --> T4["Tab 4: Workforce & Burnout\nHow do vacancies & burnout impact care?"]
    T4 --> T5["Tab 5: Disease Burden & Spend\nWho gets best value for money?"]
    T5 --> T6["Tab 6: What-If Simulator & Data\nWhat levers reduce strain? Export data."]
```

---

## 2. Master Shell Wireframe

```text
+------------------+------------------------------------------------------------------+
| SIDEBAR          | HERO BANNER (Dark Navy -> Deep Teal Gradient)                    |
|                  | 🏥 CareFlow Intelligence — Health System Performance & Resilience|
| 1. Time Horizon  | [32/32 Countries] [212 Regions] [28 Qtrs] [4,929.5M Pop] [Wtd]   |
|  [2018Q1..2024Q4]+------------------------------------------------------------------+
|  [Phases Multi]  | Dataset Note: Synthetic data · Crude vs Age-Adjusted caveats     |
|                  +------------------------------------------------------------------+
| 2. Cohort        | [Exec] [UK Bench] [Operations] [Workforce] [Burden] [What-If]    |
|  [Preset Select] +------------------------------------------------------------------+
|  [WHO / Income]  |                                                                  |
|  [Model / Ctry]  |                 ACTIVE TAB ANALYTICAL CANVAS                     |
|                  |                                                                  |
| 3. Methodology   |                                                                  |
|  [x] Pop-Weight  |                                                                  |
+------------------+------------------------------------------------------------------+
```

---

## 3. Tab-by-Tab Blueprints

### Tab 1 — Executive Command
```text
[ KPI 1: ED 4hr ] [ KPI 2: Wait ] [ KPI 3: ICU ] [ KPI 4: ExMort ] [ KPI 5: Spend ] [ KPI 6: Burnout ]
[ Alert: Highest Strain ]  [ Positive: Most Resilient ]  [ Warn: Post-Pandemic Shift ]  [ Info: Burnout ]
--------------------------------------------------------------------------------------------------------
Controls: [ Global Footprint Metric Select ]            [ (o) Latest Qtr  ( ) Period Avg ]
+---------------------------------------------+  +------------------------------------+
|  ISO-3 Global Choropleth Map                |  | Top 12 Countries Horizontal Bar    |
|  (Hover: WHO, Income, Model, Value)         |  | (Colored by Income Group)          |
+---------------------------------------------+  +------------------------------------+
--------------------------------------------------------------------------------------------------------
Controls: [ Primary Metric ] [ Secondary Metric ] [ Breakdown By: Income/Model/WHO/Country ]
+------------------------------------+  +------------------------------------+
| Primary Metric Phase Trajectory    |  | Secondary Metric Phase Trajectory  |
| [Pre | Acute | Recov. | Post]      |  | [Pre | Acute | Recov. | Post]      |
+------------------------------------+  +------------------------------------+
```

### Tab 2 — UK & Global Benchmarking
```text
Controls: [ Focus Country: United Kingdom ] [ Peer Cohort: Same Income ] [ Metric: Elective Wait ]
+----------------------------------+  +-----------------------------------------------+
| 6-Dimension Resilience Radar     |  | Focus vs Peer Cohort vs Global Trajectory     |
| (Focus vs Peer Mean vs Global)   |  | Shaded Pandemic Phases (2018 Q1 - 2024 Q4)    |
+----------------------------------+  +-----------------------------------------------+
+-----------------------------------------------+  +----------------------------------+
| Pre- vs Post-Pandemic Structural Dumbbell     |  | Financing Model Boxplot          |
| (Highlights Focus Country shift line in teal) |  | (Beveridge / Bismarck / NHI...)  |
+-----------------------------------------------+  +----------------------------------+
```

### Tab 3 — Hospital Operations & Strain
```text
Controls: [ Color By: Model / Income / WHO ]            [ Snapshot Quarter: 2024 Q4 ]
+------------------------------------+  +------------------------------------+
| ICU Occupancy vs ED 4-Hr Quadrant  |  | Beds/1k vs Elective Wait Backlog   |
| (85% ICU & 76% ED Reference Lines) |  | (Bubble=LOS + OLS Trendline)       |
+------------------------------------+  +------------------------------------+
Controls: [ Country Drill-Down: United Kingdom ]        [ Heatmap Metric: Strain Index ]
+---------------------------------------------+  +------------------------------------+
| Regional Quarter Heatmap (e.g. GBR-R01..12) |  | Regional Scorecard Table (2024 Q4) |
+---------------------------------------------+  +------------------------------------+
```

### Tab 4 — Workforce & Burnout
```text
[ Doctors/1k ]  [ Nurses/1k ]  [ Vacancy Rate ]  [ Burnout Index ]  [ Int'l Recruit % ]
+------------------------------------+  +------------------------------------+
| Staff Burnout Trajectory (2018-24) |  | Clinical Vacancy Trajectory (18-24)|
+------------------------------------+  +------------------------------------+
Controls: [ Workforce Driver X ] [ Hospital Outcome Y ] [ (o) Country-Yr ( ) All Regions ]
+---------------------------------------------+  +------------------------------------+
| Driver vs Outcome Scatter + OLS + r / R²    |  | Foreign-Trained Doctor Ranking Bar |
+---------------------------------------------+  +------------------------------------+
```

### Tab 5 — Disease Burden & Spend
```text
Controls: [ Outcome Metric Y ]                          [ [x] Log-Scale Spend Axis ]
+---------------------------------------------+  +------------------------------------+
| Spend/Capita vs Outcome Bubble Frontier     |  | Respiratory Illness Surge Timeline |
+---------------------------------------------+  +------------------------------------+
+------------------------------------+  +---------------------------------------------+
| Chronic Burden Top-12 Bar          |  | 11x11 Cross-Metric Pearson Correlation      |
| (Explicit Crude vs Age-Adj Note)   |  | Heatmap (Performance + Spend + Workforce)   |
+------------------------------------+  +---------------------------------------------+
```

### Tab 6 — What-If Simulator & Data
```text
+--------------------------+  +-------------------------------------------------------+
| Target Country (2024 Q4) |  | Projected Impact: [ED 4hr] [Wait] [ICU] [Readm.]      |
| [ Slider: Δ Beds / 1k  ] |  +-------------------------------------------------------+
| [ Slider: Δ Docs / 1k  ] |  | Relative Simulated Shift Bar (% Improvement/Decline)  |
| [ Slider: Δ Nurses/1k  ] |  +-------------------------------------------------------+
| [ Slider: Δ Vacancy pp ] |  | Baseline vs Scenario vs Delta vs Model R² Table       |
| [ Slider: Δ Burnout    ] |  +-------------------------------------------------------+
| [ Slider: Δ Spend %    ] |
+--------------------------+
---------------------------------------------------------------------------------------
Controls: [ (o) Performance  ( ) Workforce  ( ) Countries  ( ) Health Systems ]
+-------------------------------------------------------------------------------------+
| Interactive Filterable Data Grid + [ ⬇️ Download CSV ] + [ 📖 Expand Data Dict ]    |
+-------------------------------------------------------------------------------------+
```
