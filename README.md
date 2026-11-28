https://careflow-intelligence-uthjv4szvyf6kyevcygngw.streamlit.app/
# 🏥 CareFlow Intelligence

**Global & UK Health System Performance, Workforce Resilience, and Spend Efficiency Analytics Platform (2018–2024)**

CareFlow Intelligence transforms the 5-table *UK and Global Health System Performance* star-schema dataset (`32 countries · 212 health regions · 28 calendar quarters · 5,936 quarterly performance records · 1,484 annual Q4 staff survey records`) into a reproducible analytics suite and interactive Streamlit decision-intelligence application.

> **Synthetic Dataset Notice:** Per [data/raw/DATA_DICTIONARY.md](data/raw/DATA_DICTIONARY.md), all performance, workforce, and spending metrics are synthetic (anchored to realistic country scales with fictional regional splits). Do not cite these figures as real-world clinical or policy evidence.

---

## Key Analytical Highlights (Synthetic Dataset)

- **UK "Recovery Peak" & Structural Scarring**: While UK ICU occupancy normalized post-pandemic (`80.2%` vs. `80.9%` pre-pandemic), median elective waits nearly doubled (`7.9 → 15.5 weeks`, `+7.6 wks`), ED 4-hour compliance dropped `84.8% → 75.1%` (`−9.8 pp`), and the composite **CareFlow Operational Strain Index** rose `+16.7 pts` (`33.8 → 50.5`, peaking at `56.5` during Recovery) — the 2nd largest post-pandemic strain increase globally after France (`+17.7 pts`).
- **Resilience Leaders**: Within high-income peers, **Finland** (`+5.1 pts`), **New Zealand** (`+7.0 pts`), **Germany** (`+7.7 pts`), and **Denmark** (`+7.8 pts`) absorbed the pandemic with minimal lasting elective wait scarring (`≤ +0.6 wks`).
- **Workforce Crisis Links Directly to Access**: Across `1,484` Q4 region-year surveys, clinical **vacancy rate** ($r = -0.43$) and **staff burnout index** ($r = -0.43$) are the strongest negative correlates of ED 4-hour compliance, while nurse density ($r = +0.39$) is strongly protective.
- **Spend Efficiency Frontier**: Spending alone does not eliminate strain — **Finland** (`+10.6` efficiency gap), **New Zealand** (`+8.7`), and **Canada** (`+8.5`) operate at substantially lower strain than their log-spending tier predicts.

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

## Streamlit Application Features (`application/app.py`)

Persistent sidebar controls filter all six tabs by **Quarter Range (`2018 Q1–2024 Q4`)**, **Pandemic Phases**, **8 Quick Country Presets**, **WHO Region**, **World Bank Income Group**, **Healthcare Financing Model**, **Countries**, and **Population-Weighted vs. Unweighted Averages**:

1. **📊 Executive Command** — 6 responsive KPI cards vs. Pre-Pandemic baseline, 4 live automated insight cards, ISO-3 global choropleth + Top-12 ranking, and pandemic-phase shaded trajectories.
2. **🇬🇧 UK & Global Benchmarking** — Focus country spotlight (default: United Kingdom) vs. selectable peer cohorts with a 6-dimension resilience radar, peer trend overlay, Pre- vs. Post-Pandemic dumbbell shift chart, and financing model distributions.
3. **🏥 Hospital Operations & Strain** — ICU occupancy vs. ED 4-hr quadrant (`85% ICU` & `76% ED` threshold lines), bed capacity vs. elective waits OLS scatter, and 212-region intra-country heatmap & scorecard drill-down.
4. **👩‍⚕️ Workforce & Burnout** — Annual Q4 staff survey KPIs, burnout & vacancy trajectories (2018–2024), workforce-to-outcome scatter with OLS + Pearson $r$/$R^2$, and foreign-trained doctor reliance ranking.
5. **🧬 Disease Burden & Spend** — Log-spend efficiency frontier, respiratory consultation surge timeline, chronic disease burden rankings (with explicit crude vs. age-adjusted caveats), and 11×11 Pearson correlation heatmap.
6. **🎛️ What-If Simulator & Data** — Interactive 6-lever policy simulator (standardized Ridge regression with displayed 5-fold CV $R^2$), filterable Data Explorer with one-click CSV export, and embedded `DATA_DICTIONARY.md`.

---

## Repository Structure

```text
CareFlow-Intelligence/
├── .streamlit/
│   └── config.toml                                    # Clinical-intelligence UI theme
├── analysis/                                          # Executed Jupyter notebooks (16/16 cells verified)
│   ├── 01_data_audit_and_eda.ipynb                    # Audit, star-schema checks, Strain Index & exports
│   ├── 02_uk_and_global_pandemic_recovery.ipynb       # UK vs peer cohorts & structural scarring
│   ├── 03_workforce_crisis_and_operational_strain.ipynb # Burnout, vacancies, 5-fold CV Ridge model
│   └── 04_disease_burden_mortality_and_spend_efficiency.ipynb # Spend frontier & chronic burden
├── application/
│   ├── app.py                                         # Main 6-tab Streamlit application
│   ├── data_loader.py                                 # Cached star-schema loader & weighting helpers
│   └── analytics.py                                   # OLS, radar, phase deltas, insights & simulator
├── data/
│   ├── raw/                                           # 5 source CSVs + DATA_DICTIONARY.md
│   └── processed/                                     # Clean population-weighted rollups from NB 01
│       ├── country_quarter_performance.csv
│       ├── country_year_integrated.csv
│       └── phase_recovery_summary.csv
├── design/
│   ├── UX_AND_VISUAL_SPEC.md                          # Color tokens, typography & responsive grid rules
│   └── DASHBOARD_WIREFRAMES.md                        # Decision flows & tab-by-tab wireframe blueprints
├── documentation/
│   ├── ARCHITECTURE.md                                # System flow, star schema & module breakdown
│   ├── METHODOLOGY.md                                 # Formulas, Strain Index, Ridge CV & caveats
│   └── USER_GUIDE.md                                  # End-user guide for filters, tabs & exports
├── presentation/
│   ├── PITCH_DECK.md                                  # 10-slide hackathon pitch deck (Marp-ready)
│   └── DEMO_SCRIPT.md                                 # 3-min & 5-min demo walkthrough + Judge Q&A
├── requirements.txt
└── README.md
```

---

## Tech Stack

- **App & Visualization**: `streamlit>=1.50.0`, `plotly>=5.24.0`
- **Data & Modeling**: `pandas>=2.2.0`, `numpy>=2.0.0` (native vectorized weighting, OLS, and standardized Ridge regression)
