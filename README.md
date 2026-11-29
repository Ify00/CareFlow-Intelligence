# 🏥 CareFlow Intelligence

**32-Country & UK Health System Performance, Operational Efficiency & SDG 12 Decision-Support Platform (2018 Q1–2024 Q4)**

CareFlow Intelligence analyses historical and simulated healthcare records from the 5-table *UK and Global Health System Performance* star-schema dataset (`32 reference countries · 212 simulated regional health systems · 28 quarters · 5,936 quarterly performance records · 1,484 annual Q4 staff survey records`; latest available reporting period: **2024 Q4**).

> **Historical & Synthetic Data Notice:** Per [data/raw/DATA_DICTIONARY.md](data/raw/DATA_DICTIONARY.md), this dashboard analyses historical and simulated records ending in **2024 Q4** (not live hospital monitoring). Regional identifiers (212 synthetic regions) do not represent real administrative boundaries, and figures must not be cited as real-world clinical or policy evidence.

> **SDG 12 Alignment:** CareFlow Intelligence supports **SDG 12 (Responsible Consumption & Production)** through healthcare operational efficiency and resource-use decision support—tracking operational proxies including avoidable 30-day readmissions, prolonged length of stay, emergency department delays, hospital capacity pressure, workforce shortages/burnout, and healthcare expenditure. **The supplied dataset does not directly measure physical medical waste, medicine expiry, procurement volumes or carbon emissions.**

---

## Verified Analytical Highlights (Recalculated from `data/raw/`)

All figures below report both **Unweighted Regional Mean** and **Population-Weighted Regional Average** (weighted by `population_thousands`; note that population-weighted averages of regional medians are not true national patient-level medians, and weighted regional rates do not recreate pooled patient-level denominators):

- **32-Country ICU Occupancy (Pre-Pandemic → Acute Pandemic)**: **72.31% → 81.81%** (unweighted regional mean) | **69.40% → 79.05%** (population-weighted regional avg).
- **ED 4-Hour Compliance Trough**: Lowest 32-country quarter at **64.64%** in `2022 Q3` (unweighted regional mean) | **57.37%** in `2022 Q2` (population-weighted regional avg).
- **UK vs. EU-10 Elective Waiting Weeks** *(averages of regional median waiting times)*:
  - **UK**: **7.80 wks** (`2019`) → **15.49 wks** (`2024`, unweighted) | **7.80 → 15.42 wks** (pop-weighted).
  - **EU-10**: **19.20 wks** (`2021`) → **11.49 wks** (`2024`, unweighted) | **22.93 → 12.53 wks** (pop-weighted).
- **Annual Q4 Workforce Associations (`n = 1,484` Q4 region-years, 2018–2024)**:
  - Vacancy rate and staff burnout exhibit a positive **observational association** of **$r = +0.580$** ($r^2 = 0.336$; association, not causal proof).
  - **2024 Q4 Clinical Vacancy Rate**: UK **13.59%** vs. EU-10 **7.16%** (unweighted) | UK **13.46%** vs. EU-10 **7.40%** (pop-weighted).
- **2024 Independent Financial Context (Spend / Capita)**: UK **\$5,307** vs. EU-10 **\$6,126** (unweighted) | UK **\$5,276** vs. EU-10 **\$5,563** (pop-weighted).
- **Operational Efficiency Proxies (`2018–2024` 32-Country / `2024` UK / `2024` EU-10)**:
  - 30-day emergency readmissions: **13.24% / 12.85% / 13.25%** (unw) | **13.68% / 12.79% / 13.31%** (pop-w).
  - Average length of stay: **7.33 / 7.00 / 7.24 days** (unw) | **7.16 / 6.98 / 8.19 days** (pop-w).

---

## Quickstart

```powershell
# 1. Clone and enter the repository
git clone https://github.com/Ify00/CareFlow-Intelligence.git
cd CareFlow-Intelligence

# 2. Install dependencies (Python 3.10–3.14 compatible)
pip install -r requirements.txt

# 3. Launch the Streamlit application
python -m streamlit run application/app.py
```

Open `http://localhost:8501` in your browser.

---

## Six-Tab Streamlit Application (`application/app.py`)

Persistent sidebar filters govern all six tabs: **Quarter Range (`2018 Q1–2024 Q4`)**, **Pandemic Phases**, **8 Quick Country Presets**, **WHO Region**, **Income Group**, **Healthcare Model**, **32 Reference Countries**, and **Population-Weighted Regional Average vs. Unweighted Regional Mean**.

