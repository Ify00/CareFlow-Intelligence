# CareFlow Intelligence — Authoritative Key Quantitative Findings

**Team:** Team 324 — 10Alytics Global Hackathon 2026 (Track 1)  
**Status:** Authoritative Reference (recalculated directly from `data/raw/` CSVs; aligned across application, notebooks, README, methodology, pitch deck, and demo script)  
**Data Coverage:** 32 reference countries · 212 simulated regional health systems · 28 quarters (`2018 Q1 – 2024 Q4`; latest available reporting period: **2024 Q4**)

> **Synthetic Dataset & Aggregation Notice:** All performance, workforce, and expenditure values are simulated and anchored to realistic country scales (`data/raw/DATA_DICTIONARY.md`). Both **Unweighted Regional Means** and **Population-Weighted Regional Averages** (weighted by `population_thousands`) are reported below. Population-weighted averages of regional medians (`elective_wait_weeks`) are **not** true national patient-level medians, and weighted regional rates do not recreate pooled patient-level statistics. Do not cite these figures as real-world clinical evidence.

---

## Summary Table of Verified Headline Findings

| # | Headline Finding | Unweighted Regional Mean | Pop.-Weighted Regional Avg | Sample Size (`n`) | Source Table |
| :-: | :--- | :---: | :---: | :---: | :--- |
| **1** | **ICU Occupancy Surge (Pre-Pandemic → Acute Pandemic)** | **72.31% → 81.81%** (`+9.51 pp`) | **69.40% → 79.05%** (`+9.65 pp`) | `1,908` vs `1,272` region-qtrs | `fact_health_performance.csv` |
| **2** | **ED 4-Hour Compliance Trough & Incomplete Recovery** | **81.09%** Pre → **64.64%** (`2022 Q3`, `−16.45 pp`) → **72.20%** (`2024 Q4`) | **57.37%** (`2022 Q2`) · **58.80%** (`2022 Q3`) | `1,908` Pre · `212` per qtr | `fact_health_performance.csv` |
| **3** | **UK vs. EU-10 Elective Waiting Divergence** *(avg of regional medians)* | **EU-10:** `19.20 → 11.49 wks` (`−7.71 wks`, `2021→2024`) · **UK:** `7.80 → 15.49 wks` (`+7.70 wks`, `2019→2024`) | **EU-10:** `22.93 → 12.53 wks` · **UK:** `7.80 → 15.42 wks` | EU `320`/yr · UK `48`/yr | `fact_health_performance.csv` |
| **4** | **UK vs. EU-10 Clinical Vacancy Gap (2024 Q4)** | **UK 13.59% vs. EU-10 7.16%** (`+6.43 pp`) | **UK 13.46% vs. EU-10 7.40%** (`+6.06 pp`) | UK `12` · EU `80` regions | `workforce.csv` |
| **5** | **Vacancy–Burnout Observational Association (Annual Q4)** | **Pearson `r = +0.580`** (`0.5798`, $r^2 = 0.3362$) — *association, not causal* | — | `1,484` Q4 region-years | `workforce.csv` |
| **Ref.** | **2024 UK vs. EU-10 Spend / Capita** *(Independent Financial Context)* | **UK \$5,307 vs. EU-10 \$6,126** (`−$820`) | **UK \$5,276 vs. EU-10 \$5,563** (`−$286`) | UK `48` · EU `320` region-qtrs | `fact_health_performance.csv` |

---

## Finding 1 — Acute Pandemic ICU Capacity Compression (+9.5 to +9.7 pp)

- **Metric & Units:** `icu_occupancy_pct` (percent of ICU beds occupied per quarter).
- **Comparison Groups & Period:** All 32 reference countries (212 simulated regions); `Pre-Pandemic` (`2018 Q1 – 2020 Q1`, 9 quarters) vs. `Acute Pandemic` (`2020 Q2 – 2021 Q3`, 6 quarters).
- **Calculation & Result:**
  - Unweighted regional mean: **72.31%** (`n = 1,908`) → **81.81%** (`n = 1,272`), change **`+9.51 pp`** (returning to `72.15%` in `Post-Pandemic`, `2023 Q1 – 2024 Q4`, `n = 1,696`).
  - Population-weighted regional average: **69.40%** → **79.05%**, change **`+9.65 pp`** (`69.58%` in `Post-Pandemic`).
- **Source & Limitation:** `fact_health_performance.csv` joined with `date.csv` and `health_system.csv`. Quarterly series contain no winter seasonality by design; weighted regional rates do not recreate pooled bed-day denominators.
- **Operational Answer (5 Questions):**
  1. *What happened?* Average ICU bed occupancy surged sharply across the 32-country dataset when COVID-19 struck.
  2. *How much did it change?* `+9.51 pp` unweighted (`+9.65 pp` population-weighted), pushing numerous high-income systems past the `85%` operational pressure threshold (e.g., UK averaged `89.03%` during Acute Pandemic).
  3. *When did it happen?* Between `2020 Q2` and `2021 Q3`, before returning near pre-pandemic levels by `2023–2024`.
  4. *Why does it matter operationally?* Sustained ICU occupancy above `85%` leaves minimal surge buffer, forcing elective cancellations and emergency-department boarding.
  5. *What decision could a healthcare authority investigate?* Establishing tiered ICU surge-bed protocols and regional step-down transfer agreements triggered once occupancy crosses `80%`.

