---
marp: true
theme: default
paginate: true
---

# CareFlow Intelligence
### Healthcare Capacity, Operational Resource Efficiency & Decision-Support Platform

**Team 324 · 10Alytics Global Hackathon 2026 — Track 1**  
**Coverage:** 32 Reference Countries · 212 Simulated Regions · 28 Quarters (`2018 Q1 – 2024 Q4`)

> *Built on the synthetic UK & Global Health System Performance dataset (`data/raw/DATA_DICTIONARY.md`). Supports SDG 3 & SDG 12 via operational efficiency proxies; does not fabricate medicine stock, physical waste, or emissions figures.*

<!-- Speaker Note: Welcome judges. We are Team 324 presenting CareFlow Intelligence—a clinically styled, technically validated healthcare decision-support platform designed to help health authorities diagnose capacity bottlenecks, workforce strain, and operational inefficiency. -->

---

## Slide 2 — The Healthcare Operations Challenge (SDG 3 & SDG 12)

Healthcare authorities face three interconnected operational failures that erode patient access and waste clinical capacity:

1. **Acute Surge Compression & Persistent Congestion:** Pandemic shocks compressed ICU buffers (`+9.5 pp`), followed by an emergency department congestion trough during recovery (`64.64%` ED 4-hr compliance in `2022 Q3`).
2. **Divergent Planned-Care Recovery & Workforce Strain:** While EU-10 peers cut elective waiting times by `7.7` weeks (`2021→2024`), UK waits doubled (`7.80 → 15.49` weeks) alongside clinical vacancies nearly twice the EU average (`13.59%` vs. `7.16%`).
3. **Operational Resource Inefficiency (SDG 12 Proxy Lens):** Avoidable 30-day emergency readmissions (`13.2%–13.7%`), prolonged inpatient stays (`7.2–7.3` days), and fragmented quarterly/annual data obscure where clinical resources are wasted.

<!-- Speaker Note: Notice we anchor our challenge framing honestly on observable operational proxies while transparently acknowledging what the supplied dataset does not directly measure. -->

---

## Slide 3 — Dataset Integrity, Methodology & Essential Supplies Honesty

- **100% Audited 5-Table Star Schema:** `5,936` quarterly performance rows (`2018 Q1–2024 Q4`) + `1,484` annual Q4 staff survey rows (`2018–2024 Q4`) · **0 missing cells · 0 duplicates · 19/19 numeric range checks passed**.
- **Analytical Rigor Built In:**
  - Dual **Population-Weighted Regional Average** & **Unweighted Regional Mean** toggle (never mislabelling weighted regional medians as true national medians).
  - Explicit separation of **crude all-age** (`CVD`, `Cancer`, `Mortality`) vs. **age-adjusted (`20–79`)** diabetes indicators.
  - **Project-Defined Operational Strain Index (0–100)** transparently documented (not a clinically validated risk score).
  - **5-Pillar Relative Radar** intentionally excludes spending so expenditure never inflates resilience scores.
- **Essential Supplies & Procurement Data Gap:** The dataset contains no stock balances, stockouts, expiry dates, or physical waste logs—we specify the exact **8 facility-level datasets** required in Phase 3 rather than fabricating supply charts.

<!-- Speaker Note: Judges value scientific honesty. Every caveat—synthetic geography, annual Q4 workforce frequency, crude vs. age-adjusted rates, and the supplies data gap—is surfaced directly inside the platform and documentation. -->

---

## Slide 4 — Five Verified Quantitative Findings (`KEY_FINDINGS.md`)

| # | Verified Finding (Recalculated from `data/raw/`) | Unweighted Mean | Pop.-Weighted Avg | Operational Implication |
| :-: | :--- | :---: | :---: | :--- |
| **1** | **32-Country ICU Surge (`Pre → Acute`)** | **72.31% → 81.81%** (`+9.51 pp`) | **69.40% → 79.05%** (`+9.65 pp`) | Erodes surge buffers past `85%` threshold |
| **2** | **ED 4-Hr Congestion Trough (`2022 Q3`)** | **64.64%** (`−16.45 pp` vs Pre) | **57.37%** (`2022 Q2`) | Peak congestion lags acute ICU wave |
| **3** | **UK vs. EU-10 Elective Waits** *(avg reg. medians)* | **UK `7.80→15.49w`** · **EU `19.20→11.49w`** | **UK `7.80→15.42w`** · **EU `22.93→12.53w`** | Persistent UK backlog divergence |
| **4** | **2024 Q4 Clinical Vacancy Gap** | **UK 13.59% vs. EU 7.16%** (`+6.43 pp`) | **UK 13.46% vs. EU 7.40%** (`+6.06 pp`) | Limits safe bed & theatre throughput |
| **5** | **Vacancy–Burnout Association (`n=1,484` Q4)** | **Pearson `r = +0.580`** ($r^2=0.336$) | *Observational (non-causal)* | Co-occurring workforce attrition risk |

