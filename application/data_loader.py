"""Data loading, star-schema integration, aggregation helpers, and metric metadata for CareFlow Intelligence."""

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

# Project-defined Operational Strain Index component weights
STRAIN_WEIGHTS: Dict[str, Tuple[str, float]] = {
    "icu_occupancy_pct": ("ICU Bed Occupancy (%)", 0.30),
    "ed_miss": ("ED 4-Hour Target Miss Rate (100 − ED 4-Hr %)", 0.30),
    "elective_wait_weeks": ("Regional Median Elective Wait (Weeks)", 0.25),
    "readmission_30d_pct": ("30-Day Emergency Readmission Rate (%)", 0.15),
}

# Metric metadata: label, unit, format, higher_is_better (True/False/None),
# category, table, measurement_type, is_regional_median, note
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
        "measurement_type": "Regional rate per 1,000 population (quarterly)",
        "is_regional_median": False,
        "note": "Hospital beds per 1,000 population at the simulated regional health-system level.",
    },
    "icu_occupancy_pct": {
        "label": "ICU Bed Occupancy (%)",
        "short": "ICU Occupancy",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": False,
        "category": "Capacity & Access",
        "table": "performance",
        "measurement_type": "Quarterly regional occupancy percentage",
        "is_regional_median": False,
        "note": "Average share of intensive care beds occupied in the quarter (>85% indicates elevated capacity pressure).",
    },
    "ed_4hr_pct": {
        "label": "ED 4-Hour Compliance (%)",
        "short": "ED 4-Hr %",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": True,
        "category": "Capacity & Access",
        "table": "performance",
        "measurement_type": "Quarterly regional percentage",
        "is_regional_median": False,
        "note": "Share of emergency department patients admitted, transferred, or discharged within 4 hours.",
    },
    "elective_wait_weeks": {
        "label": "Regional Median Elective Wait (Weeks)",
        "short": "Elective Wait",
        "unit": "weeks",
        "fmt": "{:.1f} wks",
        "higher_is_better": False,
        "category": "Capacity & Access",
        "table": "performance",
        "measurement_type": "Regional median waiting time (quarterly)",
        "is_regional_median": True,
        "note": (
            "Regional median wait for planned (elective) hospital treatment, in weeks. "
            "Country/cohort rollups are averages of regional medians, not true national patient-level medians."
        ),
    },
    # Performance — Quality & Outcomes
    "excess_mortality_per_100k": {
        "label": "Excess Mortality (/ 100k, Crude)",
        "short": "Excess Mortality",
        "unit": "deaths / 100k / qtr",
        "fmt": "{:+.1f}",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "measurement_type": "Crude all-age quarterly rate (not age-standardised)",
        "is_regional_median": False,
        "note": "Crude quarterly deaths above 2015–2019 expected level per 100,000 people (not age-standardised; can be negative).",
    },
    "mortality_per_1000": {
        "label": "All-Cause Mortality (/ 1,000, Crude)",
        "short": "Mortality / 1k",
        "unit": "deaths / 1,000 / yr",
        "fmt": "{:.2f}",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "measurement_type": "Crude all-age annualised rate (not age-standardised)",
        "is_regional_median": False,
        "note": "Crude all-age annualised death rate per 1,000 people. Not age-standardised; older populations show higher values.",
    },
    "readmission_30d_pct": {
        "label": "30-Day Emergency Readmission (%)",
        "short": "30d Readmission",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "measurement_type": "Quarterly regional percentage",
        "is_regional_median": False,
        "note": "Share of discharged patients readmitted as an emergency within 30 days (operational proxy for avoidable repeat care).",
    },
    "avg_length_of_stay_days": {
        "label": "Avg Length of Stay (Days)",
        "short": "Avg LOS",
        "unit": "days",
        "fmt": "{:.1f} d",
        "higher_is_better": False,
        "category": "Quality & Outcomes",
        "table": "performance",
        "measurement_type": "Quarterly regional average (days)",
        "is_regional_median": False,
        "note": "Average inpatient length of stay in days (prolonged LOS is an operational bed-utilisation indicator).",
    },
    # Performance — Disease Burden
    "cardiovascular_prevalence_pct": {
        "label": "Cardiovascular Prevalence (%, Crude All-Age)",
        "short": "CVD Prev. (Crude)",
        "unit": "%",
        "fmt": "{:.2f}%",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "measurement_type": "Crude all-age prevalence (not age-standardised)",
        "is_regional_median": False,
        "note": (
            "Crude all-age share of population with recorded cardiovascular disease (NOT age-standardised). "
            "Countries with older populations show higher values; do not equate directly with age-adjusted diabetes prevalence."
        ),
    },
    "diabetes_prevalence_pct": {
        "label": "Diabetes Prevalence (%, Age-Adjusted 20–79)",
        "short": "Diabetes (Age-Adj.)",
        "unit": "%",
        "fmt": "{:.2f}%",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "measurement_type": "Age-adjusted comparative prevalence (adults 20–79)",
        "is_regional_median": False,
        "note": (
            "Age-adjusted comparative prevalence among adults aged 20–79. Unlike crude CVD prevalence and cancer incidence, "
            "this indicator controls for population age structure."
        ),
    },
    "cancer_incidence_per_100k": {
        "label": "Cancer Incidence (/ 100k, Crude All-Age)",
        "short": "Cancer / 100k (Crude)",
        "unit": "cases / 100k / yr",
        "fmt": "{:.1f}",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "measurement_type": "Crude all-age annualised incidence (not age-standardised)",
        "is_regional_median": False,
        "note": (
            "Crude all-age recorded new cancer diagnoses per 100,000 people per year (NOT age-standardised). "
            "Cross-country differences reflect population age structure, screening coverage, diagnostic capacity, and registry reporting — "
            "higher recorded incidence does not necessarily mean higher underlying biological risk."
        ),
    },
    "respiratory_illness_pct": {
        "label": "Respiratory Illness Consultation (%)",
        "short": "Respiratory %",
        "unit": "%",
        "fmt": "{:.2f}%",
        "higher_is_better": False,
        "category": "Disease Burden",
        "table": "performance",
        "measurement_type": "Quarterly crude consultation share",
        "is_regional_median": False,
        "note": "Share of population with a recorded consultation for a respiratory illness in the quarter, including COVID-19.",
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
        "measurement_type": "Annualised per-capita expenditure (USD)",
        "is_regional_median": False,
        "note": "Current annualised health spending per person in USD. Independent financial indicator — higher spend does not automatically imply higher efficiency or resilience.",
    },
    # Composite
    "strain_index": {
        "label": "Project-Defined Operational Strain Index (0–100)",
        "short": "Strain Index",
        "unit": "pts (0–100)",
        "fmt": "{:.1f}",
        "higher_is_better": False,
        "category": "Project-Defined Composite",
        "table": "performance",
        "measurement_type": "Project-defined composite index (not clinically validated)",
        "is_regional_median": False,
        "note": (
            "Project-defined comparative decision-support index (0–100; higher = greater operational strain), "
            "NOT a clinically validated risk score. Combines 2nd–98th percentile scaled ICU occupancy (30%), "
            "ED 4-hr miss rate (30%), regional median elective wait weeks (25%), and 30-day readmissions (15%)."
        ),
    },
    # Workforce (Annual Q4 Survey)
    "doctors_per_1000": {
        "label": "Practising Doctors / 1,000 (Annual Q4)",
        "short": "Doctors / 1k",
        "unit": "doctors / 1,000",
        "fmt": "{:.2f}",
        "higher_is_better": True,
        "category": "Workforce",
        "table": "workforce",
        "measurement_type": "Annual Q4 staff survey (1 observation/year)",
        "is_regional_median": False,
        "note": "Practising doctors per 1,000 population (annual Q4 survey; not recorded in Q1–Q3).",
    },
    "nurses_per_1000": {
        "label": "Practising Nurses / 1,000 (Annual Q4)",
        "short": "Nurses / 1k",
        "unit": "nurses / 1,000",
        "fmt": "{:.2f}",
        "higher_is_better": True,
        "category": "Workforce",
        "table": "workforce",
        "measurement_type": "Annual Q4 staff survey (1 observation/year)",
        "is_regional_median": False,
        "note": "Practising nurses and midwives per 1,000 population (annual Q4 survey; not recorded in Q1–Q3).",
    },
    "vacancy_rate_pct": {
        "label": "Clinical Vacancy Rate (%, Annual Q4)",
        "short": "Vacancy Rate",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": False,
        "category": "Workforce",
        "table": "workforce",
        "measurement_type": "Annual Q4 staff survey (1 observation/year)",
        "is_regional_median": False,
        "note": "Percentage of funded clinical posts vacant at the annual Q4 survey date.",
    },
    "burnout_index": {
        "label": "Staff Burnout Index (0–100, Annual Q4)",
        "short": "Burnout Index",
        "unit": "pts (0–100)",
        "fmt": "{:.1f}",
        "higher_is_better": False,
        "category": "Workforce",
        "table": "workforce",
        "measurement_type": "Annual Q4 staff survey (1 observation/year)",
        "is_regional_median": False,
        "note": "Annual Q4 staff survey burnout index from 0 (none) to 100 (severe).",
    },
    "international_recruit_pct": {
        "label": "Foreign-Trained Doctors (%, Annual Q4)",
        "short": "Int'l Recruit %",
        "unit": "%",
        "fmt": "{:.1f}%",
        "higher_is_better": None,
        "category": "Workforce",
        "table": "workforce",
        "measurement_type": "Annual Q4 staff survey (1 observation/year)",
        "is_regional_median": False,
        "note": "Share of practising doctors trained abroad (annual Q4 survey).",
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


def compute_strain_index(df: pd.DataFrame) -> pd.Series:
    """Compute Project-Defined Operational Strain Index (0–100) across system-quarters.

    This is a project-defined comparative composite measure (not a clinically
    validated healthcare risk score). Higher values indicate greater operational strain.

    Components & weights (2nd–98th percentile min-max scaled and clipped to [0, 1]):
      - ICU Bed Occupancy (%)                          : 30%
      - ED 4-Hour Target Miss Rate (100 - ed_4hr_pct)  : 30%
      - Regional Median Elective Wait Weeks            : 25%
      - 30-Day Emergency Readmission Rate (%)          : 15%
    """
    if df.empty:
        return pd.Series(dtype=float)

    components = [
        (df["icu_occupancy_pct"], 0.30),
        (100.0 - df["ed_4hr_pct"], 0.30),
        (df["elective_wait_weeks"], 0.25),
        (df["readmission_30d_pct"], 0.15),
    ]
    score = pd.Series(0.0, index=df.index, dtype=float)
    for s, weight in components:
        valid = s.dropna()
        if valid.empty:
            continue
        lo = float(np.nanpercentile(valid, 2))
        hi = float(np.nanpercentile(valid, 98))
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

    sys_dim = systems.merge(countries, on="country_id", how="left")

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
    perf["strain_index"] = compute_strain_index(perf)

    work = (
        work_raw.merge(systems[sys_cols], on="system_id", how="left")
        .merge(countries, on="country_id", how="left")
        .merge(dates, on="date_id", how="left")
    )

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
    """Compute population-weighted average of regional values (or unweighted regional mean).

    Note: A population-weighted average of regional medians (e.g., elective_wait_weeks)
    is not mathematically identical to a true national patient-level median, and weighted
    regional rates do not recreate pooled patient-level denominators.
    """
    if weights is not None:
        valid = series.notna() & weights.notna()
    else:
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
    """Aggregate regional metrics by group_cols using population-weighted or unweighted averages.

    Handles missing values per column (excluding NaNs from both numerator and weight denominator).
    Note: Population-weighted averages of regional medians or regional rates approximate
    population-scale summaries and do not reconstruct pooled patient-level statistics.
    """
    if df.empty:
        return pd.DataFrame(columns=group_cols + metrics)

    available = [m for m in metrics if m in df.columns]
    if not available:
        return df[group_cols].drop_duplicates().reset_index(drop=True)

    if not weighted or weight_col not in df.columns:
        return df.groupby(group_cols, as_index=False, observed=True)[available].mean()

    base = df[group_cols].copy()
    w_raw = df[weight_col].astype(float)

    num_cols: Dict[str, pd.Series] = {}
    den_cols: Dict[str, pd.Series] = {}
    for col in available:
        vals = df[col].astype(float)
        valid = vals.notna() & w_raw.notna() & (w_raw > 0)
        num_cols[col] = vals.where(valid, 0.0) * w_raw.where(valid, 0.0)
        den_cols[col] = w_raw.where(valid, 0.0)

    num_df = pd.concat([base, pd.DataFrame(num_cols, index=df.index)], axis=1)
    den_df = pd.concat([base, pd.DataFrame(den_cols, index=df.index)], axis=1)

    num_g = num_df.groupby(group_cols, as_index=False, observed=True)[available].sum()
    den_g = den_df.groupby(group_cols, as_index=False, observed=True)[available].sum()

    out = num_g[group_cols].copy()
    for col in available:
        denom = den_g[col].replace(0.0, np.nan)
        out[col] = num_g[col] / denom
    return out


def aggregation_label(weighted: bool, metric_key: str | None = None) -> str:
    """Return an accurate human-readable description of the aggregation method."""
    is_med = bool(metric_key and METRIC_META.get(metric_key, {}).get("is_regional_median"))
    if weighted:
        if is_med:
            return "Population-weighted avg of regional medians"
        return "Population-weighted avg of regional values"
    if is_med:
        return "Unweighted mean of regional medians"
    return "Unweighted regional mean"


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
