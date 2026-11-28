# CareFlow Intelligence — Analytical & Statistical Methodology

> **Synthetic Dataset Disclaimer:** All performance, workforce, and health spending figures in this project are synthetic (simulated for training and analytics benchmarking; see `data/raw/DATA_DICTIONARY.md`). While anchored to realistic country scales, results must not be cited as real-world clinical or policy evidence.

---

## 1. Aggregation & Weighting Methodology

Each country is divided into 4, 8, or 12 fictional health system regions with unequal populations (`population_thousands`). Rolling up regional rates to country, income-group, or global cohorts uses **population-weighted averages** by default:

$$\bar{x}_g = \frac{\sum_{i \in g} w_i x_i}{\sum_{i \in g} w_i}, \qquad w_i = \text{population\_thousands}_i$$

Users can toggle to an **Unweighted Regional Mean** in the sidebar at any time to compare equal-region vs. population-weighted perspectives.

---

## 2. Composite CareFlow Operational Strain Index (0–100)

To provide a single comparable barometer of acute hospital operational pressure across countries, regions, and quarters, CareFlow Intelligence computes the **CareFlow Operational Strain Index** at the system-quarter grain (`n = 5,936`).

### Component Weights & Polarity

| Component | Raw Field | Direction of Strain | Weight |
| :--- | :--- | :--- | :---: |
| Intensive Care Pressure | `icu_occupancy_pct` | Higher = higher strain | **30%** |
| Emergency Access Deficit | `100 - ed_4hr_pct` | Higher miss rate = higher strain | **30%** |
| Planned Care Backlog | `elective_wait_weeks` | Longer median wait = higher strain | **25%** |
| Post-Discharge Rebound | `readmission_30d_pct` | Higher 30-day readmission = higher strain | **15%** |

### Normalization Formula
Each component $s_k$ is min-max scaled against the global 2nd and 98th percentiles ($P_2, P_{98}$) across all 5,936 region-quarters and clipped to $[0, 1]$ so extreme outliers do not compress the rest of the distribution:

$$\text{StrainIndex} = 100 \sum_{k=1}^{4} \alpha_k \cdot \text{clip}\!\left(\frac{s_k - P_{2}(s_k)}{P_{98}(s_k) - P_{2}(s_k)},\; 0,\; 1\right)$$

**Interpretation:** Higher values indicate greater combined acute, emergency, elective, and readmission pressure (e.g., in the dataset, UK rose from **33.8** Pre-Pandemic to **56.5** during Recovery and **50.5** Post-Pandemic, compared to **36.7** across ex-UK High-Income peers in 2024 Q4).

---

## 3. Pandemic Phase Comparison & Structural Scarring

Quarters follow the four scenario phases defined in `date.csv`:

| Phase | Quarters | Count |
| :--- | :--- | :---: |
| **Pre-Pandemic** | `2018 Q1 – 2020 Q1` | 9 |
| **Acute Pandemic** | `2020 Q2 – 2021 Q3` | 6 |
| **Recovery** | `2021 Q4 – 2022 Q4` | 5 |
| **Post-Pandemic** | `2023 Q1 – 2024 Q4` | 8 |

- **Acute Shock** $= \bar{x}_{\text{Acute}} - \bar{x}_{\text{Pre}}$
- **Structural Shift (Scarring / Recovery)** $= \bar{x}_{\text{Post}} - \bar{x}_{\text{Pre}}$

---

## 4. Six-Dimension Peer Resilience Radar

In Tab 2 (*UK & Global Benchmarking*), each country is scored `0–100` (higher = stronger performance) across six balanced pillars normalized across all 32 countries over the selected time window:

1. **Emergency & Elective Access**: 50% `ed_4hr_pct` (+) + 50% `elective_wait_weeks` (−)
2. **Hospital Capacity**: 50% `beds_per_1000` (+) + 50% `icu_occupancy_pct` (−)
3. **Clinical Quality**: 50% `readmission_30d_pct` (−) + 50% `excess_mortality_per_100k` (−)
4. **Workforce Density**: 50% `doctors_per_1000` (+) + 50% `nurses_per_1000` (+)
5. **Workforce Wellbeing**: 50% `burnout_index` (−) + 50% `vacancy_rate_pct` (−)
6. **Spending Investment**: 100% `health_spend_per_capita_usd` (+)

