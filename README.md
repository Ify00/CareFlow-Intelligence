# CareFlow Intelligence

**Team 324 — 10Alytics Global Hackathon 2026 (Track 1)**  
**32-Country & UK Health System Performance, Operational Resource Efficiency & Scenario Decision-Support Platform (`2018 Q1 – 2024 Q4`)**

CareFlow Intelligence transforms the 5-table *UK and Global Health System Performance* star-schema dataset (`32 reference countries · 212 simulated regional health systems · 28 quarters · 5,936 quarterly performance records · 1,484 annual Q4 staff survey records`; latest available reporting period: **2024 Q4**) into a clinically styled, WCAG 2.2 AA verified Streamlit decision-support platform and reproducible Jupyter analytics suite.

> **Historical & Synthetic Data Notice:** Per [data/raw/DATA_DICTIONARY.md](data/raw/DATA_DICTIONARY.md), this platform analyses historical and simulated records ending in **2024 Q4** (not live hospital monitoring). Regional identifiers (`212` synthetic regions) do not represent real administrative boundaries, and figures must not be cited as real-world clinical or policy evidence.

> **SDG 3, SDG 12 & Essential Supplies Honesty Notice:** CareFlow Intelligence supports **SDG 3** (health service capacity) and **SDG 12** (responsible operational resource use) through operational resource-efficiency proxies—avoidable 30-day readmissions, prolonged inpatient length of stay, emergency department delays, ICU capacity pressure, elective backlogs, workforce shortages/burnout, and healthcare expenditure. **The supplied dataset does not directly measure medicine inventory, stockouts, expiry dates, procurement volumes, physical medical waste, or carbon emissions.** A complete Phase 3 data specification for essential supplies and procurement integration is documented in [documentation/METHODOLOGY.md](documentation/METHODOLOGY.md) and [documentation/IMPACT_ASSESSMENT.md](documentation/IMPACT_ASSESSMENT.md).

---

## Authoritative Verified Findings (See [documentation/KEY_FINDINGS.md](documentation/KEY_FINDINGS.md))

All figures below were independently recalculated from `data/raw/` with both **Unweighted Regional Mean** and **Population-Weighted Regional Average** (`population_thousands`; note that population-weighted averages of regional medians are not true national patient-level medians):

1. **Acute Pandemic ICU Capacity Surge:** 32-country ICU occupancy rose **`+9.51 pp`** unweighted (**72.31% → 81.81%**, `n = 1,908` vs `1,272`) and **`+9.65 pp`** pop-weighted (**69.40% → 79.05%**) between `Pre-Pandemic` (`2018 Q1–2020 Q1`) and `Acute Pandemic` (`2020 Q2–2021 Q3`).
2. **Post-Peak ED Congestion Trough:** 32-country ED 4-hour compliance dropped `−16.45 pp` from `81.09%` Pre-Pandemic to a trough of **64.64%** in **`2022 Q3`** (`n = 212`, unweighted; `57.37%` in `2022 Q2` pop-weighted), recovering only partially to `72.20%` by `2024 Q4`.
3. **UK vs. EU-10 Elective Waiting Divergence** *(averages of regional median waiting times)*: EU-10 waits declined **`−7.71 wks`** from **19.20 wks** (`2021`, `n = 320`) to **11.49 wks** (`2024`, `n = 320`, unweighted; `22.93 → 12.53 wks` pop-weighted), while UK waits doubled (`+7.70 wks`) from **7.80 wks** (`2019`, `n = 48`) to **15.49 wks** (`2024`, `n = 48`, unweighted; `7.80 → 15.42 wks` pop-weighted).
4. **UK Clinical Vacancy Gap (2024 Q4):** UK clinical vacancies reached **13.59%** (`n = 12`, unweighted; `13.46%` pop-weighted) versus **7.16%** (`n = 80`, unweighted; `7.40%` pop-weighted) across EU-10 peers—nearly double (`+6.43 pp` unweighted / `+6.06 pp` pop-weighted).
5. **Workforce Vacancy–Burnout Observational Association (Annual Q4):** Across all `n = 1,484` annual Q4 region-years (`2018–2024`), clinical vacancy rate and staff burnout correlate at **Pearson `r = +0.580`** (`0.5798`, $r^2 = 0.3362$; observational association, not causal proof).
6. **Independent Financial Context (`2024` Spend / Capita):** UK **\$5,307** vs. EU-10 **\$6,126** (`−$820` unweighted) | UK **\$5,276** vs. EU-10 **\$5,563** (`−$286` pop-weighted).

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

## Six Analytical Modules (`application/app.py`)

