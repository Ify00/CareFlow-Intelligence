"""Statistical analytics, benchmarking, and validated What-If scenario engine for CareFlow Intelligence."""

from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from data_loader import METRIC_META, aggregate_metrics, weighted_mean

# Ridge regularisation parameter (L2 penalty on standardised features; intercept unpenalised)
RIDGE_ALPHA: float = 1.5

# Physical validity bounds for simulator inputs (absolute post-adjustment values)
INPUT_PHYSICAL_BOUNDS: Dict[str, Tuple[float, float]] = {
    "beds_per_1000": (0.0, 30.0),
    "doctors_per_1000": (0.0, 15.0),
    "nurses_per_1000": (0.0, 40.0),
    "vacancy_rate_pct": (0.0, 100.0),
    "burnout_index": (0.0, 100.0),
    "health_spend_per_capita_usd": (1.0, 30000.0),
}

# Physical validity bounds for simulated outcome indicators
OUTPUT_PHYSICAL_BOUNDS: Dict[str, Tuple[float, float]] = {
    "ed_4hr_pct": (0.0, 100.0),
    "elective_wait_weeks": (0.0, 104.0),
    "icu_occupancy_pct": (0.0, 100.0),
    "readmission_30d_pct": (0.0, 100.0),
}

# Five-dimension radar definitions (spending intentionally excluded as a resilience proxy)
RADAR_DIMENSIONS: List[Dict[str, str]] = [
    {
        "name": "Emergency &<br>Elective Access",
        "plain_name": "Emergency & Elective Access",
        "formula": "50% ED 4-Hr Compliance (higher favourable) + 50% Regional Median Elective Wait (lower favourable)",
    },
    {
        "name": "Hospital<br>Capacity",
        "plain_name": "Hospital Capacity",
        "formula": "50% Hospital Beds / 1,000 (higher favourable) + 50% ICU Occupancy (lower favourable)",
    },
    {
        "name": "Clinical<br>Quality",
        "plain_name": "Clinical Quality",
        "formula": "50% 30-Day Emergency Readmissions (lower favourable) + 50% Excess Mortality / 100k (lower favourable)",
    },
    {
        "name": "Workforce<br>Density",
        "plain_name": "Workforce Density",
        "formula": "50% Practising Doctors / 1,000 (higher favourable) + 50% Practising Nurses / 1,000 (higher favourable)",
    },
    {
        "name": "Workforce<br>Wellbeing",
        "plain_name": "Workforce Wellbeing",
        "formula": "50% Staff Burnout Index (lower favourable) + 50% Clinical Vacancy Rate (lower favourable)",
    },
]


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


def compute_workforce_association(
    work_df: pd.DataFrame,
    x_col: str = "vacancy_rate_pct",
    y_col: str = "burnout_index",
) -> Dict[str, float | int]:
    """Compute observational Pearson association between two annual Q4 workforce metrics."""
    if work_df.empty or x_col not in work_df.columns or y_col not in work_df.columns:
        return {"r": float("nan"), "r2": float("nan"), "n": 0, "n_years": 0}
    sub = work_df[[x_col, y_col, "survey_year"]].dropna()
    if len(sub) < 3 or sub[x_col].std() == 0 or sub[y_col].std() == 0:
        return {"r": float("nan"), "r2": float("nan"), "n": int(len(sub)), "n_years": int(sub["survey_year"].nunique())}
    r = float(sub[x_col].corr(sub[y_col]))
    return {
        "r": r,
        "r2": r * r,
        "n": int(len(sub)),
        "n_years": int(sub["survey_year"].nunique()),
        "year_min": int(sub["survey_year"].min()),
        "year_max": int(sub["survey_year"].max()),
    }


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
    """Compute relative 0–100 scores across five operational, clinical, and workforce pillars.

    Notes:
      - Healthcare spending per capita is intentionally EXCLUDED so higher spending does not
        automatically inflate a country's comparative score; spending is presented independently.
      - Scores are min-max scaled (0–100, higher = more favourable) relative to the countries
        present in perf_df over the selected reporting period — this is a relative project-defined
        comparison tool, NOT an absolute international clinical standard.
    """
    all_countries = sorted(perf_df["country_name"].unique().tolist())

    p_metrics = [
        "ed_4hr_pct",
        "beds_per_1000",
        "elective_wait_weeks",
        "icu_occupancy_pct",
        "readmission_30d_pct",
        "excess_mortality_per_100k",
    ]
    w_metrics = ["doctors_per_1000", "nurses_per_1000", "burnout_index", "vacancy_rate_pct"]

    p_country = aggregate_metrics(perf_df, ["country_name"], p_metrics, weighted=weighted)
    w_country = aggregate_metrics(work_df, ["country_name"], w_metrics, weighted=weighted)
    merged = p_country.merge(w_country, on="country_name", how="left").set_index("country_name")

    if merged.empty or focus_country not in merged.index:
        return pd.DataFrame()

    def _norm(col: str, higher_better: bool) -> pd.Series:
        s = merged[col]
        valid = s.dropna()
        if valid.empty:
            return pd.Series(50.0, index=s.index)
        lo, hi = float(valid.min()), float(valid.max())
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

    valid_peers = [c for c in peer_countries if c in dims.index and c != focus_country]
    if not valid_peers:
        valid_peers = [c for c in all_countries if c != focus_country]

    focus_row = dims.loc[focus_country]
    peer_row = dims.loc[valid_peers].mean() if valid_peers else focus_row
    dataset_row = dims.mean()

    result = pd.DataFrame(
        {
            "Dimension": dims.columns,
            "Focus": focus_row.values.round(1),
            "Peer Cohort Mean": peer_row.values.round(1),
            "32-Country Mean": dataset_row.values.round(1),
        }
    )
    return result