*Independent Financial Context (`2024` Spend/Capita):* UK **\$5,307** vs. EU-10 **\$6,126** (`−$820` unweighted) | UK **\$5,276** vs. EU-10 **\$5,563** (`−$286` pop-weighted).

<!-- Speaker Note: Every single number on this slide reconciles identically across our Streamlit app, 4 executed notebooks, README, methodology, and KEY_FINDINGS.md. -->

---

## Slide 5 — The CareFlow Intelligence Solution

**More than a static dashboard — an integrated decision-support workflow:**
- **Diagnose** operational strain across 32 reference countries and 212 simulated regions via the **Project-Defined Operational Strain Index**.
- **Benchmark** any focus country against EU-10, OECD-21, or financing-model peers without conflating expenditure with resilience.
- **Connect** annual Q4 clinical vacancies and burnout strictly to matched Q4 emergency and elective indicators.
- **Simulate** physically bounded policy scenarios (`Ridge Regression, α = 1.5`) with honest out-of-sample validation and extrapolation guards.
- **Export** curated (`17-field`) or full merged (`35-field`) filtered slices for institutional reporting.

<!-- Speaker Note: CareFlow guides a healthcare authority from problem detection directly through peer comparison to bounded scenario testing. -->

---

## Slide 6 — Architecture & Six Clinical Modules

- **Clean Open-Source Architecture:** Python · Streamlit · Pandas · NumPy · Plotly (`application/data_loader.py` → `analytics.py` → `ui_components.py` → `app.py`) + 4 executed audit notebooks (`analysis/`).
- **CareFlow V2 Clinical UX (WCAG 2.2 AA Verified):** Light `#F5F8FA` / `#FFFFFF` clinical canvas, high-contrast typography (`#172B3A` `14.55:1`, `#405568` `7.73:1`, `13–30px` readable scale), Lucide/Material line icons, compact collapsible sidebar with `Reset Filters`.
- **Six Cohesive Modules:**
  1. **Executive Command** (KPIs, Insights, 32-Country Map, Phase Trends)
  2. **UK & Global Benchmarking** (5-Pillar Radar ex-Spend, Weighted vs. Unweighted Table)
  3. **Hospital Operations & Strain** (Overview, Strain Pressure, Trends, 212 Simulated Regions)
  4. **Workforce & Burnout** (Annual Q4 Overview, Vacancy–Burnout Scatter, Trends)
  5. **Disease Burden & Spend** (Crude vs. Age-Adjusted Burden, Independent Spend, Correlations)
  6. **What-If Simulator & Data** (Baseline, Bounded Controls, Validation Table, CSV Exports)

<!-- Speaker Note: Every foreground/background text pair in CareFlow V2 is mathematically verified above 5.35:1 contrast, and the modular star schema plugs into real facility feeds in Phase 2–3. -->

---

## Slide 7 — Innovation: Validated, Physically Bounded What-If Decision Support

Most hackathon simulators report misleading training $R^2$ and allow negative beds or >100% vacancies. CareFlow enforces strict ML discipline:

| Modelled Target (`Ridge, α = 1.5`, `n = 1,484`, `212` systems) | Training $R^2$ | 5-Fold GroupKFold (`system_id`) $R^2$ | GroupKFold RMSE | Chronological (`18–22→23–24`) $R^2$ |
| :--- | :---: | :---: | :---: | :---: |
| `ed_4hr_pct` | +0.468 | **+0.458** | **7.33 pp** | **+0.177** |
| `elective_wait_weeks` | +0.205 | **+0.194** | **4.18 wks** | **−0.003** |
| `icu_occupancy_pct` | +0.196 | **+0.181** | **7.06 pp** | **−0.072** |
| `readmission_30d_pct` | +0.020 | **−0.023** | **2.04 pp** | **+0.019** |