Managed via a compact collapsible sidebar with six line-icon navigation modules, selected-count filter expanders, **Reset Filters**, and **Population-Weighted vs. Unweighted** toggle:

1. **Executive Command** — Clean light clinical header, SDG 3/12 & data-limitation notices, 6 responsive KPI cards, 4 dynamic dashboard insights, **32-Country Comparative Healthcare Map** + Top-12 ranking, and shaded historical trends.
2. **UK & Global Benchmarking** — Focus country vs. peer cohorts with a **5-Pillar Relative Comparison Radar** (healthcare spending intentionally excluded and presented separately), weighted vs. unweighted comparison table, and Pre- vs. Post-Pandemic structural shift dumbbell.
3. **Hospital Operations & Strain** — 4-section operations hub (Overview KPIs, **Project-Defined Operational Strain Index** [not clinically validated], Historical Operational Trends, and **212 simulated regions** heatmap & scorecard).
4. **Workforce & Burnout** — Annual Q4 staff survey overview (clearly distinguishing annual Q4 vs. quarterly frequency), vacancy–burnout observational scatter (`r = +0.580`), historical trends, and Q4-matched hospital association explorer.
5. **Disease Burden & Spend** — Clean separation of chronic/respiratory burden (with explicit **crude all-age vs. age-adjusted `20–79`** definitions and cancer screening/reporting caveats) from independent per-capita expenditure, plus Q4 correlation matrix.
6. **What-If Simulator & Data** — 3-area bounded scenario simulator (*Baseline Conditions → Bounded Scenario Controls → Scenario Results & Model Validation*) using **Ridge Regression ($\alpha = 1.5$)** validated via **5-Fold GroupKFold (`system_id`)** and **Chronological Holdout (`2018–2022 → 2023–2024`)**, plus **Curated (17-field)** and **Full Merged (35-field)** CSV exports.

---

## What-If Model Validation (`Ridge Regression, α = 1.5`, `n = 1,484`, `212` systems)

| Target | Training $R^2$ | 5-Fold GroupKFold (`system_id`) $R^2$ | GroupKFold RMSE | Chronological (`18–22→23–24`) $R^2$ | Chrono RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ed_4hr_pct` | +0.468 | **+0.458** | 7.33 pp | **+0.177** | 7.16 pp |
| `elective_wait_weeks` | +0.205 | **+0.194** | 4.18 wks | **−0.003** | 3.43 wks |
| `icu_occupancy_pct` | +0.196 | **+0.181** | 7.06 pp | **−0.072** | 7.12 pp |
| `readmission_30d_pct` | +0.020 | **−0.023** | 2.04 pp | **+0.019** | 1.96 pp |

> *Scenario estimates are generated from historical observational relationships. They are exploratory decision-support outputs, not causal estimates or guaranteed future outcomes.*

---

## Repository Map

```text
CareFlow-Intelligence/
├── .streamlit/config.toml                             # CareFlow V2 light clinical theme
├── analysis/                                          # 4 executed & audited Jupyter notebooks
├── application/
│   ├── app.py                                         # Main 6-module Streamlit platform
│   ├── data_loader.py                                 # Star-schema loader, weighting & Strain Index
│   ├── analytics.py                                   # OLS, 5-pillar radar, GroupKFold/Chrono Ridge & bounds
│   └── ui_components.py                               # V2 WCAG 2.2 AA design system & Plotly styling
├── data/
│   ├── raw/                                           # 5 source CSVs + DATA_DICTIONARY.md
│   └── processed/                                     # Population-weighted rollups exported from Notebook 01
├── design/
│   ├── UX_AND_VISUAL_SPEC.md                          # V2 WCAG contrast matrix, typography & component spec
│   └── DASHBOARD_WIREFRAMES.md                        # Decision flows & module wireframes
├── documentation/
│   ├── KEY_FINDINGS.md                                # Authoritative verified findings & provenance
│   ├── IMPACT_ASSESSMENT.md                           # Impact pathway, proposed KPIs & 5-phase roadmap
│   ├── METHODOLOGY.md                                 # Formulas, Essential Supplies data specs & caveats
│   ├── ARCHITECTURE.md                                # System flow, star schema & extension hooks
│   └── USER_GUIDE.md                                  # End-user guide for filters, modules & exports
├── presentation/
│   ├── PITCH_DECK.md                                  # 10-slide Team 324 hackathon pitch deck
│   ├── DEMO_SCRIPT.md                                 # Single decision-scenario demo + 10 MB video guide
│   └── screenshots/                                   # Verified desktop & mobile application captures
├── requirements.txt
└── README.md
```
