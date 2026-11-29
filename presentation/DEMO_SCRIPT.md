# CareFlow Intelligence — Demo Walkthrough Script & Judge Q&A

> **Organiser Time-Limit Note:** The PRD references a **2-minute** demo while hackathon rounds sometimes allow **3 or 5 minutes**. **Confirm the official organiser's time limit before presenting** and select the matching script below (2-minute core script, 3-minute standard script, or 5-minute deep dive).

## Pre-Demo Checklist
1. From `CareFlow-Intelligence/`, start Streamlit:
   ```powershell
   python -m streamlit run application/app.py --server.port 8501
   ```
2. Open `http://localhost:8501` in full-screen browser mode.
3. Verify default state: `All 32 Dataset Countries`, `2018 Q1 – 2024 Q4` (latest available period: `2024 Q4`), `Population-Weighted Regional Average = ON`, on **📊 Executive Command**.

---

## Option A — 2-Minute Tight Demo Script (Confirm if Organiser Limit = 2 Min)

### 0:00 – 0:30 | Executive Command & SDG 12 Scope
- **Show**: Hero banner (`32 Reference Countries · 212 Simulated Regions · Latest: 2024 Q4 · SDG 12`), SDG 12 notice, 6 KPI cards, and the **32-Country Comparative Healthcare Map**.
- **Say**: *"CareFlow Intelligence analyses historical and simulated healthcare records across 32 reference countries through 2024 Q4. We support SDG 12 through operational resource-efficiency proxies—avoidable readmissions, length of stay, ED delays, capacity pressure, and workforce strain—while clearly noting the dataset does not directly measure physical waste or emissions."*

### 0:30 – 1:05 | UK Benchmarking & Hospital Operations
- **Action**: Click **🇬🇧 UK & Global Benchmarking** → show the **5-Pillar Relative Comparison Radar** (pointing out spending is excluded and shown separately) and the UK vs. peer trajectory.
- **Say**: *"UK regional median elective waits doubled from 7.8 weeks in 2019 to 15.5 weeks in 2024, while EU-10 peers cut waits from 19.2 weeks in 2021 down to 11.5 weeks. Meanwhile, we toggle seamlessly between population-weighted regional averages and unweighted regional means."*

### 1:05 – 1:30 | Workforce & Disease Rigor
- **Action**: Click **👩‍⚕️ Workforce & Burnout** → point to the annual Q4 survey notice and `r = +0.580` vacancy–burnout observational association. Click **🧬 Disease Burden & Spend** → point to the crude vs. age-adjusted indicator definitions.
- **Say**: *"Matching annual Q4 staff surveys shows UK vacancies at 13.5%–13.6% in 2024—nearly double the EU-10's 7.2%–7.4%—and a +0.580 observational association between vacancies and burnout. On disease burden, we clearly separate age-adjusted diabetes from crude all-age CVD and cancer rates."*

### 1:30 – 2:00 | Bounded What-If Simulator & Transparent Validation
- **Action**: Click **🎛️ What-If Simulator & Data** (`United Kingdom`, 2024 Q4 baseline) → adjust `Δ Vacancy Rate` and `Δ Burnout Index` → point to the **Ridge ($\alpha = 1.5$)** validation table (`GroupKFold R²`, `Chronological R²`, `Training R²`) and the **Curated (17-field)** vs. **Full Merged (35-field)** CSV export options.
- **Say**: *"Our What-If scenario simulator enforces physical bounds, flags out-of-range extrapolations, and reports 5-fold GroupKFold by `system_id` alongside chronological validation—honestly preserving negative R² where linear levers lack signal—so decision-makers see exploratory scenario estimates with full scientific transparency."*

---

## Option B — 3-Minute Standard Demo Walkthrough

