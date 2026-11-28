# CareFlow Intelligence — Live Demo Script & Judge Q&A

## Pre-Demo Checklist
1. From `CareFlow-Intelligence/`, start the server:
   ```powershell
   python -m streamlit run application/app.py --server.port 8501
   ```
2. Open `http://localhost:8501` in full-screen browser mode.
3. Confirm default state: `All 32 Countries`, `2018 Q1 – 2024 Q4`, `Population-Weighted Averages = ON`, landing on **📊 Executive Command**.

---

## 3-Minute Fast Pitch Demo Walkthrough

### 0:00 – 0:35 | Executive Command (Macro Situational Awareness)
- **Show**: Hero banner (`32 Countries · 212 Regions · 28 Quarters · 4,929.5M Population`), 6 KPI cards with Pre-Pandemic deltas, and 4 automated insight cards.
- **Say**: *"CareFlow Intelligence integrates 5 star-schema tables—5,936 quarterly hospital records and 1,484 annual staff surveys—into one live command center. Notice the automated insights immediately flag Brazil as highest current strain, Norway as most resilient, and a +3.2-week global post-pandemic elective wait shift."*
- **Action**: Hover over the **Global Distribution Choropleth** (United Kingdom, Norway, Brazil), then scroll briefly to the **Pandemic Phase Trajectory** charts showing shaded `Pre`, `Acute`, `Recov.`, and `Post` bands.

### 0:35 – 1:15 | UK & Global Benchmarking (The Scarring Story)
- **Action**: Click **🇬🇧 UK & Global Benchmarking** (defaults to `United Kingdom` vs. `Same Income Group`).
- **Show**: 6-Dimension Resilience Radar + UK vs. Peer Trajectory + Pre- vs. Post-Pandemic Dumbbell.
- **Say**: *"Look at the United Kingdom against High-Income peers. While ICU occupancy normalized after the acute wave, UK elective waits nearly doubled—from 7.9 weeks pre-pandemic to 15.5 weeks post-pandemic—and our CareFlow Strain Index jumped +16.7 points, the second-largest structural scarring jump globally after France. Meanwhile, Beveridge peers like Finland and New Zealand kept waitlists nearly flat."*

### 1:15 – 1:50 | Hospital Operations & Regional Drill-Down
- **Action**: Click **🏥 Hospital Operations & Strain**.
- **Show**: ICU vs. ED 4-Hr quadrant (`85% ICU` & `76% ED` threshold lines), then scroll to the **United Kingdom 12-Region Heatmap (`GBR-R01`–`GBR-R12`)**.
- **Say**: *"Executives don't manage country averages—they manage health regions. CareFlow drills down into all 212 regions so leaders can pinpoint exactly which sub-systems face compounding ICU, ED, and elective backlog strain."*

### 1:50 – 2:25 | Workforce & Burnout + Disease Burden & Spend
- **Action**: Click **👩‍⚕️ Workforce & Burnout** → point to the Burnout vs. ED 4-Hr scatter (`r = -0.43`) and Foreign-Trained Doctor Reliance ranking (`UK ~29.6%`).
- **Action**: Briefly click **🧬 Disease Burden & Spend** → point out the log-spend frontier and the explicit crude vs. age-adjusted disclaimer.
- **Say**: *"Joining annual Q4 staff surveys with hospital outcomes reveals why recovery stalled: vacancy rate and staff burnout both correlate at r = -0.43 with ED 4-hour compliance. And on our spend frontier, Finland and New Zealand achieve far lower strain per dollar than higher-spending peers."*

### 2:25 – 3:00 | What-If Policy Simulator & Data Export
- **Action**: Click **🎛️ What-If Simulator & Data** (target: `United Kingdom`). Drag `Δ Clinical Vacancy Rate` to `-5.0 pp` and `Δ Staff Burnout Index` to `-10 pts`.
- **Show**: Live projected gains in `ED 4-Hr %` and `Elective Wait`, model $R^2$ transparency table, and one-click CSV download + embedded Data Dictionary.
- **Say**: *"Finally, decision-makers can test capacity, staffing, and burnout levers directly against any country's 2024 Q4 baseline—backed by 5-fold cross-validated Ridge regression—and export any filtered slice for downstream reporting."*

---

## Extended 5-Minute Talking Points (If Time Permits)
- **Sidebar Preset Demo**: Switch `Quick Country Preset` to **G7 + Nordic Benchmark (11)** and toggle **Population-Weighted Averages** off/on to demonstrate how weighting prevents populous nations (e.g., US, India, China) from masking smaller Nordic systems.
- **Notebook Audit Trail**: Mention the 4 executed Jupyter notebooks in `analysis/` that verify zero nulls, zero broken foreign keys, flat `area_type` rates, and 5-fold CV metrics.

---

## Judge Q&A Cheat Sheet

| Likely Judge Question | Data-Backed Answer |
| :--- | :--- |
| **"Isn't this synthetic data?"** | Yes — we prominently disclose the synthetic nature in the app banner, docs, and notebooks, and adhere strictly to `DATA_DICTIONARY.md` caveats (crude vs. age-adjusted rates, single-country WHO regions, no urban/rural rate gradient). The architecture is plug-and-play for live NHS/OECD/WHO feeds. |
| **"How did you construct the Strain Index?"** | 2nd–98th percentile min-max scaling across all 5,936 region-quarters: 30% ICU occupancy, 30% ED 4-hr miss rate (`100 - ed_4hr_pct`), 25% elective wait weeks, 15% 30-day readmissions. Full formula is in `documentation/METHODOLOGY.md`. |
| **"How accurate is the What-If Simulator?"** | We ran 5-fold CV in Notebook 03: `ed_4hr_pct` achieves $R^2 = 0.455$, `elective_wait_weeks` $0.192$, `icu_occupancy_pct` $0.175$, while `readmission_30d_pct` has near-zero linear predictability ($R^2 \approx 0$). We display $R^2$ directly in the app and frame outputs as directional associations, not causal forecasts. |
| **"Why population-weighted averages?"** | Regions within each country have unequal populations (`population_thousands`). Weighting reflects patient-level reality, and our sidebar toggle lets analysts compare unweighted means in one click. |
