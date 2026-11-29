---
marp: true
theme: default
paginate: true
---

# 🏥 CareFlow Intelligence
### 32-Country & UK Health System Performance, Operational Efficiency & SDG 12 Decision Support (2018 Q1–2024 Q4)

**Historical & Simulated Analytics · Validated Scenario Modelling · Interactive Streamlit Platform**

> *Dataset & SDG 12 Notice: Built on the synthetic 32-country, 212-simulated-region dataset (2018 Q1–2024 Q4; latest available reporting period: 2024 Q4). Supports SDG 12 through operational resource-efficiency proxies and does not directly measure physical medical waste, medicine expiry, procurement volumes, or carbon emissions.*

<!-- Speaker Note: Welcome judges. CareFlow Intelligence integrates 5,936 quarterly performance records and 1,484 annual Q4 staff surveys across 32 reference countries into a transparent, rigorously validated operational decision-support platform. -->

---

## Slide 2 — The Challenge & SDG 12 Operational Alignment

Health system planners face persistent operational inefficiencies that waste clinical capacity and budgets:
1. **Delayed Post-Pandemic Recovery**: Acute ICU pressure subsided, yet emergency delays and elective wait backlogs persisted in key systems.
2. **Fragmented Data Frequencies**: Hospital throughput is tracked quarterly while staff vacancies and burnout appear only in annual Q4 surveys.
3. **SDG 12 Operational Proxy Lens**: Rather than claiming unmeasured waste or carbon reductions, CareFlow targets observable operational resource-efficiency proxies:
   - Avoidable 30-day emergency readmissions (`~13.2%–13.7%`)
   - Prolonged inpatient length of stay (`~7.2–7.3 days`)
   - ED 4-hour delays, ICU pressure, elective backlogs, workforce vacancies/burnout, and healthcare expenditure.

<!-- Speaker Note: We anchor our SDG 12 framing honestly on operational efficiency proxies directly present in the dataset. -->

---

## Slide 3 — Our Solution: CareFlow Intelligence

- **Audited Star-Schema Pipeline**: 5 source tables, zero missing cells, verified referential integrity, and explicit **Population-Weighted Regional Average** vs. **Unweighted Regional Mean** toggling.
- **Project-Defined Operational Strain Index (0–100)**: Transparent comparative composite (30% ICU occupancy, 30% ED 4-hr miss rate, 25% regional median elective wait, 15% 30-day readmissions; *comparative decision-support index, not a clinically validated risk score*).
- **6-Tab Streamlit Application** (`application/app.py`): Executive Command (32-Country Comparative Map) → UK & Peer Benchmarking (5-pillar radar excluding spend) → Hospital Operations → Annual Q4 Workforce → Disease Burden & Spend → Bounded What-If Simulator & Curated/Full CSV Export.
- **4 Executed Analysis Notebooks** (`analysis/`): Complete reproducible provenance.

<!-- Speaker Note: Every chart states its exact aggregation method, units, and methodological caveats right inside the UI. -->

---

## Slide 4 — Finding 1: Pandemic Shock & UK vs. EU-10 Recovery (Verified)

All headline figures recalculated from `data/raw/` (reporting both **Unweighted Regional Mean** and **Population-Weighted Regional Avg**):

| Verified Indicator (Source: `fact_health_performance`) | Unweighted Regional Mean | Pop.-Weighted Regional Avg |
| :--- | :---: | :---: |
| **32-Country ICU Occupancy (Pre → Acute)** | **72.31% → 81.81%** | **69.40% → 79.05%** |
| **32-Country ED 4-Hr Lowest Quarter** | **64.64%** (`2022 Q3`) | **57.37%** (`2022 Q2`) |
| **UK Avg Regional Median Elective Wait (2019 → 2024)** | **7.80 → 15.49 wks** | **7.80 → 15.42 wks** |
| **EU-10 Avg Regional Median Elective Wait (2021 → 2024)** | **19.20 → 11.49 wks** | **22.93 → 12.53 wks** |
| **2024 Health Spend / Capita (UK vs. EU-10)** | **\$5,307 vs. \$6,126** | **\$5,276 vs. \$5,563** |

