---
marp: true
theme: default
paginate: true
---

# 🏥 CareFlow Intelligence
### UK & Global Health System Performance, Workforce Resilience & Spend Efficiency (2018–2024)

**Decision-Intelligence Platform · Reproducible Analytics · Interactive What-If Simulator**

> *Note: Built on the synthetic UK & Global Health System Performance dataset (32 countries, 212 regions, 28 quarters). Figures illustrate analytical methodology and are not real-world evidence.*

<!-- Speaker Note: Welcome judges. CareFlow Intelligence transforms 7,420 raw hospital performance and workforce survey records across 32 countries into an executive decision platform for diagnosing operational strain and simulating policy levers. -->

---

## Slide 2 — The Problem: Post-Pandemic Visibility Gap

Health system leaders face four fragmented questions that static reports fail to connect:

1. **Hidden Structural Scarring**: Acute ICU waves passed, yet emergency and elective backlogs stayed elevated — *which systems actually recovered vs. remained scarred?*
2. **Workforce-to-Care Blind Spot**: Staff burnout and vacancies sit in annual HR surveys while ED 4-hr waits sit in quarterly hospital reports.
3. **Spend vs. Value Ambiguity**: Higher spending per capita does not automatically translate into lower hospital strain.
4. **Actionability**: Executives need to test *"What if we cut vacancies by 3 pp and expand beds by +0.5/1k?"* before committing budgets.

<!-- Speaker Note: Most dashboards show isolated charts. CareFlow connects quarterly operations, annual workforce surveys, disease burden, and health spending into one unified star-schema platform. -->

---

## Slide 3 — Our Solution: CareFlow Intelligence

- **Unified Star-Schema Pipeline**: Integrates `country`, `date`, `health_system`, `fact_health_performance` (5,936 rows), and `workforce` (1,484 rows) with zero missing values and population-weighted rollups.
- **CareFlow Operational Strain Index (0–100)**: Composite barometer blending ICU Occupancy (30%), ED 4-Hr Miss Rate (30%), Elective Wait Weeks (25%), and 30-Day Readmissions (15%).
- **6-Tab Interactive Streamlit App** (`application/app.py`): Executive Command → UK Benchmarking → Hospital Operations → Workforce & Burnout → Disease Burden & Spend → What-If Simulator & Data Export.
- **4 Executed Analysis Notebooks** (`analysis/`): Full audit trail from data quality verification to 5-fold cross-validated modeling.

<!-- Speaker Note: Everything is reproducible end-to-end — from raw CSV audits in Jupyter notebooks to live interactive filtering in Streamlit. -->

---

## Slide 4 — Finding 1: The UK's "Recovery Peak" & Structural Scarring

In the dataset, the UK's operational strain **did not peak during the Acute Pandemic** — it peaked during **Recovery (2021 Q4–2022 Q4)** and remained structurally elevated through 2024:

| UK Metric (Pop.-Weighted) | Pre-Pandemic | Acute Pandemic | Recovery | Post-Pandemic | Post vs. Pre |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **ED 4-Hour Compliance (%)** | 84.8% | 81.6% | **70.1%** | 75.1% | **−9.8 pp** |
| **Median Elective Wait (wks)** | 7.9 wks | 13.3 wks | 14.6 wks | **15.5 wks** | **+7.6 wks** |
| **ICU Occupancy (%)** | 80.9% | **89.0%** | 83.4% | 80.2% | −0.7 pp |
| **CareFlow Strain Index** | 33.8 | 50.4 | **56.5** | 50.5 | **+16.7 pts** |

- **2nd Largest Global Post-Pandemic Strain Jump**: UK (`+16.7 pts`), behind only France (`+17.7 pts`) and ahead of Austria (`+16.5 pts`), Brazil (`+15.8 pts`), and South Africa (`+14.8 pts`).
- **2024 Q4 Peer Gap**: UK Strain **48.6** & Elective Wait **15.2 wks** vs. ex-UK High-Income peer averages of **36.7** and **10.0 wks** (with **2.34** vs. **5.25** beds per 1,000).

<!-- Speaker Note: Look at the paradox: UK ICU occupancy normalized back to 80.2%, yet elective waits nearly doubled from 7.9 to 15.5 weeks and strain rose 16.7 points. -->

---

## Slide 5 — Finding 2: Resilience Leaders vs. Scarred Systems

Comparing Post-Pandemic (2023–2024) against Pre-Pandemic (2018–2020 Q1) across all 32 countries:

- **Most Resilient Systems (Smallest Strain Increase)**:
  - **Finland** (`+5.1 pts`, elective wait `+0.1 wks`)
  - **New Zealand** (`+7.0 pts`, elective wait `+0.6 wks`)
  - **Germany** (`+7.7 pts`, elective wait `−0.1 wks`)
  - **Denmark** (`+7.8 pts`, elective wait `+0.2 wks`)
  - **Sweden** (`+8.9 pts`, elective wait `+0.2 wks`)
- **Key Differentiator**: Resilient Nordic & peer systems kept elective waitlists nearly flat post-pandemic (`≤ +0.6 wks`), whereas scarred systems absorbed multi-week elective backlogs (`+3.4 to +8.1 wks`).

<!-- Speaker Note: Even within the exact same Beveridge financing model, Finland and New Zealand avoided the severe elective wait scarring seen in the UK. -->

---

## Slide 6 — Finding 3: Workforce Burnout & Vacancies Drive Access Breakdown

