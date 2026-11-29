# CareFlow Intelligence — Analytical & Statistical Methodology

> **Historical & Synthetic Data Notice:** This platform analyses historical and simulated records covering **32 reference countries** and **212 simulated regional health systems** from **2018 Q1 to 2024 Q4** (latest available reporting period: **2024 Q4**; see `data/raw/DATA_DICTIONARY.md`). It does not monitor live hospital conditions, and synthetic values must not be cited as real-world clinical or policy evidence.

> **SDG 12 Scope Disclaimer:** CareFlow Intelligence supports **SDG 12 (Responsible Consumption & Production)** through healthcare operational efficiency and resource-use decision support (tracking operational proxies: avoidable 30-day readmissions, prolonged length of stay, ED delays, ICU capacity pressure, workforce shortages/burnout, and expenditure). **The supplied dataset does not directly measure physical medical waste, medicine expiry, procurement volumes or carbon emissions.**

---

## 1. Aggregation & Population Weighting

Each of the 32 countries is partitioned into 4, 8, or 12 simulated health system regions with unequal synthetic populations (`population_thousands`). CareFlow supports both:
- **Population-Weighted Regional Average** (default):
  $$\bar{x}_g = \frac{\sum_{i \in g} w_i x_i}{\sum_{i \in g} w_i}, \qquad w_i = \text{population\_thousands}_i$$
- **Unweighted Regional Mean**: simple arithmetic mean across regional records in group $g$.

**Important Statistical Caveats:**
1. **`elective_wait_weeks` represents a regional median.** A population-weighted average of regional medians is a *population-weighted average of regional median waiting times* — it is **not** mathematically equivalent to a true national patient-level median.
2. **Weighted regional rates do not recreate pooled patient-level statistics**, because true denominator volumes (e.g., total ED attendances, total discharges, or total ICU bed-days) are not provided in the dataset.
3. Missing values are excluded per column from both numerator and weight denominator inside `aggregate_metrics()`.

---

## 2. Project-Defined Operational Strain Index (0–100)

The **Project-Defined Operational Strain Index** is a comparative decision-support composite (**not a clinically validated healthcare risk score**). **Higher values indicate greater combined operational strain.**

| Component | Source Field | Strain Direction | Weight |
| :--- | :--- | :--- | :---: |
| Intensive Care Pressure | `icu_occupancy_pct` | Higher occupancy = higher strain | **30%** |
| Emergency Access Deficit | `100 - ed_4hr_pct` | Higher 4-hr miss rate = higher strain | **30%** |
| Planned Care Backlog | `elective_wait_weeks` | Longer regional median wait = higher strain | **25%** |
| Post-Discharge Rebound | `readmission_30d_pct` | Higher 30-day readmission = higher strain | **15%** |

Each component $s_k$ is min-max scaled against its 2nd and 98th percentiles ($P_2, P_{98}$) across all `5,936` simulated region-quarters and clipped to $[0, 1]$:

$$\text{StrainIndex} = 100 \sum_{k=1}^{4} \alpha_k \cdot \text{clip}\!\left(\frac{s_k - P_2(s_k)}{P_{98}(s_k) - P_2(s_k)},\; 0,\; 1\right)$$

---

## 3. Five-Pillar Relative Comparison Radar

In Tab 2 (*UK & Global Benchmarking*), the radar chart is a **project-defined relative comparison tool** (not an absolute international standard or clinically validated resilience score). Scores (`0–100`, higher = more favourable) are min-max normalised across all **32 reference countries** over the **selected reporting period**:

1. **Emergency & Elective Access**: 50% `ed_4hr_pct` (higher favourable) + 50% `elective_wait_weeks` (lower favourable)
2. **Hospital Capacity**: 50% `beds_per_1000` (higher favourable) + 50% `icu_occupancy_pct` (lower favourable)
3. **Clinical Quality**: 50% `readmission_30d_pct` (lower favourable) + 50% `excess_mortality_per_100k` (lower favourable)
4. **Workforce Density**: 50% `doctors_per_1000` (higher favourable) + 50% `nurses_per_1000` (higher favourable)
5. **Workforce Wellbeing**: 50% `burnout_index` (lower favourable) + 50% `vacancy_rate_pct` (lower favourable)

**Why Healthcare Spending Is Excluded:** `health_spend_per_capita_usd` is intentionally excluded from the radar because higher spending does not automatically indicate higher performance, efficiency, or resilience. Expenditure is presented separately as an independent financial indicator.

---

## 4. What-If Scenario Simulator: Ridge Regression ($\alpha = 1.5$) & Validation

### Model Specification
- **Model Type**: Standardised Ridge Regression (`RIDGE_ALPHA = 1.5`, L2 penalty applied to standardised feature slopes; intercept unpenalised) implemented in `application/analytics.py` (`fit_what_if_models()`).
- **Training Sample**: Integrated annual Q4 dataset (`n = 1,484` observations across `212` simulated health systems, `2018–2024 Q4`).
- **Levers (6 features)**: `beds_per_1000`, `doctors_per_1000`, `nurses_per_1000`, `vacancy_rate_pct`, `burnout_index`, and $\ln(1 + \text{health\_spend\_per\_capita\_usd})$.
- **Scenario Anchor**: Marginal raw-unit slopes are applied to a country's available **2024 Q4** baseline.

### Validation Results (Training vs. GroupKFold vs. Chronological Holdout)

To prevent health-system leakage and clearly separate in-sample fit from out-of-sample generalisation, every target is evaluated with three distinct procedures (negative $R^2$ values are preserved unclipped):

