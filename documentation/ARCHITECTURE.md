# CareFlow Intelligence — System Architecture

## 1. Overview

**CareFlow Intelligence** is an end-to-end healthcare operations and global health system analytics platform built on the synthetic *UK and Global Health System Performance (2018–2024)* star-schema dataset (`32 countries · 212 regions · 28 quarters · 5,936 quarterly performance records · 1,484 annual Q4 staff survey records`).

The platform combines:
1. **Reproducible Data Science Pipeline (`analysis/` → `data/processed/`)** — Four executed Jupyter notebooks auditing raw tables, validating data-dictionary constraints, engineering composite indicators, running cross-validated models, and exporting population-weighted tables.
2. **Interactive Decision-Intelligence Web App (`application/`)** — A six-tab Streamlit + Plotly application delivering executive KPIs, global choropleth mapping, UK & peer benchmarking, regional operations drill-down, workforce burnout analytics, spend efficiency frontiers, and an interactive What-If policy simulator.

---

## 2. End-to-End Data & Application Flow

```mermaid
flowchart LR
    subgraph RAW["data/raw/ (Star Schema CSVs)"]
        C["country.csv (32)"]
        D["date.csv (28 qtrs)"]
        H["health_system.csv (212)"]
        P["fact_health_performance.csv (5,936)"]
        W["workforce.csv (1,484)"]
    end

    subgraph APP["application/ (Streamlit Runtime)"]
        DL["data_loader.py\n@st.cache_data Star Join\nStrain Index + Weighting"]
        AN["analytics.py\nOLS · Radar · Phase Shifts\nInsights · Ridge What-If"]
        UI["app.py\nSidebar Filters + 6 Tabs\nPlotly + CSV Export"]
    end

    subgraph NB["analysis/ (Jupyter Notebooks)"]
        N1["01_data_audit_and_eda.ipynb"]
        N2["02_uk_and_global_pandemic_recovery.ipynb"]
        N3["03_workforce_crisis_and_operational_strain.ipynb"]
        N4["04_disease_burden_mortality_and_spend_efficiency.ipynb"]
    end

    subgraph PROC["data/processed/"]
        PCQ["country_quarter_performance.csv"]
        PCY["country_year_integrated.csv"]
        PPH["phase_recovery_summary.csv"]
    end

    RAW --> DL
    DL --> AN
    DL --> UI
    AN --> UI
    RAW --> N1
    N1 --> PROC
    PROC --> N2
    RAW --> N3
    PROC --> N4
```

---

## 3. Star-Schema Data Model

Per `data/raw/DATA_DICTIONARY.md`, both fact tables link directly to `country`, `date`, and `health_system`. To avoid duplicate `country_id` columns or ambiguous join paths:
- `fact_health_performance` (`perf_id`) joins to `health_system` on `system_id` (bringing `system_code`, `system_name`, `area_type`, `population_thousands`, `hospitals_count`), to `country` on `country_id`, and to `date` on `date_id`.
- `workforce` (`workforce_id`, fielded annually in Q4) joins identically on `system_id`, `country_id`, and `date_id`.
- An integrated Q4 dataset (`1,484` rows) performs a 1:1 join of `workforce` and `fact_health_performance` on `(system_id, date_id)` for workforce-to-outcome correlation and What-If regression modeling.

---

## 4. Application Module Breakdown

| File | Responsibility |
| :--- | :--- |
| `.streamlit/config.toml` | Clinical-intelligence theme tokens (`#0D9488` primary teal, `#F8FAFC` light canvas, `#0F172A` slate text) and headless server setting. |
| `application/data_loader.py` | UTF-8-BOM CSV ingestion anchored via `Path(__file__)`, boolean/date normalization, `METRIC_META` registry (labels, units, polarity, caveats), vectorized `aggregate_metrics()` population weighting, and `_compute_strain_index()`. |
| `application/analytics.py` | `compute_ols_line()` (NumPy OLS + Pearson $r$ / $R^2$), `compute_phase_comparison()`, `compute_radar_profile()` (6-dimension min-max normalization), `generate_executive_insights()`, and `fit_what_if_models()` / `predict_what_if()` (standardized Ridge regression). |
| `application/app.py` | Streamlit layout, custom responsive CSS grid styling (`.cf-kpi-grid`, `.cf-insight-grid`), persistent sidebar cohort/time controls, 6 analytical tabs, interactive Plotly charts, and filtered CSV export + embedded Data Dictionary viewer. |

---

## 5. Runtime, Caching & Deployment

- **Python / Dependency Stack**: Python 3.14 compatible (`streamlit>=1.50.0`, `pandas>=2.2.0`, `numpy>=2.0.0`, `plotly>=5.24.0`). No compiled ML frameworks are required; all regressions, correlations, and normalizations run natively in NumPy.
- **Caching**: `load_all_data()` is decorated with `@st.cache_data`, keeping CSV ingestion and star-schema joins in memory across widget reruns.
- **Local Execution**:
  ```powershell
  pip install -r requirements.txt
  python -m streamlit run application/app.py
  ```
- **Verification**: Validated end-to-end with Streamlit's headless `AppTest` harness (`0` exceptions, `0` warnings, `0` errors) and live browser inspection at `http://localhost:8501`.