- **Key Contrast**: While the EU-10 reduced elective waits sharply from 2021 to 2024, UK regional median elective waits doubled from **7.80 wks** (2019) to **15.49 wks** (2024 unw) / **15.42 wks** (pop-weighted), pushing the UK Project-Defined Strain Index up **+16.7 pts** (`33.8 → 50.5`, peaking at `56.5` during Recovery).

<!-- Speaker Note: Notice how explicitly separating unweighted regional means from population-weighted averages of regional medians keeps every claim mathematically precise. -->

---

## Slide 5 — Finding 2: Peer Resilience Without Conflating Spend

- **5-Pillar Relative Comparison Radar** (*Access, Hospital Capacity, Clinical Quality, Workforce Density, Workforce Wellbeing*):
  - Normalised `0–100` across the **32 reference countries** over the selected period (a relative tool, not an absolute international standard).
  - **Healthcare expenditure is intentionally excluded** so high spending never inflates a country's resilience score; spending is tracked independently.
- **Lowest Post- vs. Pre-Pandemic Strain Increases (Pop.-Weighted)**:
  - **Finland** (`+5.1 pts`, wait `+0.1 wks`), **New Zealand** (`+7.0 pts`, `+0.6 wks`), **Germany** (`+7.7 pts`, `−0.1 wks`), **Denmark** (`+7.8 pts`, `+0.2 wks`).
- **Largest Post-Pandemic Strain Increases**:
  - **France** (`+17.7 pts`), **United Kingdom** (`+16.7 pts`), **Austria** (`+16.5 pts`), **Brazil** (`+15.8 pts`), **South Africa** (`+14.8 pts`).

<!-- Speaker Note: Finland and New Zealand operate Beveridge models like the UK yet experienced far less post-pandemic waitlist scarring. -->

---

## Slide 6 — Finding 3: Annual Q4 Workforce Associations

Matching **annual Q4 staff surveys** (`n = 1,484` simulated region-years, `2018–2024 Q4`) with Q4 hospital records:

- **Vacancy–Burnout Observational Association**: Across all 1,484 Q4 records, clinical vacancy rate and staff burnout correlate positively at **$r = +0.580$** ($r^2 = 0.336$; observational association — does **not** prove direct causation).
- **2024 Q4 UK vs. EU-10 Vacancy Gap**: UK **13.59%** (unw) / **13.46%** (pop-w) vs. EU-10 **7.16%** (unw) / **7.40%** (pop-w) — nearly double the EU average.
- **Cross-Table Q4 Operational Associations (`n = 1,484`)**:
  - `vacancy_rate_pct` ↔ `ed_4hr_pct`: **$r = -0.433$** | `burnout_index` ↔ `ed_4hr_pct`: **$r = -0.426$**
  - `nurses_per_1000` ↔ `ed_4hr_pct`: **$r = +0.390$** | ↔ `elective_wait_weeks`: **$r = -0.291$**
- **International Recruitment Share**: **29.6%** of UK doctors in 2024 Q4 were trained abroad.

<!-- Speaker Note: We explicitly distinguish annual Q4 survey frequency from quarterly performance data and report correlations strictly as observational associations. -->

---

## Slide 7 — Finding 4: Disease Burden Rigor & Expenditure Context

- **Explicit Measurement Separation**:
  - **Age-Adjusted (adults 20–79)**: `diabetes_prevalence_pct` (comparable across different population age structures).
  - **Crude All-Age Rates (NOT age-standardised)**: `cardiovascular_prevalence_pct`, `cancer_incidence_per_100k`, `mortality_per_1000`, `excess_mortality_per_100k` — older populations show higher values.
  - **Cancer Incidence Caveat**: Recorded incidence reflects population age, screening coverage, diagnostic capacity, and reporting—not necessarily higher biological risk.