---

## 5. What-If Policy Simulator (Regularized Linear Model)

The Tab 6 simulator estimates associative shifts from a country's **2024 Q4 baseline** when adjusting six operational/workforce levers (`beds_per_1000`, `doctors_per_1000`, `nurses_per_1000`, `vacancy_rate_pct`, `burnout_index`, and $\ln(1 + \text{health\_spend\_per\_capita\_usd})$).

- **Estimation**: Standardized Ridge regression ($\lambda = 1.5$, unpenalized intercept) fitted on the integrated Q4 dataset (`n = 1,484` region-years).
- **Delta Application**: Standardized slopes are converted back to raw-unit marginal slopes $\hat{\beta}_j$ and applied as $\hat{y}_{\text{sim}} = \text{clip}(y_{\text{base}} + \sum_j \hat{\beta}_j \Delta x_j)$.
- **5-Fold Cross-Validation Performance** (verified in `analysis/03_workforce_crisis_and_operational_strain.ipynb`):

| Simulated Target | 5-Fold CV $R^2$ | 5-Fold CV RMSE | Strongest Bivariate Correlates ($r$) |
| :--- | :---: | :---: | :--- |
| `ed_4hr_pct` | **0.455** | 7.34 pp | `vacancy_rate_pct` (−0.43), `burnout_index` (−0.43), `nurses_per_1000` (+0.39) |
| `elective_wait_weeks` | **0.192** | 4.15 wks | `health_spend` (−0.33), `vacancy_rate_pct` (+0.30), `burnout_index` (+0.29) |
| `icu_occupancy_pct` | **0.175** | 7.05 pp | `doctors_per_1000` (+0.36), `nurses_per_1000` (+0.16), `burnout_index` (+0.15) |
| `readmission_30d_pct` | **−0.001** | 2.01 pp | Weak linear signal across all levers (reported transparently in-app) |

> **Causal Caveat:** The simulator reflects statistical associations within the synthetic panel and is intended for directional scenario exploration, not causal clinical forecasting.

---

## 6. Value-for-Money Spend Efficiency Gap

In `analysis/04_disease_burden_mortality_and_spend_efficiency.ipynb`, Post-Pandemic Strain Index is regressed against $\ln(1 + \text{health\_spend\_per\_capita\_usd})$ across the 32 countries:

$$\text{Efficiency Gap}_c = \widehat{\text{Strain}}_c(\text{Spend}_c) - \text{Strain}_c$$

Positive gaps indicate systems achieving **lower operational strain than expected** for their spending tier (e.g., Finland `+10.6`, New Zealand `+8.7`, Canada `+8.5`); negative gaps indicate **higher strain than spend predicts** (e.g., Brazil `−14.7`, South Korea `−12.5`, Australia `−10.0`, France `−8.8`, United Kingdom `−8.8`).

---

## 7. Key Methodological & Epidemiological Caveats

1. **Crude vs. Age-Adjusted Rates**: `mortality_per_1000`, `excess_mortality_per_100k`, `cardiovascular_prevalence_pct`, and `cancer_incidence_per_100k` are **crude all-age rates** — aging high-income nations naturally record higher values. Only `diabetes_prevalence_pct` (adults 20–79) is age-adjusted.
2. **Single-Country WHO Regions**: Eastern Mediterranean Region contains only **Egypt**, and South-East Asia Region contains only **India**; their regional averages equal a single country.
3. **No Urban/Rural Gradient**: `area_type` (`Metropolitan`, `Urban`, `Mixed`, `Rural`) partitions regional population and hospital counts only; rates carry no urban/rural gradient (verified empirically in Notebook 01).
4. **No Winter Seasonality**: Quarterly time series omit seasonal winter spikes by design; quarter-to-quarter movement reflects secular trends and pandemic phases.