- **Zero System Leakage:** `GroupKFold` keeps all 7 annual observations of each health system in one fold.
- **Unclipped Negative $R^2$:** Transparently flags where linear levers lack generalisation (readmissions & post-pandemic regime shifts).
- **Physical Bounds & Extrapolation Alerts:** Sliders prevent negative capacity/staffing or invalid percentages and warn users whenever inputs exit observed Q4 training ranges.

<!-- Speaker Note: This level of validation honesty—showing GroupKFold, chronological holdout, training R², and extrapolation alerts side-by-side—is what separates an institutional decision tool from a toy demo. -->

---

## Slide 8 — Product Demonstration (Actual Application Captures)

**End-to-End Decision Scenario: Diagnosing & Exploring the UK's Post-Pandemic Wait & Vacancy Bottleneck**

- **Desktop Executive Command (`presentation/screenshots/01_executive_command_desktop.png`)**
- **UK & Global Benchmarking Radar (`presentation/screenshots/02_benchmarking_desktop.png`)**
- **Bounded What-If Simulator & Validation (`presentation/screenshots/03_what_if_simulator_desktop.png`)**
- **Responsive Mobile View (`presentation/screenshots/04_executive_command_mobile.png`)**

*Live walkthrough follows `presentation/DEMO_SCRIPT.md`: Problem Identification → Evidence → Peer Comparison → Bounded Scenario Exploration → Operational Implication.*

<!-- Speaker Note: Insert the four captured PNG screenshots from presentation/screenshots/ directly onto this slide in your final deck export (PowerPoint/Google Slides/Marp) before recording the <= 10 MB demo video. -->

---

## Slide 9 — Impact Assessment & 5-Phase Adoption Roadmap (`IMPACT_ASSESSMENT.md`)

- **Proposed Pilot Framework (Illustrative Benchmarks, Not Claimed Real-World Savings):**
  - *Operational Efficiency (Now):* Track ED 4-hr compliance, regional median elective waits, ICU surge corridor (`75–85%`), avoidable 30-day readmissions, prolonged LOS, clinical vacancies, and staff burnout.
  - *Direct Supplies & Waste (Phase 3 Post-Integration):* Track essential medicine stockout rate (`<2%` illustrative), expired medicine write-offs via FEFO alerts, and verified medical waste (`kg/bed-day`) & facility emissions baselines.
- **5-Phase Adoption Roadmap:**
  1. **Phase 1 (Current):** Historical regional benchmarking & Strain Index pilot.
  2. **Phase 2:** Connect real hospital EHR/ADT feeds, monthly RTT waiting lists & quarterly HR rosters.
  3. **Phase 3:** Integrate the **8 facility-level inventory, procurement & waste schemas**.
  4. **Phase 4:** Co-validate thresholds & causal evaluations with clinical leads and health authorities.
  5. **Phase 5:** Expand across multi-region networks & LMIC/OECD ministries of health.

<!-- Speaker Note: We distinguish clearly between what is measured today, what operational efficiencies are plausible, and what new data unlocks direct supply-chain and environmental tracking. -->

---

## Slide 10 — Scalability, Limitations & Conclusion

- **Built to Scale:** Schema-agnostic star model + lightweight open-source Python/Streamlit stack (zero proprietary BI lock-in), adaptable across trusts, ministries, and LMIC health systems subject to governance, privacy, and local validation.
- **Key Limitations Transparently Managed:**
  - Synthetic dataset ending `2024 Q4` (fictional 212 regions; no live feed).
  - Annual Q4 workforce frequency; crude vs. age-adjusted disease definitions; no direct inventory/waste/emissions records yet.
  - Observational Ridge scenarios are exploratory decision support, not causal forecasts.
- **Why Team 324's CareFlow Intelligence Stands Out:**
  - **100% verified numbers** across code, notebooks, and docs · **GroupKFold + chronological validation** · **WCAG 2.2 AA clinical V2 UX** · **honest SDG 3 & SDG 12 pathway**.

**Thank you — Team 324 · Questions & Live Exploration**