def generate_executive_insights(
    perf_filtered: pd.DataFrame,
    work_filtered: pd.DataFrame,
    perf_all: pd.DataFrame,
    weighted: bool = True,
) -> List[Dict[str, str]]:
    """Generate dynamic dashboard insights computed directly from the filtered historical dataset."""
    insights: List[Dict[str, str]] = []
    if perf_filtered.empty:
        return insights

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
                "badge": "HIGHEST STRAIN (PROJECT INDEX)",
                "tone": "alert",
                "title": f"{top_strain['country_name']} ({latest_q_label})",
                "detail": (
                    f"Strain Index {top_strain['strain_index']:.1f}/100 · "
                    f"ICU {top_strain['icu_occupancy_pct']:.1f}% · "
                    f"ED 4-hr {top_strain['ed_4hr_pct']:.1f}% · "
                    f"Avg regional wait {top_strain['elective_wait_weeks']:.1f} wks"
                ),
            }
        )
        insights.append(
            {
                "badge": "LOWEST STRAIN (PROJECT INDEX)",
                "tone": "positive",
                "title": f"{low_strain['country_name']} ({latest_q_label})",
                "detail": (
                    f"Strain Index {low_strain['strain_index']:.1f}/100 · "
                    f"ED 4-hr {low_strain['ed_4hr_pct']:.1f}% · "
                    f"Avg regional wait {low_strain['elective_wait_weeks']:.1f} wks"
                ),
            }
        )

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
                "badge": "POST- vs PRE-PANDEMIC SHIFT",
                "tone": "warn",
                "title": f"Avg Regional Wait {wait_post - wait_pre:+.1f} wks",
                "detail": (
                    f"Selected cohort shifted from {wait_pre:.1f} to {wait_post:.1f} wks "
                    f"while ED 4-hr moved {ed_post - ed_pre:+.1f} pp ({ed_pre:.1f}% → {ed_post:.1f}%)."
                ),
            }
        )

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
                    "badge": f"ANNUAL Q4 WORKFORCE ({latest_yr})",
                    "tone": "info",
                    "title": f"{hot['country_name']} Burnout {hot['burnout_index']:.1f}/100",
                    "detail": f"Clinical vacancy rate recorded at {hot['vacancy_rate_pct']:.1f}% in the Q4 {latest_yr} survey.",
                }
            )

    return insights