---

## Finding 2 — Post-Peak Emergency Department Congestion Trough (64.64% in 2022 Q3)

- **Metric & Units:** `ed_4hr_pct` (percentage of ED patients admitted, transferred, or discharged within 4 hours).
- **Comparison Groups & Period:** All 32 reference countries (212 simulated regions); `Pre-Pandemic` (`2018 Q1 – 2020 Q1`) vs. quarterly trough (`2022 Q3`) and `2024 Q4`.
- **Calculation & Result:**
  - Unweighted regional mean: fell from **81.09%** (`Pre-Pandemic`, `n = 1,908`) by **`−16.45 pp`** to a minimum of **64.64%** in **`2022 Q3`** (`n = 212`), recovering only partially to **72.20%** in `2024 Q4` (`n = 212`).
  - Population-weighted regional average: reached a low of **57.37%** in `2022 Q2` (`58.80%` in `2022 Q3`, `66.3%` in `2024 Q4`).
- **Source & Limitation:** `fact_health_performance.csv` + `date.csv`. Differences between unweighted and population-weighted troughs reflect large lower-middle-income populations (India, Nigeria) in the 32-country cohort.
- **Operational Answer (5 Questions):**
  1. *What happened?* Emergency department 4-hour compliance deteriorated **after** the acute ICU wave subsided, reaching its worst point during the `Recovery` phase.
  2. *How much did it change?* `−16.45 pp` from pre-pandemic baseline to the `2022 Q3` unweighted trough, remaining `~8.9 pp` below pre-pandemic levels by `2024 Q4`.
  3. *When did it happen?* Lowest unweighted quarter in `2022 Q3` (Recovery phase), with incomplete recovery through `2024 Q4`.
  4. *Why does it matter operationally?* Prolonged ED waits signal downstream inpatient discharge bottlenecks, congestion, and inefficient emergency resource utilisation.
  5. *What decision could a healthcare authority investigate?* Auditing acute discharge pathways, same-day emergency care (SDEC) diversion, and bed-turnover bottlenecks alongside average length of stay (`7.16–7.33 days`) and 30-day readmissions (`13.24%–13.68%`).

---

## Finding 3 — UK vs. EU-10 Elective Waiting Time Divergence (+7.7 vs. −7.7 Weeks)

- **Metric & Units:** `elective_wait_weeks` (regional median waiting time for planned hospital treatment, in weeks).
- **Comparison Groups & Period:** United Kingdom (`iso3='GBR'`, 12 regions, `48` region-quarters/year) vs. EU-10 members (`is_eu_member=TRUE`, 80 regions, `320` region-quarters/year); comparing `2019`, `2021`, and `2024`.
- **Calculation & Result:**
  - **EU-10** *(average of regional median waiting times)*: declined **`−7.71 weeks`** from **19.20 wks** (`2021`, `n = 320`) to **11.49 wks** (`2024`, `n = 320`) unweighted (`22.93 → 12.53 wks` population-weighted).
  - **United Kingdom** *(average of regional median waiting times)*: doubled, rising **`+7.70 weeks`** from **7.80 wks** (`2019`, `n = 48`) to **15.49 wks** (`2024`, `n = 48`) unweighted (`7.80 → 15.42 wks` population-weighted).
- **Source & Limitation:** `fact_health_performance.csv` + `country.csv` + `date.csv`. **Critical caveat:** Because each row is a regional median, both unweighted and population-weighted summaries are *averages of regional median waiting times*—not true national patient-level medians.
- **Operational Answer (5 Questions):**
  1. *What happened?* EU-10 peers sharply worked down their 2021 elective backlog by 2024, whereas UK planned-care waits continued climbing and finished 2024 double their 2019 baseline.
  2. *How much did it change?* EU-10 fell `−7.71 wks` (`2021→2024`); UK rose `+7.70 wks` (`2019→2024`), flipping from shorter waits than the EU in 2019 (`7.80` vs. `8.92` wks) to `~4.0` weeks longer by 2024.
  3. *When did it happen?* Divergence widened across `2022–2024` as EU-10 backlogs receded while UK waits stayed near `15.5` weeks.
  4. *Why does it matter operationally?* Growing elective backlogs increase deterioration of waiting patients, emergency conversion rates, and repeated diagnostic/clinical resource use.
  5. *What decision could a healthcare authority investigate?* Benchmarking elective surgical hub capacity and scheduling efficiency against low-scarring Beveridge/EU peers (e.g., Finland, Denmark, Germany) where post-pandemic waits returned near baseline.

