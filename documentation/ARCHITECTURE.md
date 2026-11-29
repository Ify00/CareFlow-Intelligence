# CareFlow Intelligence — System Architecture

## 1. Overview

**CareFlow Intelligence** is a historical and simulated healthcare analytics and decision-support platform built on the 32-country *UK and Global Health System Performance (2018 Q1–2024 Q4)* star-schema dataset (`32 reference countries · 212 simulated regional health systems · 28 quarters · 5,936 quarterly performance records · 1,484 annual Q4 staff survey records`).

The platform supports **SDG 12 (Responsible Consumption & Production)** through operational resource-efficiency decision support (avoidable readmissions, prolonged length of stay, ED delays, capacity pressure, workforce shortages/burnout, and healthcare expenditure) and does not directly measure physical medical waste, medicine expiry, procurement volumes, or carbon emissions.

---

## 2. End-to-End Data & Application Flow

```mermaid
flowchart LR
    subgraph RAW["data/raw/ (Star Schema CSVs, 2018 Q1–2024 Q4)"]
        C["country.csv (32)"]
        D["date.csv (28 qtrs)"]
        H["health_system.csv (212 sim. regions)"]
        P["fact_health_performance.csv (5,936)"]
        W["workforce.csv (1,484 annual Q4)"]
    end

    subgraph APP["application/ (Streamlit Runtime)"]
        DL["data_loader.py\n@st.cache_data Star Join\nProject Strain Index + Weighting"]
        AN["analytics.py\nOLS · 5-Pillar Radar · Phase Shifts\nRidge (alpha=1.5) GroupKFold + Chrono"]
        UI["app.py\nSidebar Filters + 6 Tabs\n32-Country Map · Curated/Full CSV Export"]
    end

    subgraph NB["analysis/ (4 Executed Notebooks)"]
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

## 3. Star-Schema Data Model & Frequency Alignment

- **`fact_health_performance`** (`5,936` rows, quarterly `2018 Q1–2024 Q4`) joins to `health_system` on `system_id` (adding `system_code`, `system_name`, `area_type`, `population_thousands`, `hospitals_count`), to `country` on `country_id`, and to `date` on `date_id`.
- **`workforce`** (`1,484` rows, **annual Q4 only**, `2018 Q4–2024 Q4`) joins identically on `system_id`, `country_id`, and `date_id`.
- **Integrated Q4 Panel** (`1,484` rows): 1:1 inner match on `(system_id, date_id)` ensuring quarterly performance indicators are paired strictly with their matching Q4 annual workforce observations.

---

## 4. Application Module Breakdown

| File | Responsibility |
| :--- | :--- |
| `.streamlit/config.toml` | CareFlow V2 clinical light theme (`#153B5B` primary navy, `#F5F8FA` light canvas, `#FFFFFF` cards, `#172B3A` AAA primary text) and headless server mode. |
| `application/data_loader.py` | UTF-8-BOM CSV ingestion anchored via `Path(__file__)`, `METRIC_META` registry (units, polarity, measurement definitions, crude vs. age-adjusted caveats, annual Q4 notes), NaN-safe `aggregate_metrics()`, `aggregation_label()`, and `compute_strain_index()`. |
| `application/analytics.py` | `compute_ols_line()`, `compute_workforce_association()`, `compute_phase_comparison()`, 5-pillar `compute_radar_profile()` (excluding spending), `generate_executive_insights()`, and `fit_what_if_models()` / `predict_what_if()` implementing Ridge Regression (`RIDGE_ALPHA = 1.5`) with 5-Fold `GroupKFold` (`system_id`), chronological holdout (`2018–2022 → 2023–2024`), physical bounds, and extrapolation checks. |
| `application/ui_components.py` | Reusable CareFlow V2 clinical UI & Plotly chart design system: WCAG 2.2 AA verified palette (`#172B3A`, `#405568`, `#526579`, `#5B6875`, `#126E4B`, `#A33B39`, `#8A560F`), Lucide inline SVG icons, accessible typography hierarchy (`13–30px`), page headers, KPI/insight/comparison grids, notices, and unified chart styling. |
| `application/app.py` | Six-module Streamlit application with compact collapsible sidebar navigation, Reset Filters callback, SDG 3 & 12 scope notices, 32-Country Comparative Healthcare Map, bounded 3-area What-If simulator, and both **Curated (17-field)** and **Full Merged (35-field)** CSV exports. |

### Future Supply & Procurement Extension Hook (Phase 3)
The modular star-schema design in `application/data_loader.py` supports appending facility-level inventory, stockout, expiry, procurement, and waste-manifest fact tables (detailed in `documentation/METHODOLOGY.md` Section 7) without redesigning the core analytics or UI layers.

---

## 5. Runtime, Dependencies & Verification

- **Dependencies (`requirements.txt`)**: `streamlit>=1.50.0`, `pandas>=2.2.0`, `numpy>=2.0.0`, `plotly>=5.24.0` (verified on Python 3.14; all regressions, GroupKFold splits, and statistics run natively in NumPy/Pandas).
- **Local Launch**:
  ```powershell
  pip install -r requirements.txt
  python -m streamlit run application/app.py
  ```
- **Quality Assurance**: Verified via automated unit/edge-case tests (data loading, GroupKFold zero-leakage assertions, negative $R^2$ preservation, physical constraints, extrapolation detection, NaN/empty filter handling, CSV exports) and Streamlit `AppTest`.