def _fit_ridge_standardized(
    X_train: np.ndarray,
    y_train: np.ndarray,
    alpha: float = RIDGE_ALPHA,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Fit standardised Ridge Regression (L2 penalty = alpha, intercept unpenalised)."""
    means = X_train.mean(axis=0)
    stds = X_train.std(axis=0)
    stds[stds == 0.0] = 1.0
    X_std = (X_train - means) / stds
    X_design = np.column_stack([np.ones(len(X_std)), X_std])
    reg = np.eye(X_design.shape[1]) * float(alpha)
    reg[0, 0] = 0.0
    beta = np.linalg.pinv(X_design.T @ X_design + reg) @ (X_design.T @ y_train)
    return beta, means, stds


def _predict_ridge_standardized(
    X_eval: np.ndarray,
    beta: np.ndarray,
    means: np.ndarray,
    stds: np.ndarray,
) -> np.ndarray:
    X_std = (X_eval - means) / stds
    X_design = np.column_stack([np.ones(len(X_std)), X_std])
    return X_design @ beta


def _score_regression(y_true: np.ndarray, y_pred: np.ndarray) -> Tuple[float, float]:
    """Compute R² (preserving negative values) and RMSE."""
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else float("nan")
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    return r2, rmse


def fit_what_if_models(
    integrated_q4: pd.DataFrame,
    alpha: float = RIDGE_ALPHA,
    n_splits: int = 5,
    chrono_train_end_year: int = 2022,
) -> Dict[str, Dict]:
    """Fit standardised Ridge Regression (alpha=1.5) models with GroupKFold & chronological validation.

    Validation procedures (preventing health-system leakage and distinguishing in-sample fit):
      1. 5-Fold GroupKFold grouped by `system_id`: ensures no observations from the same
         health system appear in both training and validation folds (tests unseen-system
         generalisation). Reports out-of-fold R² (negative values preserved) and RMSE.
      2. Chronological holdout (Train <= 2022 -> Test >= 2023): evaluates performance on
         later post-pandemic periods.
      3. Training (in-sample) R² and RMSE reported separately for complete transparency.

    Features (levers):
      - beds_per_1000
      - doctors_per_1000
      - nurses_per_1000
      - vacancy_rate_pct
      - burnout_index
      - log_spend = log1p(health_spend_per_capita_usd)

    Targets:
      - ed_4hr_pct
      - elective_wait_weeks
      - icu_occupancy_pct
      - readmission_30d_pct
    """
    raw_feature_cols = [
        "beds_per_1000",
        "doctors_per_1000",
        "nurses_per_1000",
        "vacancy_rate_pct",
        "burnout_index",
        "health_spend_per_capita_usd",
    ]
    model_features = [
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

    required_cols = raw_feature_cols + targets + ["system_id", "survey_year"]
    missing_req = [c for c in required_cols if c not in integrated_q4.columns]
    if missing_req:
        return {
            target: {
                "reliable": False,
                "warning": f"Missing required columns: {', '.join(missing_req)}",
                "model_type": "Ridge Regression",
                "alpha": float(alpha),
                "n_obs": 0,
                "n_systems": 0,
                "label": METRIC_META[target]["label"],
            }
            for target in targets
        }

    df = integrated_q4.dropna(subset=required_cols).copy()
    n_obs = int(len(df))
    unique_systems = np.sort(df["system_id"].unique())
    n_systems = int(len(unique_systems))

    if n_obs < 25 or n_systems < max(2, n_splits):
        return {
            target: {
                "reliable": False,
                "warning": (
                    f"Insufficient data for reliable GroupKFold validation "
                    f"({n_obs} observations across {n_systems} health systems; requires >= 25 rows and >= {n_splits} systems)."
                ),
                "model_type": "Ridge Regression",
                "alpha": float(alpha),
                "n_obs": n_obs,
                "n_systems": n_systems,
                "label": METRIC_META[target]["label"],
            }
            for target in targets
        }

    df["log_spend"] = np.log1p(df["health_spend_per_capita_usd"].clip(lower=1.0))
    X = df[model_features].to_numpy(dtype=float)

    # Observed training ranges for extrapolation detection
    feature_ranges: Dict[str, Dict[str, float]] = {}
    for col in raw_feature_cols:
        vals = df[col].to_numpy(dtype=float)
        feature_ranges[col] = {
            "min": float(np.min(vals)),
            "p5": float(np.percentile(vals, 5)),
            "p95": float(np.percentile(vals, 95)),
            "max": float(np.max(vals)),
        }

    # Deterministic GroupKFold assignment by system_id (zero system overlap across folds)
    sys_to_fold = {int(sid): int(i % n_splits) for i, sid in enumerate(unique_systems)}
    fold_ids = df["system_id"].map(sys_to_fold).to_numpy()

    # Chronological holdout mask
    train_chrono = (df["survey_year"] <= chrono_train_end_year).to_numpy()
    test_chrono = (df["survey_year"] > chrono_train_end_year).to_numpy()
    has_chrono = int(train_chrono.sum()) >= 15 and int(test_chrono.sum()) >= 10
    yr_min, yr_max = int(df["survey_year"].min()), int(df["survey_year"].max())
    chrono_label = f"Train {yr_min}–{chrono_train_end_year} → Test {chrono_train_end_year + 1}–{yr_max}"

    models: Dict[str, Dict] = {}
    for target in targets:
        y = df[target].to_numpy(dtype=float)

        # Full-sample fit (used for scenario marginal slopes & training metrics)
        beta_full, means_full, stds_full = _fit_ridge_standardized(X, y, alpha=alpha)
        y_pred_train = _predict_ridge_standardized(X, beta_full, means_full, stds_full)
        train_r2, train_rmse = _score_regression(y, y_pred_train)

        # 5-Fold GroupKFold by system_id (out-of-fold predictions)
        oof_pred = np.zeros_like(y)
        fold_r2s: List[float] = []
        for k in range(n_splits):
            va_mask = fold_ids == k
            tr_mask = ~va_mask
            beta_k, mu_k, sd_k = _fit_ridge_standardized(X[tr_mask], y[tr_mask], alpha=alpha)
            pred_k = _predict_ridge_standardized(X[va_mask], beta_k, mu_k, sd_k)
            oof_pred[va_mask] = pred_k
            fr2, _ = _score_regression(y[va_mask], pred_k)
            fold_r2s.append(fr2)
        group_cv_r2, group_cv_rmse = _score_regression(y, oof_pred)

        # Chronological holdout validation
        if has_chrono:
            beta_c, mu_c, sd_c = _fit_ridge_standardized(X[train_chrono], y[train_chrono], alpha=alpha)
            pred_c = _predict_ridge_standardized(X[test_chrono], beta_c, mu_c, sd_c)
            chrono_r2, chrono_rmse = _score_regression(y[test_chrono], pred_c)
        else:
            chrono_r2, chrono_rmse = float("nan"), float("nan")

        raw_slopes = beta_full[1:] / stds_full
        models[target] = {
            "reliable": True,
            "warning": (
                "Weak or negative out-of-sample R² — linear levers have minimal explanatory power for this target."
                if group_cv_r2 <= 0.05
                else ""
            ),
            "model_type": "Ridge Regression",
            "alpha": float(alpha),
            "validation_method": f"{n_splits}-Fold GroupKFold (grouped by system_id)",
            "chrono_split_label": chrono_label if has_chrono else "Unavailable",
            "features": model_features,
            "raw_slopes": dict(zip(model_features, raw_slopes.tolist())),
            "feature_ranges": feature_ranges,
            "train_r2": train_r2,
            "train_rmse": train_rmse,
            "group_cv_r2": group_cv_r2,
            "group_cv_fold_r2_mean": float(np.mean(fold_r2s)),
            "group_cv_rmse": group_cv_rmse,
            "chrono_r2": chrono_r2,
            "chrono_rmse": chrono_rmse,
            "n_obs": n_obs,
            "n_systems": n_systems,
            "n_chrono_train": int(train_chrono.sum()),
            "n_chrono_test": int(test_chrono.sum()),
            "label": METRIC_META[target]["label"],
        }

    return models


def predict_what_if(
    baseline: Dict[str, float],
    deltas: Dict[str, float],
    models: Dict[str, Dict],
) -> Tuple[Dict[str, Dict[str, float]], Dict]:
    """Apply empirical Ridge marginal slopes to a baseline state with physical & range checks.

    Returns:
      (results_by_target, diagnostics)
    where `diagnostics` contains constrained scenario inputs, any physical validity
    violations caught, and extrapolation warnings outside the training data range.
    """
    raw_inputs = {
        "beds_per_1000": float(baseline["beds_per_1000"]) + float(deltas.get("beds_per_1000", 0.0)),
        "doctors_per_1000": float(baseline["doctors_per_1000"]) + float(deltas.get("doctors_per_1000", 0.0)),
        "nurses_per_1000": float(baseline["nurses_per_1000"]) + float(deltas.get("nurses_per_1000", 0.0)),
        "vacancy_rate_pct": float(baseline["vacancy_rate_pct"]) + float(deltas.get("vacancy_rate_pct", 0.0)),
        "burnout_index": float(baseline["burnout_index"]) + float(deltas.get("burnout_index", 0.0)),
        "health_spend_per_capita_usd": float(baseline["health_spend_per_capita_usd"])
        * (1.0 + float(deltas.get("spend_pct", 0.0)) / 100.0),
    }

    validity_errors: List[str] = []
    constrained_inputs: Dict[str, float] = {}
    for col, val in raw_inputs.items():
        lo, hi = INPUT_PHYSICAL_BOUNDS[col]
        if val < lo or val > hi:
            validity_errors.append(
                f"{METRIC_META[col]['short']} ({val:.2f}) violated valid physical bounds [{lo:g}, {hi:g}] and was constrained."
            )
            constrained_inputs[col] = float(np.clip(val, lo, hi))
        else:
            constrained_inputs[col] = val

    # Check extrapolation against observed training data ranges
    sample_model = next(iter(models.values()), {})
    feature_ranges: Dict[str, Dict[str, float]] = sample_model.get("feature_ranges", {})
    out_of_range_warnings: List[str] = []
    tail_warnings: List[str] = []

    for col, val in constrained_inputs.items():
        rng = feature_ranges.get(col)
        if not rng:
            continue
        short = METRIC_META[col]["short"]
        if val < rng["min"] or val > rng["max"]:
            out_of_range_warnings.append(
                f"{short} = {format_input_val(col, val)} is outside the observed training range "
                f"[{format_input_val(col, rng['min'])} – {format_input_val(col, rng['max'])}]."
            )
        elif val < rng["p5"] or val > rng["p95"]:
            tail_warnings.append(
                f"{short} = {format_input_val(col, val)} lies in the extreme outer 5% tail of training data "
                f"(5th–95th pct: {format_input_val(col, rng['p5'])} – {format_input_val(col, rng['p95'])})."
            )

    # Effective deltas after physical clamping
    base_log_spend = float(np.log1p(max(float(baseline["health_spend_per_capita_usd"]), 1.0)))
    new_log_spend = float(np.log1p(max(constrained_inputs["health_spend_per_capita_usd"], 1.0)))
    effective_deltas = {
        "beds_per_1000": constrained_inputs["beds_per_1000"] - float(baseline["beds_per_1000"]),
        "doctors_per_1000": constrained_inputs["doctors_per_1000"] - float(baseline["doctors_per_1000"]),
        "nurses_per_1000": constrained_inputs["nurses_per_1000"] - float(baseline["nurses_per_1000"]),
        "vacancy_rate_pct": constrained_inputs["vacancy_rate_pct"] - float(baseline["vacancy_rate_pct"]),
        "burnout_index": constrained_inputs["burnout_index"] - float(baseline["burnout_index"]),
        "log_spend": new_log_spend - base_log_spend,
    }

    output_clamp_warnings: List[str] = []
    results: Dict[str, Dict[str, float]] = {}
    for target, m in models.items():
        base_val = float(baseline[target])
        if not m.get("reliable", False):
            results[target] = {
                "baseline": base_val,
                "projected": float("nan"),
                "delta": float("nan"),
                "reliable": False,
                "warning": m.get("warning", "Model could not be reliably evaluated."),
                "train_r2": float("nan"),
                "group_cv_r2": float("nan"),
                "group_cv_rmse": float("nan"),
                "chrono_r2": float("nan"),
                "chrono_rmse": float("nan"),
            }
            continue

        shift = sum(m["raw_slopes"][f] * effective_deltas[f] for f in m["features"])
        raw_proj = base_val + shift
        lo, hi = OUTPUT_PHYSICAL_BOUNDS[target]
        proj = float(np.clip(raw_proj, lo, hi))
        if raw_proj < lo or raw_proj > hi:
            output_clamp_warnings.append(
                f"Unconstrained scenario estimate for {METRIC_META[target]['short']} ({raw_proj:.1f}) "
                f"exceeded valid range [{lo:g}, {hi:g}] and was bounded."
            )
        results[target] = {
            "baseline": base_val,
            "projected": proj,
            "delta": proj - base_val,
            "reliable": True,
            "warning": m.get("warning", ""),
            "train_r2": m["train_r2"],
            "train_rmse": m["train_rmse"],
            "group_cv_r2": m["group_cv_r2"],
            "group_cv_rmse": m["group_cv_rmse"],
            "chrono_r2": m["chrono_r2"],
            "chrono_rmse": m["chrono_rmse"],
        }

    # Substantial extrapolation severity
    if len(out_of_range_warnings) >= 1 or len(output_clamp_warnings) >= 1:
        severity = "high"
    elif len(tail_warnings) >= 2:
        severity = "moderate"
    else:
        severity = "none"

    diagnostics = {
        "scenario_inputs": constrained_inputs,
        "validity_errors": validity_errors,
        "out_of_range_warnings": out_of_range_warnings,
        "tail_warnings": tail_warnings,
        "output_clamp_warnings": output_clamp_warnings,
        "extrapolation_severity": severity,
    }
    return results, diagnostics


def format_input_val(col: str, val: float) -> str:
    if col == "health_spend_per_capita_usd":
        return f"${val:,.0f}"
    if col in ("vacancy_rate_pct",):
        return f"{val:.1f}%"
    if col in ("burnout_index",):
        return f"{val:.1f}"
    return f"{val:.2f}"