Integrating all **1,484** Q4 region-year workforce surveys with hospital performance reveals tight coupling:

- **UK Workforce Trajectory**: Clinical vacancies surged from **9.2%** (2018) to a **16.3%** peak (2022) before easing to **13.5%** (2024); staff burnout jumped from **59.2** to **74.1** (2022), remaining high at **69.8** in 2024.
- **Global Correlations with Emergency & Elective Care (`n = 1,484`)**:
  - `vacancy_rate_pct` ↔ `ed_4hr_pct`: **$r = -0.43$** | ↔ `elective_wait_weeks`: **$r = +0.30$**
  - `burnout_index` ↔ `ed_4hr_pct`: **$r = -0.43$** | ↔ `elective_wait_weeks`: **$r = +0.29$**
  - `nurses_per_1000` ↔ `ed_4hr_pct`: **$r = +0.39$** | ↔ `elective_wait_weeks`: **$r = -0.29$**
- **Supply-Chain Vulnerability**: **29.6%** of UK doctors in 2024 are trained abroad — highlighting reliance on international recruitment.

<!-- Speaker Note: Burnout and vacancies are the single strongest negative correlates of ED 4-hour performance across the entire panel. -->

---

## Slide 7 — Finding 4: Spend Efficiency Frontier & Methodological Rigor

**Spending alone does not eliminate hospital strain:**
- **High-Income Value-for-Money Outperformers** (lower strain than log-spend predicts):
  - **Finland** (\$5,725/cap · Strain `30.9` · **+10.6** efficiency gap)
  - **New Zealand** (\$4,467/cap · Strain `33.3` · **+8.7** gap)
  - **Canada** (\$6,290/cap · Strain `33.0` · **+8.5** gap)
- **Higher Strain Than Spend Predicts**:
  - **Brazil** (`−14.7`), **South Korea** (`−12.5`), **Australia** (`−10.0`), **France** (`−8.8`), **United Kingdom** (`−8.8`).
- **Epidemiological Discipline**: CareFlow explicitly separates **age-adjusted diabetes prevalence (20–79)** from **crude all-age mortality, CVD, and cancer rates**, preventing misleading cross-age comparisons.

<!-- Speaker Note: We also highlight data-dictionary caveats right inside the UI so decision-makers never misread crude all-age rates or single-country WHO regions. -->

---

## Slide 8 — Interactive What-If Policy Simulator

In Tab 6, decision-makers start from any country's **2024 Q4 baseline** and test six levers (`Δ Beds/1k`, `Δ Doctors/1k`, `Δ Nurses/1k`, `Δ Vacancy pp`, `Δ Burnout pts`, `Δ Health Spend %`):

- **Engine**: Standardized Ridge regression ($\lambda = 1.5$) fitted on all 1,484 Q4 region-year observations.
- **Transparent 5-Fold Cross-Validation**:
  - `ED 4-Hour Compliance`: **$R^2 = 0.455$** (RMSE `7.34 pp`) — strong signal led by spend & burnout.
  - `Elective Wait Weeks`: **$R^2 = 0.192$** (RMSE `4.15 wks`).
  - `ICU Occupancy`: **$R^2 = 0.175$** (RMSE `7.05 pp`).
  - `30-Day Readmission`: **$R^2 \approx 0.00$** — transparently disclosed rather than oversold.

<!-- Speaker Note: Showing model R-squared directly beside every simulated output builds real analytical trust. -->

---

## Slide 9 — Live Application Demo

**Live Preview (`http://localhost:8501`) — 6 Integrated Views:**
1. **📊 Executive Command** — Live KPI grid, automated insight cards, ISO-3 choropleth, pandemic phase trajectories.
2. **🇬🇧 UK & Global Benchmarking** — 6-dimension resilience radar, peer overlay, Pre- vs. Post-Pandemic dumbbell.
3. **🏥 Hospital Operations & Strain** — ICU/ED quadrant, beds vs. waits OLS, 212-region heatmap & scorecard.
4. **👩‍⚕️ Workforce & Burnout** — 2018–2024 burnout/vacancy curves, outcome scatter, foreign-trained doctor reliance.
5. **🧬 Disease Burden & Spend** — Spend frontier, respiratory surge, chronic profile, 11×11 correlation heatmap.
6. **🎛️ What-If Simulator & Data** — Live scenario sliders, filtered CSV download, embedded Data Dictionary.

<!-- Speaker Note: Transition directly into the live Streamlit walkthrough using presentation/DEMO_SCRIPT.md. -->

---

## Slide 10 — Strategic Recommendations & Next Steps

### Priority Actions for Health System Leaders
1. **Pair Physical Capacity with Retention**: Prioritize clinical vacancy reduction and burnout mitigation alongside bed expansion — burnout (`r = -0.43`) directly erodes ED throughput.
2. **Adopt Resilient Peer Playbooks**: Benchmark elective pathway management against low-scarring Beveridge/peer leaders (**Finland**, **New Zealand**, **Denmark**).
3. **De-Risk International Workforce Dependence**: Track regional foreign-trained recruitment shares (`GBR-R01`–`GBR-R12`) and invest in domestic training pipelines.
4. **Production Roadmap**: Plug live NHS England / OECD / WHO API feeds directly into `application/data_loader.py` with zero changes to the analytics or UI layers.

**Thank you! Questions & Live Exploration**
