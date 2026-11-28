"""Statistical analytics, benchmarking, and What-If simulation engine for CareFlow Intelligence."""

from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from data_loader import METRIC_META, aggregate_metrics, weighted_mean


def compute_ols_line(x: pd.Series, y: pd.Series) -> Tuple[np.ndarray, np.ndarray, float, float, float]:
    """Fit a simple OLS line y = slope * x + intercept.

    Returns (x_line, y_line, slope, r, r2).
    """
    mask = x.notna() & y.notna()
    xv = x[mask].to_numpy(dtype=float)
    yv = y[mask].to_numpy(dtype=float)
    if len(xv) < 3 or np.std(xv) == 0 or np.std(yv) == 0:
        return np.array([]), np.array([]), 0.0, 0.0, 0.0

    slope, intercept = np.polyfit(xv, yv, 1)
    r = float(np.corrcoef(xv, yv)[0, 1])
    r2 = r * r
    x_line = np.linspace(float(np.min(xv)), float(np.max(xv)), 80)
    y_line = slope * x_line + intercept
    return x_line, y_line, float(slope), r, r2


def compute_phase_comparison(
    perf_df: pd.DataFrame,
    metric: str,
    group_col: str = "country_name",
    weighted: bool = True,
) -> pd.DataFrame:
    """Compare Pre-Pandemic, Acute Pandemic, Recovery, and Post-Pandemic averages per group."""
    agg = aggregate_metrics(perf_df, [group_col, "pandemic_phase"], [metric], weighted=weighted)
    piv = agg.pivot(index=group_col, columns="pandemic_phase", values=metric).reset_index()
    for phase in ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]:
        if phase not in piv.columns:
            piv[phase] = np.nan
    piv["acute_shock"] = piv["Acute Pandemic"] - piv["Pre-Pandemic"]
    piv["net_change_post_vs_pre"] = piv["Post-Pandemic"] - piv["Pre-Pandemic"]
    return piv


def compute_radar_profile(
    perf_df: pd.DataFrame,
    work_df: pd.DataFrame,
    focus_country: str,
    peer_countries: List[str],
    weighted: bool = True,
) -> pd.DataFrame:
    """Compute normalized 0-100 dimension scores (higher = stronger performance) for radar chart."""
    all_countries = sorted(perf_df["country_name"].unique().tolist())

    p_metrics = [
        "ed_4hr_pct",
        "beds_per_1000",
        "elective_wait_weeks",
        "icu_occupancy_pct",
        "readmission_30d_pct",
        "excess_mortality_per_100k",
        "health_spend_per_capita_usd",
    ]
    w_metrics = ["doctors_per_1000", "nurses_per_1000", "burnout_index", "vacancy_rate_pct"]

    p_country = aggregate_metrics(perf_df, ["country_name"], p_metrics, weighted=weighted)
    w_country = aggregate_metrics(work_df, ["country_name"], w_metrics, weighted=weighted)
    merged = p_country.merge(w_country, on="country_name", how="left").set_index("country_name")

    if merged.empty or focus_country not in merged.index:
        return pd.DataFrame()

    def _norm(col: str, higher_better: bool) -> pd.Series:
        s = merged[col]
        lo, hi = float(s.min()), float(s.max())
        if hi <= lo:
            return pd.Series(50.0, index=s.index)
        scaled = (s - lo) / (hi - lo) * 100.0
        return scaled if higher_better else (100.0 - scaled)

    dims = pd.DataFrame(index=merged.index)
    dims["Emergency &<br>Elective Access"] = 0.5 * _norm("ed_4hr_pct", True) + 0.5 * _norm(
        "elective_wait_weeks", False
    )
    dims["Hospital<br>Capacity"] = 0.5 * _norm("beds_per_1000", True) + 0.5 * _norm(
        "icu_occupancy_pct", False
    )
    dims["Clinical<br>Quality"] = 0.5 * _norm("readmission_30d_pct", False) + 0.5 * _norm(
        "excess_mortality_per_100k", False
    )
    dims["Workforce<br>Density"] = 0.5 * _norm("doctors_per_1000", True) + 0.5 * _norm(
        "nurses_per_1000", True
    )
    dims["Workforce<br>Wellbeing"] = 0.5 * _norm("burnout_index", False) + 0.5 * _norm(
        "vacancy_rate_pct", False
    )
    dims["Spending<br>Investment"] = _norm("health_spend_per_capita_usd", True)

    valid_peers = [c for c in peer_countries if c in dims.index and c != focus_country]
    if not valid_peers:
        valid_peers = [c for c in all_countries if c != focus_country]

    focus_row = dims.loc[focus_country]
    peer_row = dims.loc[valid_peers].mean()
    global_row = dims.mean()

    result = pd.DataFrame(
        {
            "Dimension": dims.columns,
            "Focus": focus_row.values.round(1),
            "Peer Cohort Mean": peer_row.values.round(1),
            "Global Mean": global_row.values.round(1),
        }
    )
    return result