- **Operational Efficiency Proxies (`2024` UK vs. EU-10)**:
  - 30-day readmissions: UK **12.79%** vs. EU-10 **13.31%** (pop-w); All 32 (2018–2024): **13.68%** pop-w / **13.24%** unw.
  - Average Length of Stay: UK **6.98 days** vs. EU-10 **8.19 days** (pop-w); All 32 (2018–2024): **7.16 d** pop-w / **7.33 d** unw.

<!-- Speaker Note: In Tab 5, every disease indicator displays its exact measurement definition and interpretation caveat right alongside the chart. -->

---

## Slide 8 — Validated What-If Scenario Simulator (`Ridge, α = 1.5`)

Anchored to each country's **2024 Q4** baseline with **physical input bounds** (non-negative capacity/staffing, `0–100%` percentages) and **out-of-range extrapolation alerts**:

| Target (`n = 1,484`, 212 systems) | Training $R^2$ | 5-Fold GroupKFold (`system_id`) $R^2$ | GroupKFold RMSE | Chronological (`18–22→23–24`) $R^2$ | Chrono RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ed_4hr_pct` | +0.468 | **+0.458** | **7.33 pp** | **+0.177** | **7.16 pp** |
| `elective_wait_weeks` | +0.205 | **+0.194** | **4.18 wks** | **−0.003** | **3.43 wks** |
| `icu_occupancy_pct` | +0.196 | **+0.181** | **7.06 pp** | **−0.072** | **7.12 pp** |
| `readmission_30d_pct` | +0.020 | **−0.023** | **2.04 pp** | **+0.019** | **1.96 pp** |

> *Scenario estimates are generated from historical observational relationships. They are exploratory decision-support outputs, not causal estimates or guaranteed future outcomes.*

<!-- Speaker Note: By using GroupKFold by system_id (zero system leakage) plus chronological holdout—and never hiding negative R² values—we show exactly where linear scenario estimates have signal (ED 4-hr) and where they do not (readmissions and post-pandemic regime shifts). -->

---

## Slide 9 — Application Walkthrough (`application/app.py`)

**Six Integrated Tabs (Historical & Simulated Data, 2018 Q1–2024 Q4):**
1. **📊 Executive Command** — Responsive KPI grid, dynamic insights, **32-Country Comparative Healthcare Map**, shaded phase trajectories.
2. **🇬🇧 UK & Global Benchmarking** — **5-Pillar Relative Comparison Radar** (spending excluded), weighted vs. unweighted comparison table, structural dumbbell.
3. **🏥 Hospital Operations & Strain** — Project-Defined Strain Index definition, ICU/ED quadrant, 212 simulated regions drill-down.
4. **👩‍⚕️ Workforce & Burnout** — Annual Q4 frequency notice, `r = +0.580` vacancy–burnout association, Q4 matched scatter.
5. **🧬 Disease Burden & Spend** — Independent spend frontier, crude vs. age-adjusted measurement boxes, 12×12 Q4 correlation matrix.
6. **🎛️ What-If Simulator & Data** — Physically bounded sliders, extrapolation alerts, GroupKFold/Chrono validation table, **Curated (17-field)** & **Full Merged (35-field)** CSV exports.

<!-- Speaker Note: Transition directly into the live Streamlit walkthrough using presentation/DEMO_SCRIPT.md (2-min, 3-min, or 5-min option depending on organiser time limit). -->

---

## Slide 10 — Recommendations & Roadmap

1. **Prioritise Workforce Retention Alongside Capacity**: With UK 2024 clinical vacancies (`13.5%–13.6%`) nearly double the EU-10 average (`7.2%–7.4%`) and strong Q4 vacancy/burnout associations with ED delays (`r = -0.43`), staffing resilience is central to operational recovery.
2. **Learn from Low-Scarring Peer Playbooks**: Benchmark elective pathway flows against high-income systems that minimised post-pandemic waitlist growth (Finland, New Zealand, Denmark, Germany).
3. **Maintain Analytical & SDG 12 Integrity**: Treat operational proxies (readmissions, LOS, ED delays) honestly as resource-efficiency indicators; connect real procurement, waste, and emissions feeds in future production deployments before making physical waste claims.

**Thank you! Questions & Interactive Walkthrough**