1. **5-Fold GroupKFold (grouped by `system_id`)**: All 7 annual observations of each health system stay in a single fold (zero system overlap between training and validation folds), testing unseen-system generalisation.
2. **Chronological Holdout (`Train 2018–2022 → Test 2023–2024`)**: Tests temporal generalisation into post-pandemic periods.
3. **Training (In-Sample)**: Reported separately for transparency; never labelled as cross-validation performance.

| Modelled Target | Training $R^2$ (In-Sample) | Training RMSE | 5-Fold GroupKFold $R^2$ | GroupKFold RMSE | Chronological $R^2$ (`18–22→23–24`) | Chronological RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `ed_4hr_pct` | +0.468 | 7.26 pp | **+0.458** | **7.33 pp** | **+0.177** | **7.16 pp** |
| `elective_wait_weeks` | +0.205 | 4.16 wks | **+0.194** | **4.18 wks** | **−0.003** | **3.43 wks** |
| `icu_occupancy_pct` | +0.196 | 6.99 pp | **+0.181** | **7.06 pp** | **−0.072** | **7.12 pp** |
| `readmission_30d_pct` | +0.020 | 1.99 pp | **−0.023** | **2.04 pp** | **+0.019** | **1.96 pp** |

### Physical Bounds, Extrapolation Detection & Limitations
- **Physical Input Constraints**: Sliders and `predict_what_if()` prevent negative beds/doctors/nurses/spending and constrain vacancy rate and burnout index to `[0, 100]`. Output percentages are bounded to `[0, 100]` and elective waits to `>= 0`.
- **Extrapolation Warnings**: Observed Q4 training ranges (`beds: 0.24–14.48`, `doctors: 0.05–6.17`, `nurses: 0.54–21.06`, `vacancy: 2.8–25.6%`, `burnout: 48.1–86.2`, `spend: $23–$13,988`) are checked on every run; inputs outside `[min, max]` trigger a prominent extrapolation warning.
- **Scenario Interpretation**: *Scenario estimates are generated from historical observational relationships. They are exploratory decision-support outputs, not causal estimates or guaranteed future outcomes.* Negative validation $R^2$ values demonstrate that linear levers do not reliably predict 30-day readmissions across systems or elective waits/ICU occupancy across post-pandemic regime shifts.

---

## 5. Audited Headline Findings & Provenance (Weighted vs. Unweighted)

All headline statistics below were independently recalculated directly from `data/raw/` (`analysis/01`–`04`):

| Finding | Source & Filter | Unweighted Regional Mean | Pop.-Weighted Regional Avg |
| :--- | :--- | :---: | :---: |
| **32-Country ICU Occupancy (Pre vs. Acute)** | `fact_health_performance` (`Pre-Pandemic` vs. `Acute Pandemic`) | **72.31% → 81.81%** | **69.40% → 79.05%** |
| **32-Country ED 4-Hr Lowest Quarter** | `fact_health_performance` (all 28 quarters) | **64.64%** (`2022 Q3`) | **57.37%** (`2022 Q2`; `58.80%` in `2022 Q3`) |
| **UK Elective Wait (2019 vs. 2024)** | `fact_health_performance` (`iso3='GBR'`, avg of regional medians) | **7.80 → 15.49 wks** | **7.80 → 15.42 wks** |
| **EU-10 Elective Wait (2021 vs. 2024)** | `fact_health_performance` (`is_eu_member=TRUE`, avg of regional medians) | **19.20 → 11.49 wks** | **22.93 → 12.53 wks** |
| **Vacancy–Burnout Association** | `workforce` (all `1,484` annual Q4 region-years, 2018–2024) | **r = +0.580** (`0.5798`, $r^2 = 0.336$) — *observational association, not causal* | — |
| **2024 Q4 Clinical Vacancy Rate (UK vs. EU-10)** | `workforce` (`survey_year=2024`) | **UK 13.59% vs. EU 7.16%** | **UK 13.46% vs. EU 7.40%** |
| **2024 Health Spend/Capita (UK vs. EU-10)** | `fact_health_performance` (`year=2024`) | **UK \$5,307 vs. EU \$6,126** | **UK \$5,276 vs. EU \$5,563** |
| **30-Day Readmission Rate (2018–2024 / 2024 UK / 2024 EU)** | `fact_health_performance` | **13.24% / 12.85% / 13.25%** | **13.68% / 12.79% / 13.31%** |
| **Average Length of Stay (2018–2024 / 2024 UK / 2024 EU)** | `fact_health_performance` | **7.33 / 7.00 / 7.24 days** | **7.16 / 6.98 / 8.19 days** |

---

## 6. Epidemiological & Structural Caveats

1. **Annual vs. Quarterly Frequency**: `workforce.csv` contains **annual Q4 observations** (`1/year`), whereas `fact_health_performance.csv` is quarterly (`4/year`). All workforce-to-performance analyses match strictly on Q4 quarters.
2. **Crude vs. Age-Adjusted Disease Indicators**:
   - `cardiovascular_prevalence_pct`, `cancer_incidence_per_100k`, `mortality_per_1000`, and `excess_mortality_per_100k` are **crude all-age rates** (older populations show higher levels).
   - `diabetes_prevalence_pct` is **age-adjusted (adults 20–79)** and must not be equated directly with crude rates.
   - `cancer_incidence_per_100k` reflects population age, screening coverage, diagnostic capacity, and registry reporting — higher recorded incidence does not necessarily mean higher underlying biological risk.
3. **Dataset Coverage & Fictional Geography**: Covers **32 reference countries** (Eastern Mediterranean = Egypt only; South-East Asia = India only) and **212 simulated regions** (fictional identifiers with flat urban/rural rates).