---

## Finding 4 — UK Clinical Workforce Vacancy Rate Nearly Double the EU-10 Average (2024 Q4)

- **Metric & Units:** `vacancy_rate_pct` (percentage of funded clinical posts vacant at annual Q4 survey date).
- **Comparison Groups & Period:** United Kingdom (`n = 12` regions) vs. EU-10 (`n = 80` regions) in `2024 Q4`.
- **Calculation & Result:**
  - Unweighted regional mean: UK **13.59%** vs. EU-10 **7.16%** (gap **`+6.43 pp`**, `1.90×` EU rate).
  - Population-weighted regional average: UK **13.46%** vs. EU-10 **7.40%** (gap **`+6.06 pp`**, `1.82×` EU rate).
- **Source & Limitation:** `workforce.csv` + `country.csv` + `health_system.csv`. Workforce data is collected **once per year in Q4** (not quarterly), and regional units are simulated.
- **Operational Answer (5 Questions):**
  1. *What happened?* Despite easing from its `2022 Q4` UK peak (`16.25%` pop-weighted), UK clinical vacancy rates remained nearly twice the EU-10 average in `2024 Q4`.
  2. *How much did it change / differ?* `+6.43 pp` higher unweighted (`+6.06 pp` population-weighted) than EU-10 peers in 2024, alongside `29.6%` reliance on foreign-trained doctors in the UK.
  3. *When did it happen?* Observed in the latest annual survey (`2024 Q4`), following sustained elevation since `2021–2022`.
  4. *Why does it matter operationally?* Unfilled clinical posts limit safe bed opening, constrain theatre throughput, and increase reliance on costly temporary/agency staffing.
  5. *What decision could a healthcare authority investigate?* Prioritising domestic retention, onboarding speed, and regional workforce redistribution before expanding physical bed counts alone.

---

## Finding 5 — Positive Observational Association Between Vacancies and Staff Burnout (r = +0.580)

- **Metric & Units:** Pearson correlation $r$ between `vacancy_rate_pct` (%) and `burnout_index` (0–100 scale).
- **Comparison Groups & Period:** All 32 reference countries (212 simulated regions) across all 7 annual Q4 surveys (`2018 Q4 – 2024 Q4`).
- **Calculation & Result:**
  - Region-year panel (`n = 1,484`): **Pearson `r = +0.5798` (`+0.580`)**, $r^2 = 0.3362$ (`224` country-years: `r = +0.5889`; `2024 Q4` cross-section `n = 212`: `r = +0.4912`).
  - Cross-table Q4 associations (`n = 1,484`): both `vacancy_rate_pct` (`r = -0.433`) and `burnout_index` (`r = -0.426`) correlate negatively with `ed_4hr_pct`, and positively with `elective_wait_weeks` (`+0.296` and `+0.290`).
- **Source & Limitation:** `workforce.csv` (annual Q4 only) matched on `(system_id, date_id)` with `fact_health_performance.csv`. **Strict non-causal caveat:** Correlation reflects an observational association in annual Q4 survey data and does **not** prove vacancies directly cause burnout (confounders such as pandemic workload surges affect both simultaneously).
- **Operational Answer (5 Questions):**
  1. *What happened?* Health regions reporting higher clinical vacancy rates consistently reported elevated staff burnout across 2018–2024 Q4.
  2. *How strong is the relationship?* `r = +0.580` across `1,484` annual Q4 region-year observations (explaining ~34% of shared linear variance).
  3. *When did it happen?* Persistently across all 7 annual Q4 survey waves (`2018–2024`), peaking together during `2021–2022`.
  4. *Why does it matter operationally?* High vacancies and high burnout reinforce workforce attrition risk and co-occur with degraded emergency throughput (`ED 4-hr`).
  5. *What decision could a healthcare authority investigate?* Monitoring regional burnout and vacancy rates jointly as early-warning operational indicators for targeted retention and workload relief programs.

---

## Reference Financial Context — 2024 UK vs. EU-10 Health Spending per Capita

- **Metric & Units:** `health_spend_per_capita_usd` (annualised current health expenditure per person, USD) — **independent financial indicator** (higher spending does not automatically indicate efficiency or resilience).
- **Period & Sample:** `2024` (all 4 quarters; UK `n = 48` region-quarters vs. EU-10 `n = 320` region-quarters).
- **Calculation & Result:**
  - Unweighted regional mean: UK **\$5,306.67** vs. EU-10 **\$6,126.40** (gap **`−$819.74`**, matching the ~\$820 unweighted difference).
  - Population-weighted regional average: UK **\$5,276.41** vs. EU-10 **\$5,562.58** (gap **`−$286.16`** — smaller because populous EU members Italy and Spain spend less per capita than smaller high-spend EU members such as Ireland, Denmark, and the Netherlands).
- **Operational Implication:** Demonstrates why weighting transparency matters in policy briefings and confirms expenditure should be analysed alongside operational performance rather than treated as a standalone resilience score.