def generate_executive_insights(
    perf_filtered: pd.DataFrame,
    work_filtered: pd.DataFrame,
    perf_all: pd.DataFrame,
    weighted: bool = True,
) -> List[Dict[str, str]]:
    """Generate concise, live data-driven insight callouts for the current selection."""
    insights: List[Dict[str, str]] = []
    if perf_filtered.empty:
        return insights

    # 1. Highest Operational Strain country in latest filtered quarter
    latest_date = perf_filtered["date_id"].max()
    latest_q_label = perf_filtered.loc[perf_filtered["date_id"] == latest_date, "year_quarter"].iloc[0]
    latest_slice = perf_filtered[perf_filtered["date_id"] == latest_date]
    c_latest = aggregate_metrics(
        latest_slice,
        ["country_name"],
        ["strain_index", "ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct"],
        weighted=weighted,
    )
    if not c_latest.empty:
        top_strain = c_latest.sort_values("strain_index", ascending=False).iloc[0]
        low_strain = c_latest.sort_values("strain_index", ascending=True).iloc[0]
        insights.append(
            {
                "badge": "HIGHEST STRAIN",
                "tone": "alert",
                "title": f"{top_strain['country_name']} ({latest_q_label})",
                "detail": (
                    f"Strain Index {top_strain['strain_index']:.1f}/100 · "
                    f"ICU {top_strain['icu_occupancy_pct']:.1f}% · "
                    f"ED 4-hr {top_strain['ed_4hr_pct']:.1f}% · "
                    f"Elective wait {top_strain['elective_wait_weeks']:.1f} wks"
                ),
            }
        )
        insights.append(
            {
                "badge": "MOST RESILIENT",
                "tone": "positive",
                "title": f"{low_strain['country_name']} ({latest_q_label})",
                "detail": (
                    f"Strain Index {low_strain['strain_index']:.1f}/100 · "
                    f"ED 4-hr {low_strain['ed_4hr_pct']:.1f}% · "
                    f"Elective wait {low_strain['elective_wait_weeks']:.1f} wks"
                ),
            }
        )

    # 2. Structural Post- vs Pre-Pandemic Elective Wait shift across selected countries
    sel_countries = perf_filtered["country_name"].unique()
    sub_all = perf_all[perf_all["country_name"].isin(sel_countries)]
    pre = sub_all[sub_all["pandemic_phase"] == "Pre-Pandemic"]
    post = sub_all[sub_all["pandemic_phase"] == "Post-Pandemic"]
    if not pre.empty and not post.empty:
        w_pre = pre["population_thousands"] if weighted else None
        w_post = post["population_thousands"] if weighted else None
        wait_pre = weighted_mean(pre["elective_wait_weeks"], w_pre)
        wait_post = weighted_mean(post["elective_wait_weeks"], w_post)
        ed_pre = weighted_mean(pre["ed_4hr_pct"], w_pre)
        ed_post = weighted_mean(post["ed_4hr_pct"], w_post)
        insights.append(
            {
                "badge": "POST-PANDEMIC SHIFT",
                "tone": "warn",
                "title": f"Elective Waits {wait_post - wait_pre:+.1f} wks vs Pre-Pandemic",
                "detail": (
                    f"Selected cohort moved from {wait_pre:.1f} to {wait_post:.1f} wks "
                    f"while ED 4-hr shifted {ed_post - ed_pre:+.1f} pp ({ed_pre:.1f}% → {ed_post:.1f}%)."
                ),
            }
        )

    # 3. Workforce Burnout Hotspot
    if not work_filtered.empty:
        latest_yr = int(work_filtered["survey_year"].max())
        w_latest = work_filtered[work_filtered["survey_year"] == latest_yr]
        w_country = aggregate_metrics(
            w_latest, ["country_name"], ["burnout_index", "vacancy_rate_pct"], weighted=weighted
        )
        if not w_country.empty:
            hot = w_country.sort_values("burnout_index", ascending=False).iloc[0]
            insights.append(
                {
                    "badge": f"WORKFORCE PRESSURE ({latest_yr})",
                    "tone": "info",
                    "title": f"{hot['country_name']} Burnout {hot['burnout_index']:.1f}/100",
                    "detail": f"Clinical vacancy rate stands at {hot['vacancy_rate_pct']:.1f}% in Q4 {latest_yr}.",
                }
            )

    return insights