1. **📊 Executive Command** — 6 responsive KPI cards vs. Pre-Pandemic baseline, 4 dynamic dashboard insights, **32-Country Comparative Healthcare Map** + Top-12 ranking, and shaded historical phase trajectories.
2. **🇬🇧 UK & Global Benchmarking** — Focus country vs. peer cohorts with a **5-Pillar Relative Comparison Radar** (healthcare spending intentionally excluded and presented independently), expandable *Weighted vs. Unweighted* comparison table, and Pre- vs. Post-Pandemic shift charts.
3. **🏥 Hospital Operations & Strain** — **Project-Defined Operational Strain Index (0–100)** (comparative composite, not a clinically validated risk score), ICU vs. ED quadrant, beds vs. waits OLS scatter, and **212 simulated regions** heatmap & scorecard.
4. **👩‍⚕️ Workforce & Burnout** — Annual Q4 staff survey KPIs (clearly distinguishing annual Q4 vs. quarterly frequency), recalculated vacancy–burnout observational association (`r = +0.580`), Q4-matched scatter Explorer, and foreign-trained doctor shares.
5. **🧬 Disease Burden & Spend** — Independent expenditure vs. outcomes frontier, respiratory consultation trends, chronic burden rankings with explicit **crude all-age vs. age-adjusted (`20–79`)** definitions and cancer screening/reporting caveats, and 12×12 Q4 correlation matrix.
6. **🎛️ What-If Simulator & Data** — Physically bounded Ridge Regression ($\alpha = 1.5$) scenario simulator anchored to **2024 Q4** with out-of-range extrapolation alerts, full validation table (**5-Fold GroupKFold by `system_id`**, **Chronological Holdout `2018–2022 → 2023–2024`**, and **Training $R^2$**, preserving negative $R^2$), plus **Curated (17-field)** and **Full Merged (35-field)** CSV exports and embedded `DATA_DICTIONARY.md`.

---

## What-If Model Validation Summary (`Ridge Regression, α = 1.5`, `n = 1,484`, `212` systems)

| Target | Training $R^2$ | 5-Fold GroupKFold (`system_id`) $R^2$ | GroupKFold RMSE | Chronological (`18–22→23–24`) $R^2$ | Chrono RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ed_4hr_pct` | +0.468 | **+0.458** | 7.33 pp | **+0.177** | 7.16 pp |
| `elective_wait_weeks` | +0.205 | **+0.194** | 4.18 wks | **−0.003** | 3.43 wks |
| `icu_occupancy_pct` | +0.196 | **+0.181** | 7.06 pp | **−0.072** | 7.12 pp |
| `readmission_30d_pct` | +0.020 | **−0.023** | 2.04 pp | **+0.019** | 1.96 pp |

> *Scenario estimates are generated from historical observational relationships. They are exploratory decision-support outputs, not causal estimates or guaranteed future outcomes.*

---

## Repository Structure

```text
CareFlow-Intelligence/
├── .streamlit/config.toml                             # Clinical-intelligence UI theme
├── analysis/                                          # 4 executed & audited Jupyter notebooks
│   ├── 01_data_audit_and_eda.ipynb                    # Audit, weighting comparison, Strain Index & exports
│   ├── 02_uk_and_global_pandemic_recovery.ipynb       # UK vs EU/OECD/peer recovery & structural shifts
│   ├── 03_workforce_crisis_and_operational_strain.ipynb # Annual Q4 associations & GroupKFold/Chrono Ridge CV
│   └── 04_disease_burden_mortality_and_spend_efficiency.ipynb # Independent spend, crude/adj burden & SDG 12
├── application/
│   ├── app.py                                         # Main 6-tab Streamlit application
│   ├── data_loader.py                                 # Cached star-schema loader, weighting & Strain Index
│   └── analytics.py                                   # OLS, 5-pillar radar, GroupKFold/Chrono Ridge & bounds
├── data/
│   ├── raw/                                           # 5 source CSVs + DATA_DICTIONARY.md
│   └── processed/                                     # Population-weighted rollups exported from Notebook 01
├── design/
│   ├── UX_AND_VISUAL_SPEC.md                          # Color tokens, typography & responsive rules
│   └── DASHBOARD_WIREFRAMES.md                        # Decision flows & tab blueprints
├── documentation/
│   ├── ARCHITECTURE.md                                # System flow, star schema & module breakdown
│   ├── METHODOLOGY.md                                 # Formulas, GroupKFold/Chrono CV, Section 15 audit & caveats
│   └── USER_GUIDE.md                                  # End-user guide for filters, tabs & exports
├── presentation/
│   ├── PITCH_DECK.md                                  # 10-slide Marp-ready pitch deck (audited figures)
│   └── DEMO_SCRIPT.md                                 # 2-min, 3-min & 5-min demo scripts + Judge Q&A
├── requirements.txt
└── README.md
```
