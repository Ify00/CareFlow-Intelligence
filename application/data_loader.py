"""Data loading, star-schema integration, and metric metadata for CareFlow Intelligence."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

PHASE_ORDER: List[str] = [
    "Pre-Pandemic",
    "Acute Pandemic",
    "Recovery",
    "Post-Pandemic",
]

PHASE_COLORS: Dict[str, str] = {
    "Pre-Pandemic": "rgba(148, 163, 184, 0.14)",
    "Acute Pandemic": "rgba(225, 29, 72, 0.13)",
    "Recovery": "rgba(217, 119, 6, 0.13)",
    "Post-Pandemic": "rgba(13, 148, 136, 0.11)",
}

INCOME_ORDER: List[str] = [
    "High income",
    "Upper middle income",
    "Lower middle income",
    "Low income",
]

MODEL_ORDER: List[str] = [
    "Beveridge",
    "Bismarck",
    "National Health Insurance",
    "Private Insurance Led",
    "Out-of-Pocket Led",
]

AREA_ORDER: List[str] = ["Metropolitan", "Urban", "Mixed", "Rural"]

# Metric metadata: label, unit, format, higher_is_better (True/False/None), category, note
METRIC_META: Dict[str, Dict] = {
    # Performance — Capacity & Access
    "beds_per_1000": {
        "label": "Hospital Beds / 1,000",
        "short": "Beds / 1k",
        "unit": "beds per 1,000",
        "fmt": "{:.2f}",
        "higher_is_better": True,
        "category": "Capacity & Access",
        "table": "performance",
        "note": "Hospital beds per 1,000 population.",
    },
    "icu_occupancy_pct": {
        "label": "ICU Bed Occupancy (%)",
        "short": "ICU Occupancy",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": False,
        "category": "Capacity & Access",
        "table": "performance",
        "note": "Average share of intensive care beds occupied in the quarter (>85% indicates high clinical strain).",
    },
    "ed_4hr_pct": {
        "label": "ED 4-Hour Performance (%)",
        "short": "ED 4-Hr %",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": True,
        "category": "Capacity & Access",
        "table": "performance",
        "note": "Share of emergency department patients admitted, transferred, or discharged within 4 hours.",
    },
    "elective_wait_weeks": {
        "label": "Median Elective Wait (Weeks)",
        "short": "Elective Wait",
        "unit": "weeks",
        "fmt": "{:.1f} wks",
        "higher_is_better": False,
        "category": "Capacity & Access",
        "table": "performance",
        "note": "Median wait for planned (elective) hospital treatment, in weeks.",
    },
    # Performance — Quality & Outcomes
    "excess_mortality_per_100k": {
        "label": "Excess Mortality (/ 100k)",
        "short": "Excess Mortality",
        "unit": "deaths / 100k / qtr",
        "fmt": "{:+.1f}",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "note": "Crude quarterly deaths above 2015–2019 expected level per 100,000 people (not age-standardised; can be negative).",
    },
    "mortality_per_1000": {
        "label": "All-Cause Mortality (/ 1,000)",
        "short": "Mortality / 1k",
        "unit": "deaths / 1,000 / yr",
        "fmt": "{:.2f}",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "note": "Crude annualised all-cause death rate per 1,000 people (not age-standardised; older populations show higher values).",
    },
    "readmission_30d_pct": {
        "label": "30-Day Emergency Readmission (%)",
        "short": "30d Readmission",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "note": "Share of discharged patients readmitted as an emergency within 30 days.",
    },
    "avg_length_of_stay_days": {
        "label": "Avg Length of Stay (Days)",
        "short": "Avg LOS",
        "unit": "days",
        "fmt": "{:.1f} d",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "note": "Average inpatient length of stay in days.",
    },
    # Performance — Disease Burden
    "cardiovascular_prevalence_pct": {
        "label": "Cardiovascular Prevalence (%)",
        "short": "CVD Prev.",
        "unit": "%",
        "fmt": "{:.2f}%",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "note": "Crude all-age share of population with recorded cardiovascular disease (not age-standardised).",
    },
    "diabetes_prevalence_pct": {
        "label": "Diabetes Prevalence (% Age-Adj.)",
        "short": "Diabetes Prev.",
        "unit": "%",
        "fmt": "{:.2f}%",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "note": "Age-adjusted comparative prevalence among adults aged 20–79 (not driven by population age structure).",
    },
    "cancer_incidence_per_100k": {
        "label": "Cancer Incidence (/ 100k)",
        "short": "Cancer / 100k",
        "unit": "cases / 100k / yr",
        "fmt": "{:.1f}",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "note": "Crude annualised new cancer diagnoses per 100,000 people (not age-standardised).",
    },
    "respiratory_illness_pct": {
        "label": "Respiratory Illness Consultation (%)",
        "short": "Respiratory %",
        "unit": "%",
        "fmt": "{:.2f}%",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "note": "Share of population with a recorded respiratory illness consultation in the quarter, including COVID-19.",
    },
    # Performance — Economics
    "health_spend_per_capita_usd": {
        "label": "Health Spend / Capita (USD)",
        "short": "Spend / Capita",
        "unit": "USD / yr",
        "fmt": "${:,.0f}",
        "higher_is_better": None,
        "category": "Economics",
        "table": "performance",
        "note": "Current annualised health spending per person in US dollars.",
    },
    # Composite
    "strain_index": {
        "label": "CareFlow Strain Index (0–100)",
        "short": "Strain Index",
        "unit": "pts (0–100)",
        "fmt": "{:.1f}",
        "higher_is_better": False,
        "category": "Composite Index",
        "table": "performance",
        "note": "Composite operational pressure index combining ICU occupancy, ED 4-hr miss rate, elective waits, and 30-day readmissions.",
    },
    # Workforce
    "doctors_per_1000": {
        "label": "Practising Doctors / 1,000",
        "short": "Doctors / 1k",
        "unit": "doctors / 1,000",
        "fmt": "{:.2f}",
        "higher_is_better": True,
        "category": "Workforce",
        "table": "workforce",
        "note": "Practising doctors per 1,000 population (annual Q4 survey).",
    },
    "nurses_per_1000": {
        "label": "Practising Nurses / 1,000",
        "short": "Nurses / 1k",
        "unit": "nurses / 1,000",
        "fmt": "{:.2f}",
        "higher_is_better": True,
        "category": "Workforce",
        "table": "workforce",
        "note": "Practising nurses and midwives per 1,000 population (annual Q4 survey).",
    },
    "vacancy_rate_pct": {
        "label": "Clinical Vacancy Rate (%)",
        "short": "Vacancy Rate",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": False,
        "category": "Workforce",
        "table": "workforce",
        "note": "Percentage of funded clinical posts vacant at Q4 survey date.",
    },
    "burnout_index": {
        "label": "Staff Burnout Index (0–100)",
        "short": "Burnout Index",
        "unit": "pts (0–100)",
        "fmt": "{:.1f}",
        "higher_is_better": False,
        "category": "Workforce",
        "table": "workforce",
        "note": "Annual staff survey burnout index from 0 (none) to 100 (severe).",
    },
    "international_recruit_pct": {
        "label": "Foreign-Trained Doctors (%)",
        "short": "Int'l Recruit %",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": None,
        "category": "Workforce",
        "table": "workforce",
        "note": "Share of practising doctors trained abroad.",
    },
}

PERFORMANCE_METRICS: List[str] = [
    k for k, v in METRIC_META.items() if v["table"] == "performance"
]

WORKFORCE_METRICS: List[str] = [
    k for k, v in METRIC_META.items() if v["table"] == "workforce"
]


def _to_bool(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    return series.astype(str).str.strip().str.upper().isin(["TRUE", "1", "YES"])


def _compute_strain_index(df: pd.DataFrame) -> pd.Series:
    """Compute CareFlow Operational Strain Index (0-100) across all system-quarters.

    Uses robust 2nd-98th percentile min-max scaling across the global dataset so
    scores remain directly comparable across countries, regions, and quarters:
      - ICU Occupancy (30%)
      - ED 4-Hour Target Miss Rate = 100 - ed_4hr_pct (30%)
      - Elective Wait Weeks (25%)
      - 30-Day Emergency Readmission Rate (15%)
    """
    components = {
        "icu_occupancy_pct": (df["icu_occupancy_pct"], 0.30),
        "ed_miss": (100.0 - df["ed_4hr_pct"], 0.30),
        "elective_wait_weeks": (df["elective_wait_weeks"], 0.25),
        "readmission_30d_pct": (df["readmission_30d_pct"], 0.15),
    }
    score = pd.Series(0.0, index=df.index, dtype=float)
    for _, (s, weight) in components.items():
        lo = float(np.nanpercentile(s, 2))
        hi = float(np.nanpercentile(s, 98))
        denom = hi - lo if hi > lo else 1.0
        scaled = ((s - lo) / denom).clip(0.0, 1.0)
        score += weight * scaled * 100.0
    return score.round(1)


@st.cache_data(show_spinner=False)
def load_all_data() -> Dict[str, pd.DataFrame]:
    """Load all raw CSV files and return raw + enriched star-schema DataFrames."""
    countries = pd.read_csv(DATA_DIR / "country.csv", encoding="utf-8-sig")
    dates = pd.read_csv(DATA_DIR / "date.csv", encoding="utf-8-sig")
    systems = pd.read_csv(DATA_DIR / "health_system.csv", encoding="utf-8-sig")
    perf_raw = pd.read_csv(DATA_DIR / "fact_health_performance.csv", encoding="utf-8-sig")
    work_raw = pd.read_csv(DATA_DIR / "workforce.csv", encoding="utf-8-sig")

    countries["is_oecd_member"] = _to_bool(countries["is_oecd_member"])
    countries["is_eu_member"] = _to_bool(countries["is_eu_member"])
    dates["is_acute_pandemic"] = _to_bool(dates["is_acute_pandemic"])
    dates["quarter_start_date"] = pd.to_datetime(dates["quarter_start_date"])
    dates["quarter_end_date"] = pd.to_datetime(dates["quarter_end_date"])
    dates = dates.sort_values("date_id").reset_index(drop=True)

    # Enrich health_system with country attributes
    sys_dim = systems.merge(countries, on="country_id", how="left")

    # Star-schema join for performance (avoid duplicate country_id from health_system)
    sys_cols = [
        "system_id",
        "system_code",
        "system_name",
        "area_type",
        "population_thousands",
        "hospitals_count",
    ]
    perf = (
        perf_raw.merge(systems[sys_cols], on="system_id", how="left")
        .merge(countries, on="country_id", how="left")
        .merge(dates, on="date_id", how="left")
    )
    perf["strain_index"] = _compute_strain_index(perf)

    # Star-schema join for annual Q4 workforce survey
    work = (
        work_raw.merge(systems[sys_cols], on="system_id", how="left")
        .merge(countries, on="country_id", how="left")
        .merge(dates, on="date_id", how="left")
    )

    # Integrated Q4 Performance + Workforce dataset (1,484 rows, 1:1 on system_id & date_id)
    perf_metric_cols = [
        "system_id",
        "date_id",
        "beds_per_1000",
        "icu_occupancy_pct",
        "ed_4hr_pct",
        "elective_wait_weeks",
        "excess_mortality_per_100k",
        "mortality_per_1000",
        "readmission_30d_pct",
        "avg_length_of_stay_days",
        "cardiovascular_prevalence_pct",
        "diabetes_prevalence_pct",
        "cancer_incidence_per_100k",
        "respiratory_illness_pct",
        "health_spend_per_capita_usd",
        "strain_index",
    ]
    integrated_q4 = work.merge(perf[perf_metric_cols], on=["system_id", "date_id"], how="left")

    dict_path = DATA_DIR / "DATA_DICTIONARY.md"
    data_dictionary = dict_path.read_text(encoding="utf-8-sig") if dict_path.exists() else ""

    return {
        "countries": countries,
        "dates": dates,
        "systems": sys_dim,
        "perf": perf,
        "work": work,
        "integrated_q4": integrated_q4,
        "data_dictionary": data_dictionary,
    }


def weighted_mean(series: pd.Series, weights: pd.Series | None = None) -> float:
    """Compute population-weighted mean (or simple mean if weights is None)."""
    valid = series.notna()
    if not valid.any():
        return float("nan")
    s = series[valid].to_numpy(dtype=float)
    if weights is None:
        return float(np.mean(s))
    w = weights[valid].to_numpy(dtype=float)
    total_w = float(np.sum(w))
    if total_w <= 0:
        return float(np.mean(s))
    return float(np.average(s, weights=w))


def aggregate_metrics(
    df: pd.DataFrame,
    group_cols: List[str],
    metrics: List[str],
    weighted: bool = True,
    weight_col: str = "population_thousands",
) -> pd.DataFrame:
    """Aggregate selected numeric metrics by group_cols using vectorized population weighting."""
    if df.empty:
        return pd.DataFrame(columns=group_cols + metrics)

    available = [m for m in metrics if m in df.columns]
    if not weighted or weight_col not in df.columns:
        out = df.groupby(group_cols, as_index=False, observed=True)[available].mean()
        return out

    tmp = df[group_cols + available + [weight_col]].copy()
    w = tmp[weight_col].astype(float)
    for col in available:
        tmp[col] = tmp[col].astype(float) * w
    grouped = tmp.groupby(group_cols, as_index=False, observed=True)[available + [weight_col]].sum()
    denom = grouped[weight_col].replace(0, np.nan)
    for col in available:
        grouped[col] = grouped[col] / denom
    return grouped.drop(columns=[weight_col])


def format_metric(metric_key: str, value: float) -> str:
    """Format a scalar metric value using its registered display format."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "N/A"
    meta = METRIC_META.get(metric_key)
    if not meta:
        return f"{value:.2f}"
    return meta["fmt"].format(value)


def get_phase_bounds(dates_df: pd.DataFrame) -> List[Tuple[str, str, str]]:
    """Return list of (pandemic_phase, first_year_quarter, last_year_quarter)."""
    bounds: List[Tuple[str, str, str]] = []
    for phase in PHASE_ORDER:
        sub = dates_df[dates_df["pandemic_phase"] == phase].sort_values("date_id")
        if not sub.empty:
            bounds.append(
                (phase, str(sub["year_quarter"].iloc[0]), str(sub["year_quarter"].iloc[-1]))
            )
    return bounds