def fit_what_if_models(integrated_q4: pd.DataFrame) -> Dict[str, Dict]:
    """Fit regularized multivariate linear models (Ridge, alpha=1.0) on standardized features.

    Features (levers):
      - beds_per_1000
      - doctors_per_1000
      - nurses_per_1000
      - vacancy_rate_pct
      - burnout_index
      - health_spend_per_capita_usd (log-scaled internally)

    Targets:
      - ed_4hr_pct
      - elective_wait_weeks
      - icu_occupancy_pct
      - readmission_30d_pct
    """
    features = [
        "beds_per_1000",
        "doctors_per_1000",
        "nurses_per_1000",
        "vacancy_rate_pct",
        "burnout_index",
        "log_spend",
    ]
    targets = [
        "ed_4hr_pct",
        "elective_wait_weeks",
        "icu_occupancy_pct",
        "readmission_30d_pct",
    ]

    df = integrated_q4.dropna(
        subset=[
            "beds_per_1000",
            "doctors_per_1000",
            "nurses_per_1000",
            "vacancy_rate_pct",
            "burnout_index",
            "health_spend_per_capita_usd",
        ]
        + targets
    ).copy()
    df["log_spend"] = np.log1p(df["health_spend_per_capita_usd"].clip(lower=1.0))

    X_raw = df[features].to_numpy(dtype=float)
    means = X_raw.mean(axis=0)
    stds = X_raw.std(axis=0)
    stds[stds == 0] = 1.0
    X_std = (X_raw - means) / stds

    # Add intercept column (unpenalized)
    X_design = np.column_stack([np.ones(len(X_std)), X_std])
    reg = np.eye(X_design.shape[1]) * 1.5
    reg[0, 0] = 0.0
    xtx_inv = np.linalg.pinv(X_design.T @ X_design + reg)

    models: Dict[str, Dict] = {}
    for target in targets:
        y = df[target].to_numpy(dtype=float)
        beta = xtx_inv @ (X_design.T @ y)
        y_pred = X_design @ beta
        ss_res = float(np.sum((y - y_pred) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

        # Convert standardized slopes to raw-unit slopes for delta computation
        raw_slopes = beta[1:] / stds
        models[target] = {
            "features": features,
            "raw_slopes": dict(zip(features, raw_slopes.tolist())),
            "r2": r2,
            "n_obs": len(df),
            "label": METRIC_META[target]["label"],
        }

    return models


def predict_what_if(
    baseline: Dict[str, float],
    deltas: Dict[str, float],
    models: Dict[str, Dict],
) -> Dict[str, Dict[str, float]]:
    """Apply empirical marginal slopes to a baseline country/region state."""
    base_log_spend = float(np.log1p(max(baseline["health_spend_per_capita_usd"], 1.0)))
    new_spend = max(
        baseline["health_spend_per_capita_usd"] * (1.0 + deltas.get("spend_pct", 0.0) / 100.0),
        1.0,
    )
    delta_vec = {
        "beds_per_1000": deltas.get("beds_per_1000", 0.0),
        "doctors_per_1000": deltas.get("doctors_per_1000", 0.0),
        "nurses_per_1000": deltas.get("nurses_per_1000", 0.0),
        "vacancy_rate_pct": deltas.get("vacancy_rate_pct", 0.0),
        "burnout_index": deltas.get("burnout_index", 0.0),
        "log_spend": float(np.log1p(new_spend)) - base_log_spend,
    }

    bounds = {
        "ed_4hr_pct": (10.0, 99.5),
        "elective_wait_weeks": (1.0, 60.0),
        "icu_occupancy_pct": (20.0, 100.0),
        "readmission_30d_pct": (3.0, 35.0),
    }

    results: Dict[str, Dict[str, float]] = {}
    for target, m in models.items():
        base_val = float(baseline[target])
        shift = sum(m["raw_slopes"][f] * delta_vec[f] for f in m["features"])
        lo, hi = bounds[target]
        proj = float(np.clip(base_val + shift, lo, hi))
        results[target] = {
            "baseline": base_val,
            "projected": proj,
            "delta": proj - base_val,
            "r2": m["r2"],
        }
    return results