- **0:00 – 0:40 | Tab 1 (Executive Command)**: Highlight historical scope (`2018 Q1–2024 Q4`), SDG 12 operational proxy disclaimer, 6 KPIs, 4 dynamic insights, **32-Country Comparative Healthcare Map**, and pandemic-phase trajectories (noting ICU occupancy rose from `72.31%` to `81.81%` unweighted / `69.40%` to `79.05%` pop-weighted, and ED 4-hr hit its unweighted trough of `64.64%` in `2022 Q3`).
- **0:40 – 1:20 | Tab 2 (UK & Global Benchmarking)**: Walk through the **5-Pillar Relative Comparison Profile** (explaining why expenditure is excluded and displayed independently), expand the *Weighted vs. Unweighted* comparison table, and show the Pre- vs. Post-Pandemic elective wait shift (UK `7.80 → 15.49 wks` unw / `15.42` pop-w vs. EU-10 `19.20 → 11.49 wks` unw / `22.93 → 12.53` pop-w).
- **1:20 – 1:50 | Tab 3 (Hospital Operations & Strain)**: Open the **Project-Defined Operational Strain Index** explainer (explicitly not a clinically validated risk score), show the ICU vs. ED quadrant, and drill into UK's 12 simulated regions (noting synthetic identifiers).
- **1:50 – 2:25 | Tab 4 & Tab 5 (Workforce + Disease Burden & Spend)**: Show annual Q4 frequency notice, `r = +0.580` vacancy–burnout observational association, UK vs. EU-10 2024 vacancies (`13.59%` vs. `7.16%` unw; `13.46%` vs. `7.40%` pop-w), independent spend frontier (2024 UK `\$5,307` vs. EU-10 `\$6,126` unw / `\$5,276` vs. `\$5,563` pop-w), and crude vs. age-adjusted disease definitions + cancer screening/reporting caveat.
- **2:25 – 3:00 | Tab 6 (What-If Simulator & Data Export)**: Demonstrate bounded sliders, trigger an extrapolation warning intentionally to show input validation, highlight `Ridge (α = 1.5)` **GroupKFold (`system_id`)** vs. **Chronological** vs. **Training $R^2$**, and show both **Curated (17-field)** and **Full Merged (35-field)** CSV exports.

---

## Option C — 5-Minute Extended Deep Dive

Add these two interactions onto the 3-minute script:
1. **Sidebar Preset & Aggregation Comparison (+1 min)**: Switch preset to `EU Members + UK (11)` and toggle **Population-Weighted Regional Average** off/on to show why labelling "population-weighted average of regional medians" accurately matters.
2. **Reproducible Audit Trail (+1 min)**: Reference the 4 executed notebooks in `analysis/` (`01` through `04`) verifying zero missing values, flat simulated `area_type` rates, GroupKFold zero-leakage assertions, and full provenance of every statistic.

---

## Judge Q&A Cheat Sheet

| Likely Judge Question | Audited, Data-Backed Answer |
| :--- | :--- |
| **"How does this align with SDG 12 if you don't measure medical waste?"** | We explicitly state in the app and docs that the dataset does not measure physical waste, medicine expiry, procurement volumes, or carbon emissions. CareFlow supports SDG 12 through **operational resource-efficiency proxies**: avoidable 30-day readmissions (`~13.2%–13.7%`), prolonged LOS (`~7.2–7.3 days`), ED delays, capacity pressure, workforce burnout, and expenditure. |
| **"How did you validate the What-If Ridge model?"** | Standardised Ridge Regression (`α = 1.5`) evaluated with **5-Fold GroupKFold by `system_id`** (zero health-system leakage across folds) plus **Chronological Holdout (`2018–2022 → 2023–2024`)**, separated from in-sample Training $R^2$. On GroupKFold, `ed_4hr_pct` scores $R^2 = +0.458$ (RMSE `7.33 pp`), `elective_wait_weeks` `+0.194`, `icu_occupancy_pct` `+0.181`, and `readmission_30d_pct` `−0.023` (preserved unclipped). |
| **"Why did you remove spending from the resilience radar?"** | Higher spending does not guarantee higher performance or resilience. Removing it gives a defensible 5-pillar operational/clinical/workforce radar while presenting expenditure independently as a financial indicator. |
| **"Can users break the simulator with negative beds or 150% vacancies?"** | No — sliders dynamically enforce physical non-negativity and `0–100%` bounds, `predict_what_if()` double-checks physical limits on inputs and outputs, and any scenario exiting the observed Q4 training range triggers a prominent extrapolation warning. |
| **"Are these true national medians or real regions?"** | Neither — we explicitly label rollups of `elective_wait_weeks` as *population-weighted averages of regional median waiting times* (or unweighted means of regional medians), and clearly mark all 212 regions (`GBR-R01`, etc.) as simulated identifiers rather than real administrative boundaries. |
