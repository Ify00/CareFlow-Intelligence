"""CareFlow Intelligence — 32-Country & UK Health System Performance Analytics Platform."""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure sibling modules in application/ resolve whether invoked from repo root or application/
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analytics import (
    INPUT_PHYSICAL_BOUNDS,
    RADAR_DIMENSIONS,
    RIDGE_ALPHA,
    compute_ols_line,
    compute_phase_comparison,
    compute_radar_profile,
    compute_workforce_association,
    fit_what_if_models,
    format_input_val,
    generate_executive_insights,
    predict_what_if,
)
from data_loader import (
    INCOME_ORDER,
    METRIC_META,
    MODEL_ORDER,
    PERFORMANCE_METRICS,
    PHASE_COLORS,
    PHASE_ORDER,
    STRAIN_WEIGHTS,
    WORKFORCE_METRICS,
    aggregate_metrics,
    aggregation_label,
    format_metric,
    get_phase_bounds,
    load_all_data,
    weighted_mean,
)

# ---------------------------------------------------------------------------
# Page Configuration & Clinical-Intelligence Theme CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="CareFlow Intelligence | Health System Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1440px;
    }
    .cf-hero {
        background: linear-gradient(135deg, #0F172A 0%, #134E4A 100%);
        color: #F8FAFC;
        padding: 1.35rem 1.75rem;
        border-radius: 14px;
        margin-bottom: 0.9rem;
        box-shadow: 0 4px 20px rgba(15, 23, 42, 0.12);
    }
    .cf-hero h1 {
        margin: 0 0 0.25rem 0;
        font-size: 1.72rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .cf-hero p {
        margin: 0;
        color: #CBD5E1;
        font-size: 0.92rem;
    }
    .cf-pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 0.75rem;
    }
    .cf-pill {
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.20);
        color: #E2E8F0;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    .cf-pill-sdg {
        background: rgba(13, 148, 136, 0.35);
        border: 1px solid rgba(94, 234, 212, 0.45);
        color: #CCFBF1;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .cf-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(158px, 1fr));
        gap: 0.75rem;
        margin-bottom: 0.9rem;
    }
    .cf-insight-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
        gap: 0.75rem;
        margin-bottom: 0.4rem;
    }
    .cf-kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #0D9488;
        border-radius: 10px;
        padding: 0.85rem 0.95rem;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .cf-kpi-label {
        font-size: 0.73rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
        margin-bottom: 0.25rem;
        word-break: normal;
        overflow-wrap: normal;
    }
    .cf-kpi-val {
        font-size: 1.48rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.2;
        white-space: nowrap;
    }
    .cf-kpi-delta {
        font-size: 0.76rem;
        font-weight: 600;
        margin-top: 0.3rem;
    }
    .delta-good { color: #059669; }
    .delta-bad { color: #DC2626; }
    .delta-neutral { color: #64748B; }
    .cf-insight {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0D9488;
        border-radius: 8px;
        padding: 0.75rem 0.95rem;
    }
    .cf-insight.alert { border-left-color: #E11D48; }
    .cf-insight.warn { border-left-color: #D97706; }
    .cf-insight.positive { border-left-color: #059669; }
    .cf-insight.info { border-left-color: #2563EB; }
    .cf-badge {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: #475569;
        margin-bottom: 0.2rem;
    }
    .cf-insight-title {
        font-size: 0.94rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.2rem;
    }
    .cf-insight-detail {
        font-size: 0.81rem;
        color: #475569;
        line-height: 1.35;
    }
    .cf-disclaimer {
        background: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 0.6rem 0.95rem;
        font-size: 0.79rem;
        color: #475569;
        margin-bottom: 0.55rem;
        line-height: 1.42;
    }
    .cf-sdg-box {
        background: #F0FDFA;
        border: 1px solid #99F6E4;
        border-left: 4px solid #0D9488;
        border-radius: 8px;
        padding: 0.6rem 0.95rem;
        font-size: 0.79rem;
        color: #134E4A;
        margin-bottom: 0.9rem;
        line-height: 1.42;
    }
    div[data-testid="stTabs"] button[role="tab"] {
        font-weight: 600;
        font-size: 0.9rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PALETTE = [
    "#0D9488",
    "#1D4ED8",
    "#E11D48",
    "#D97706",
    "#7C3AED",
    "#059669",
    "#0284C7",
    "#DB2777",
    "#475569",
    "#65A30D",
]


def style_fig(fig: go.Figure, height: int = 440) -> go.Figure:
    """Apply consistent clean typography and layout defaults to Plotly figures."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=40, r=30, t=98, b=54),
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#0F172A"),
        title=dict(
            x=0.01,
            xanchor="left",
            y=0.98,
            yanchor="top",
            font=dict(size=14, color="#0F172A"),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            title_text="",
            font=dict(size=11),
        ),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=12),
    )
    return fig


def add_phase_shading(fig: go.Figure, dates_df: pd.DataFrame) -> go.Figure:
    """Add vertical background bands for Pandemic Phases on year_quarter axes."""
    short_labels = {
        "Pre-Pandemic": "Pre",
        "Acute Pandemic": "Acute",
        "Recovery": "Recov.",
        "Post-Pandemic": "Post",
    }
    bounds = get_phase_bounds(dates_df)
    for phase, x0, x1 in bounds:
        fig.add_vrect(
            x0=x0,
            x1=x1,
            fillcolor=PHASE_COLORS.get(phase, "rgba(148,163,184,0.1)"),
            opacity=1.0,
            layer="below",
            line_width=0,
            annotation_text=short_labels.get(phase, phase),
            annotation_position="top left",
            annotation_font_size=9,
            annotation_font_color="#475569",
        )
    return fig


def _build_kpi_card_html(
    metric_key: str,
    current_val: float,
    baseline_val: float | None = None,
    baseline_label: str = "vs Pre-Pandemic",
) -> str:
    meta = METRIC_META[metric_key]
    val_str = format_metric(metric_key, current_val)
    delta_html = ""
    if (
        baseline_val is not None
        and not np.isnan(baseline_val)
        and not np.isnan(current_val)
    ):
        diff = current_val - baseline_val
        higher_better = meta["higher_is_better"]
        if abs(diff) < 1e-6 or higher_better is None:
            cls = "delta-neutral"
        elif (diff > 0 and higher_better) or (diff < 0 and not higher_better):
            cls = "delta-good"
        else:
            cls = "delta-bad"
        sign = "+" if diff > 0 else ""
        if metric_key == "health_spend_per_capita_usd":
            diff_str = f"{sign}${diff:,.0f}"
        elif meta["unit"] == "%":
            diff_str = f"{sign}{diff:.1f} pp"
        elif metric_key in ("beds_per_1000", "mortality_per_1000", "doctors_per_1000", "nurses_per_1000"):
            diff_str = f"{sign}{diff:.2f}"
        else:
            diff_str = f"{sign}{diff:.1f}"
        delta_html = f'<div class="cf-kpi-delta {cls}">{diff_str} {baseline_label}</div>'

    return (
        f'<div class="cf-kpi-card">'
        f'<div class="cf-kpi-label">{meta["short"]}</div>'
        f'<div class="cf-kpi-val">{val_str}</div>'
        f'{delta_html}'
        f'</div>'
    )


def render_kpi_grid(cards: list[tuple[str, float, float | None, str]]) -> None:
    """Render a responsive equal-height grid of KPI cards."""
    inner = "".join(_build_kpi_card_html(mk, cur, base, lbl) for mk, cur, base, lbl in cards)
    st.markdown(f'<div class="cf-kpi-grid">{inner}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Load Data
# ---------------------------------------------------------------------------
data = load_all_data()
countries_df = data["countries"]
dates_df = data["dates"]
systems_df = data["systems"]
perf_df = data["perf"]
work_df = data["work"]
integrated_q4_df = data["integrated_q4"]

all_quarters = dates_df["year_quarter"].tolist()
quarter_to_id = dict(zip(dates_df["year_quarter"], dates_df["date_id"]))
latest_dataset_quarter = all_quarters[-1]


# ---------------------------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🏥 CareFlow Intelligence")
    st.caption(f"32-Country & UK Historical Analysis · 2018 Q1–{latest_dataset_quarter}")
    st.divider()

    st.markdown("#### 1. Time Horizon")
    q_start, q_end = st.select_slider(
        "Quarter Range",
        options=all_quarters,
        value=(all_quarters[0], all_quarters[-1]),
    )
    sel_phases = st.multiselect(
        "Pandemic Phases",
        options=PHASE_ORDER,
        default=PHASE_ORDER,
    )

    st.markdown("#### 2. Cohort & Country Selection")
    preset = st.selectbox(
        "Quick Country Preset",
        options=[
            "All 32 Dataset Countries",
            "UK & High-Income Peers (19)",
            "G7 + Nordic Benchmark (11)",
            "OECD Members (21)",
            "EU Members + UK (11)",
            "Low & Middle Income (13)",
            "Beveridge Systems (12)",
            "Bismarck Systems (8)",
        ],
        index=0,
    )

    all_who = sorted(countries_df["who_region"].unique().tolist())
    sel_who = st.multiselect("WHO Region", options=all_who, default=all_who)
    sel_income = st.multiselect("Income Group", options=INCOME_ORDER, default=INCOME_ORDER)
    sel_models = st.multiselect("Healthcare Model", options=MODEL_ORDER, default=MODEL_ORDER)

    if preset == "UK & High-Income Peers (19)":
        preset_countries = countries_df[countries_df["income_group"] == "High income"]["country_name"].tolist()
    elif preset == "G7 + Nordic Benchmark (11)":
        preset_countries = [
            "United Kingdom",
            "United States",
            "Canada",
            "France",
            "Germany",
            "Italy",
            "Japan",
            "Sweden",
            "Norway",
            "Denmark",
            "Finland",
        ]
    elif preset == "OECD Members (21)":
        preset_countries = countries_df[countries_df["is_oecd_member"]]["country_name"].tolist()
    elif preset == "EU Members + UK (11)":
        preset_countries = countries_df[
            countries_df["is_eu_member"] | (countries_df["iso3"] == "GBR")
        ]["country_name"].tolist()
    elif preset == "Low & Middle Income (13)":
        preset_countries = countries_df[countries_df["income_group"] != "High income"]["country_name"].tolist()
    elif preset == "Beveridge Systems (12)":
        preset_countries = countries_df[countries_df["healthcare_model"] == "Beveridge"]["country_name"].tolist()
    elif preset == "Bismarck Systems (8)":
        preset_countries = countries_df[countries_df["healthcare_model"] == "Bismarck"]["country_name"].tolist()
    else:
        preset_countries = countries_df["country_name"].tolist()

    eligible_countries = countries_df[
        countries_df["who_region"].isin(sel_who)
        & countries_df["income_group"].isin(sel_income)
        & countries_df["healthcare_model"].isin(sel_models)
        & countries_df["country_name"].isin(preset_countries)
    ]["country_name"].tolist()

    sel_countries = st.multiselect(
        "Countries",
        options=sorted(countries_df["country_name"].tolist()),
        default=eligible_countries,
    )

    st.markdown("#### 3. Aggregation Method")
    weighted_agg = st.toggle(
        "Population-Weighted Regional Average",
        value=True,
        help=(
            "Weights simulated regional records by `population_thousands`. Note: a population-weighted "
            "average of regional medians (e.g., elective waiting weeks) is not a true national median, "
            "and weighted regional rates do not recreate pooled patient-level denominators."
        ),
    )
    st.caption(
        f"**Active Rollup:** {aggregation_label(weighted_agg)}"
    )
    st.divider()
    st.caption(
        f"**Active Scope:** {len(sel_countries)} / 32 countries · {q_start} → {q_end} "
        f"(Latest available data: **{latest_dataset_quarter}**)"
    )

# Apply global filters
id_start, id_end = quarter_to_id[q_start], quarter_to_id[q_end]

perf_f = perf_df[
    perf_df["date_id"].between(id_start, id_end)
    & perf_df["pandemic_phase"].isin(sel_phases)
    & perf_df["country_name"].isin(sel_countries)
].copy()

work_f = work_df[
    work_df["date_id"].between(id_start, id_end)
    & work_df["pandemic_phase"].isin(sel_phases)
    & work_df["country_name"].isin(sel_countries)
].copy()

integrated_f = integrated_q4_df[
    integrated_q4_df["date_id"].between(id_start, id_end)
    & integrated_q4_df["pandemic_phase"].isin(sel_phases)
    & integrated_q4_df["country_name"].isin(sel_countries)
].copy()

dates_f = dates_df[
    dates_df["date_id"].between(id_start, id_end)
    & dates_df["pandemic_phase"].isin(sel_phases)
].copy()

# ---------------------------------------------------------------------------
# Hero Banner, Historical/Synthetic Notice & SDG 12 Alignment
# ---------------------------------------------------------------------------
n_regions_active = int(perf_f["system_id"].nunique()) if not perf_f.empty else 0
n_quarters_active = int(perf_f["date_id"].nunique()) if not perf_f.empty else 0
total_pop_m = (
    countries_df[countries_df["country_name"].isin(sel_countries)]["population_millions"].sum()
    if sel_countries
    else 0.0
)

st.markdown(
    f"""
    <div class="cf-hero">
        <h1>🏥 CareFlow Intelligence — Health System Performance & Operational Efficiency</h1>
        <p>Historical & simulated decision-support platform analysing hospital capacity, emergency delays, elective waits, avoidable readmissions, workforce burnout, disease burden, and expenditure across 32 reference countries (2018 Q1–{latest_dataset_quarter}).</p>
        <div class="cf-pill-row">
            <span class="cf-pill">🌍 {len(sel_countries)} / 32 Reference Countries</span>
            <span class="cf-pill">🏥 {n_regions_active} / 212 Simulated Regions</span>
            <span class="cf-pill">📅 {n_quarters_active} Quarters (Latest: {latest_dataset_quarter})</span>
            <span class="cf-pill">👥 {total_pop_m:,.1f}M Reference Population</span>
            <span class="cf-pill">⚖️ {'Pop.-Weighted Regional Avg' if weighted_agg else 'Unweighted Regional Mean'}</span>
            <span class="cf-pill-sdg">♻️ SDG 12: Operational Resource Efficiency</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="cf-disclaimer">
        <strong>Historical & Synthetic Data Notice:</strong> This dashboard analyses historical and simulated records ending in <strong>{latest_dataset_quarter}</strong> (not live hospital monitoring). Regional health-system records (212 synthetic regions) do not represent real states, provinces, or administrative boundaries.
        <em>Population-weighted averages of regional medians</em> (such as elective waiting weeks) are not true national patient-level medians, and weighted regional rates do not recreate pooled patient-level statistics.
        <em>Mortality, cardiovascular prevalence, and cancer incidence are crude all-age rates</em>, whereas <em>diabetes prevalence (20–79) is age-adjusted</em>. Eastern Mediterranean (Egypt) and South-East Asia (India) each contain one country.
    </div>
    <div class="cf-sdg-box">
        <strong>SDG 12 Alignment (Responsible Consumption &amp; Production):</strong> CareFlow Intelligence supports SDG 12 through healthcare operational efficiency and resource-use decision support—tracking operational inefficiency proxies including avoidable 30-day readmissions, prolonged length of stay, emergency department delays, hospital capacity pressure, workforce shortages/burnout, and healthcare expenditure. <strong>The supplied dataset does not directly measure physical medical waste, medicine expiry, procurement volumes or carbon emissions.</strong>
    </div>
    """,
    unsafe_allow_html=True,
)

if perf_f.empty:
    st.warning(
        "No records match the current sidebar filters. Please widen your country, pandemic phase, or quarter selection."
    )
    st.stop()


# ---------------------------------------------------------------------------
# Six Analytical Tabs (Existing Structure Preserved)
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "📊 Executive Command",
        "🇬🇧 UK & Global Benchmarking",
        "🏥 Hospital Operations & Strain",
        "👩‍⚕️ Workforce & Burnout",
        "🧬 Disease Burden & Spend",
        "🎛️ What-If Simulator & Data",
    ]
)


# ===========================================================================
# TAB 1: EXECUTIVE COMMAND CENTER
# ===========================================================================
with tab1:
    latest_did = int(perf_f["date_id"].max())
    latest_label = str(perf_f.loc[perf_f["date_id"] == latest_did, "year_quarter"].iloc[0])
    latest_perf = perf_f[perf_f["date_id"] == latest_did]

    pre_perf_cohort = perf_df[
        perf_df["country_name"].isin(sel_countries)
        & (perf_df["pandemic_phase"] == "Pre-Pandemic")
    ]

    w_cur = latest_perf["population_thousands"] if weighted_agg else None
    w_pre = pre_perf_cohort["population_thousands"] if weighted_agg else None

    if not work_f.empty:
        latest_wy = int(work_f["survey_year"].max())
        latest_work = work_f[work_f["survey_year"] == latest_wy]
        pre_work_cohort = work_df[
            work_df["country_name"].isin(sel_countries)
            & (work_df["survey_year"].isin([2018, 2019]))
        ]
        burnout_cur = weighted_mean(
            latest_work["burnout_index"],
            latest_work["population_thousands"] if weighted_agg else None,
        )
        burnout_pre = weighted_mean(
            pre_work_cohort["burnout_index"],
            pre_work_cohort["population_thousands"] if weighted_agg else None,
        )
        wf_period_txt = f"Annual Q4 Workforce Survey: **{latest_wy} Q4**"
    else:
        burnout_cur, burnout_pre = float("nan"), float("nan")
        wf_period_txt = "Annual Q4 Workforce Survey: **No Q4 inside selected range**"

    st.caption(
        f"Headline KPIs show **{latest_label}** ({wf_period_txt}; latest dataset period: **{latest_dataset_quarter}**) "
        f"using **{aggregation_label(weighted_agg)}** compared against the selected cohort's **Pre-Pandemic (2018 Q1–2020 Q1)** baseline. "
        f"*Elective Wait represents the {aggregation_label(weighted_agg, 'elective_wait_weeks').lower()}.*"
    )
    render_kpi_grid(
        [
            ("ed_4hr_pct", weighted_mean(latest_perf["ed_4hr_pct"], w_cur), weighted_mean(pre_perf_cohort["ed_4hr_pct"], w_pre), "vs Pre-Pandemic"),
            ("elective_wait_weeks", weighted_mean(latest_perf["elective_wait_weeks"], w_cur), weighted_mean(pre_perf_cohort["elective_wait_weeks"], w_pre), "vs Pre-Pandemic"),
            ("icu_occupancy_pct", weighted_mean(latest_perf["icu_occupancy_pct"], w_cur), weighted_mean(pre_perf_cohort["icu_occupancy_pct"], w_pre), "vs Pre-Pandemic"),
            ("excess_mortality_per_100k", weighted_mean(latest_perf["excess_mortality_per_100k"], w_cur), weighted_mean(pre_perf_cohort["excess_mortality_per_100k"], w_pre), "vs Pre-Pandemic"),
            ("health_spend_per_capita_usd", weighted_mean(latest_perf["health_spend_per_capita_usd"], w_cur), weighted_mean(pre_perf_cohort["health_spend_per_capita_usd"], w_pre), "vs Pre-Pandemic"),
            ("burnout_index", burnout_cur, burnout_pre, "vs 2018–19 Q4"),
        ]
    )

    # Dynamic Dashboard Insights computed directly from filtered data
    insights = generate_executive_insights(perf_f, work_f, perf_df, weighted=weighted_agg)
    if insights:
        ins_html = "".join(
            f'<div class="cf-insight {ins["tone"]}">'
            f'<div class="cf-badge">{ins["badge"]}</div>'
            f'<div class="cf-insight-title">{ins["title"]}</div>'
            f'<div class="cf-insight-detail">{ins["detail"]}</div>'
            f'</div>'
            for ins in insights
        )
        st.markdown(f'<div class="cf-insight-grid">{ins_html}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Row 2: 32-Country Comparative Healthcare Map + Country Ranking Bar
    c_map_ctrl1, c_map_ctrl2 = st.columns([2, 1])
    with c_map_ctrl1:
        map_metric = st.selectbox(
            "32-Country Comparative Map Indicator",
            options=PERFORMANCE_METRICS + WORKFORCE_METRICS,
            index=PERFORMANCE_METRICS.index("strain_index"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="exec_map_metric",
        )
    with c_map_ctrl2:
        map_period = st.radio(
            "Map Snapshot",
            options=["Latest Selected Quarter", "Selected Period Average"],
            horizontal=True,
            key="exec_map_period",
        )

    is_wf_metric = METRIC_META[map_metric]["table"] == "workforce"
    src_df = work_f if is_wf_metric else perf_f
    if src_df.empty:
        st.info("No data available for this indicator in the selected quarter window (workforce data is collected annually in Q4 only).")
    else:
        if map_period == "Latest Selected Quarter":
            snap_id = src_df["date_id"].max()
            snap_label = src_df.loc[src_df["date_id"] == snap_id, "year_quarter"].iloc[0]
            map_src = src_df[src_df["date_id"] == snap_id]
        else:
            snap_label = f"{q_start} – {q_end} Avg"
            map_src = src_df

        map_agg = aggregate_metrics(
            map_src,
            ["iso3", "country_name", "who_region", "income_group", "healthcare_model"],
            [map_metric],
            weighted=weighted_agg,
        )
        agg_desc_map = aggregation_label(weighted_agg, map_metric)

        higher_better = METRIC_META[map_metric]["higher_is_better"]
        if higher_better is True:
            color_scale = "Tealgrn"
        elif higher_better is False:
            color_scale = "YlOrRd"
        else:
            color_scale = "Blues"

        col_map, col_rank = st.columns([3, 2])
        with col_map:
            fig_map = px.choropleth(
                map_agg,
                locations="iso3",
                color=map_metric,
                hover_name="country_name",
                hover_data={
                    "iso3": False,
                    "who_region": True,
                    "income_group": True,
                    "healthcare_model": True,
                    map_metric: ":.2f",
                },
                labels={
                    map_metric: f"{METRIC_META[map_metric]['short']} ({METRIC_META[map_metric]['unit']})",
                },
                color_continuous_scale=color_scale,
                title=f"32-Country Comparative Healthcare Map: {METRIC_META[map_metric]['short']} ({snap_label})",
            )
            fig_map.update_geos(
                showframe=False,
                showcoastlines=True,
                coastlinecolor="#CBD5E1",
                projection_type="natural earth",
                bgcolor="rgba(0,0,0,0)",
            )
            style_fig(fig_map, height=430)
            fig_map.update_layout(
                margin=dict(l=0, r=0, t=56, b=0),
                coloraxis_colorbar=dict(thickness=12, len=0.72),
            )
            st.plotly_chart(fig_map, width="stretch")
            st.caption(
                f"Coverage: **{len(map_agg)} of 32** reference countries in this dataset (unshaded countries are outside the 32-country dataset). "
                f"Aggregation: *{agg_desc_map}*. {METRIC_META[map_metric]['note']}"
            )

        with col_rank:
            ascending = True if higher_better is True else False
            rank_df = map_agg.sort_values(map_metric, ascending=not ascending).head(12)
            fig_rank = px.bar(
                rank_df.sort_values(map_metric, ascending=True),
                x=map_metric,
                y="country_name",
                color="income_group",
                orientation="h",
                color_discrete_sequence=PALETTE,
                category_orders={"income_group": INCOME_ORDER},
                title=f"Top 12 ({METRIC_META[map_metric]['short']}, {snap_label})",
                labels={map_metric: f"{METRIC_META[map_metric]['short']} ({METRIC_META[map_metric]['unit']})", "country_name": ""},
            )
            style_fig(fig_rank, height=430)
            st.plotly_chart(fig_rank, width="stretch")

    st.markdown("---")

    # Row 3: Pandemic Phase Trajectory Explorer
    st.subheader("Historical Pandemic Phase Trajectory (2018 Q1 – 2024 Q4)")
    tc1, tc2, tc3 = st.columns([2, 2, 2])
    with tc1:
        ts_metric_1 = st.selectbox(
            "Primary Trend Metric",
            options=PERFORMANCE_METRICS,
            index=PERFORMANCE_METRICS.index("ed_4hr_pct"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="ts_m1",
        )
    with tc2:
        ts_metric_2 = st.selectbox(
            "Secondary Trend Metric",
            options=PERFORMANCE_METRICS,
            index=PERFORMANCE_METRICS.index("elective_wait_weeks"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="ts_m2",
        )
    with tc3:
        ts_group_by = st.selectbox(
            "Breakdown Series By",
            options=["income_group", "healthcare_model", "who_region", "country_name"],
            format_func=lambda x: {
                "income_group": "World Bank Income Group",
                "healthcare_model": "Healthcare Financing Model",
                "who_region": "WHO Region",
                "country_name": "Selected Countries (Top 8 by Pop.)",
            }[x],
            key="ts_group",
        )

    ts_src = perf_f.copy()
    if ts_group_by == "country_name" and ts_src["country_name"].nunique() > 8:
        top8 = (
            countries_df[countries_df["country_name"].isin(sel_countries)]
            .sort_values("population_millions", ascending=False)
            .head(8)["country_name"]
            .tolist()
        )
        if "United Kingdom" in sel_countries and "United Kingdom" not in top8:
            top8[-1] = "United Kingdom"
        ts_src = ts_src[ts_src["country_name"].isin(top8)]

    ts_agg = aggregate_metrics(
        ts_src,
        ["date_id", "year_quarter", ts_group_by],
        list(dict.fromkeys([ts_metric_1, ts_metric_2])),
        weighted=weighted_agg,
    ).sort_values("date_id")

    col_ts1, col_ts2 = st.columns(2)
    for col, mk in [(col_ts1, ts_metric_1), (col_ts2, ts_metric_2)]:
        with col:
            agg_txt = aggregation_label(weighted_agg, mk)
            fig_ts = px.line(
                ts_agg,
                x="year_quarter",
                y=mk,
                color=ts_group_by,
                markers=True,
                color_discrete_sequence=PALETTE,
                title=f"{METRIC_META[mk]['short']} ({agg_txt})",
                labels={"year_quarter": "Quarter", mk: f"{METRIC_META[mk]['short']} ({METRIC_META[mk]['unit']})"},
            )
            add_phase_shading(fig_ts, dates_f)
            fig_ts.update_xaxes(tickangle=-45, nticks=10)
            style_fig(fig_ts, height=415)
            st.plotly_chart(fig_ts, width="stretch")


# ===========================================================================
# TAB 2: UK & GLOBAL PEER BENCHMARKING
# ===========================================================================
with tab2:
    st.subheader("Focus Country vs. 32-Country Peer Cohorts")
    available_focus = sorted(perf_f["country_name"].unique().tolist())
    default_focus_idx = (
        available_focus.index("United Kingdom") if "United Kingdom" in available_focus else 0
    )

    bc1, bc2, bc3 = st.columns([2, 2, 2])
    with bc1:
        focus_country = st.selectbox(
            "Focus Country",
            options=available_focus,
            index=default_focus_idx,
            key="bench_focus",
        )
    with bc2:
        peer_mode = st.selectbox(
            "Peer Cohort Definition",
            options=[
                "Same Income Group",
                "Same Healthcare Model",
                "OECD Members (21)",
                "EU Members (10)",
                "All Other Selected Countries",
            ],
            index=0,
            key="bench_peer_mode",
        )
    with bc3:
        bench_metric = st.selectbox(
            "Phase Shift Spotlight Metric",
            options=PERFORMANCE_METRICS,
            index=PERFORMANCE_METRICS.index("elective_wait_weeks"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="bench_metric",
        )

    f_row = countries_df[countries_df["country_name"] == focus_country].iloc[0]
    if peer_mode == "Same Income Group":
        peer_list = countries_df[
            (countries_df["income_group"] == f_row["income_group"])
            & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    elif peer_mode == "Same Healthcare Model":
        peer_list = countries_df[
            (countries_df["healthcare_model"] == f_row["healthcare_model"])
            & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    elif peer_mode == "OECD Members (21)":
        peer_list = countries_df[
            countries_df["is_oecd_member"] & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    elif peer_mode == "EU Members (10)":
        peer_list = countries_df[
            countries_df["is_eu_member"] & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    else:
        peer_list = [c for c in sel_countries if c != focus_country]

    # Independent Financial Indicator Context (kept separate from the operational radar)
    sub_all_time = perf_df[perf_df["date_id"].between(id_start, id_end)].copy()
    f_spend_w = weighted_mean(
        sub_all_time[sub_all_time["country_name"] == focus_country]["health_spend_per_capita_usd"],
        sub_all_time[sub_all_time["country_name"] == focus_country]["population_thousands"] if weighted_agg else None,
    )
    p_spend_w = weighted_mean(
        sub_all_time[sub_all_time["country_name"].isin(peer_list)]["health_spend_per_capita_usd"],
        sub_all_time[sub_all_time["country_name"].isin(peer_list)]["population_thousands"] if weighted_agg else None,
    )

    st.caption(
        f"**{focus_country}** ({f_row['who_region']} · {f_row['income_group']} · {f_row['healthcare_model']} · "
        f"Ref. Pop: {f_row['population_millions']:.1f}M) benchmarked against **{len(peer_list)} peer countries** ({peer_mode}) "
        f"within the 32-country dataset. **Independent Financial Context ({q_start}–{q_end}):** "
        f"{focus_country} Spend/Capita = **${f_spend_w:,.0f}** vs. {peer_mode} = **${p_spend_w:,.0f}** "
        f"*(expenditure is displayed separately and excluded from the operational radar below)*."
    )

    col_radar, col_trend = st.columns([2, 3])
    with col_radar:
        radar_perf_slice = perf_df[perf_df["date_id"].between(id_start, id_end)]
        radar_work_slice = work_df[work_df["date_id"].between(id_start, id_end)]
        radar_df = compute_radar_profile(
            radar_perf_slice,
            radar_work_slice,
            focus_country,
            peer_list,
            weighted=weighted_agg,
        )
        if not radar_df.empty:
            fig_rad = go.Figure()
            dims = radar_df["Dimension"].tolist()
            dims_closed = dims + [dims[0]]

            for series_name, col_key, color, fill in [
                (focus_country, "Focus", "#0D9488", "rgba(13, 148, 136, 0.22)"),
                (f"{peer_mode} Mean", "Peer Cohort Mean", "#1D4ED8", "rgba(29, 78, 216, 0.10)"),
                ("32-Country Mean", "32-Country Mean", "#94A3B8", "rgba(148, 163, 184, 0.05)"),
            ]:
                vals = radar_df[col_key].tolist()
                fig_rad.add_trace(
                    go.Scatterpolar(
                        r=vals + [vals[0]],
                        theta=dims_closed,
                        fill="toself",
                        fillcolor=fill,
                        line=dict(color=color, width=2.5 if col_key == "Focus" else 1.8),
                        name=series_name,
                    )
                )
            fig_rad.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 100], tickfont_size=10),
                    angularaxis=dict(tickfont_size=11),
                ),
                title=f"5-Pillar Relative Comparison Profile ({q_start}–{q_end})",
            )
            style_fig(fig_rad, height=440)
            fig_rad.update_layout(margin=dict(l=72, r=72, t=92, b=38))
            st.plotly_chart(fig_rad, width="stretch")

            with st.expander("ℹ️ How This Relative Radar Profile Is Calculated"):
                st.markdown(
                    f"""
                    - **Project-Defined Relative Tool:** Scores (`0–100`, higher = more favourable) are min-max normalised **across all 32 countries in the dataset over the selected reporting window ({q_start}–{q_end})**. They represent relative standing within this synthetic dataset—**not an absolute international healthcare standard or clinically validated resilience score**.
                    - **Why Spending Is Excluded:** Healthcare expenditure per capita is intentionally omitted so higher spending does not automatically inflate a country's score; spending is shown independently above and in Tab 5.
                    """
                )
                for rd in RADAR_DIMENSIONS:
                    st.markdown(f"- **{rd['plain_name']}**: {rd['formula']}")

    with col_trend:
        focus_ts = aggregate_metrics(
            sub_all_time[sub_all_time["country_name"] == focus_country],
            ["date_id", "year_quarter"],
            [bench_metric],
            weighted=weighted_agg,
        )
        focus_ts["Group"] = focus_country

        peer_ts = aggregate_metrics(
            sub_all_time[sub_all_time["country_name"].isin(peer_list)],
            ["date_id", "year_quarter"],
            [bench_metric],
            weighted=weighted_agg,
        )
        peer_ts["Group"] = f"{peer_mode} Mean"

        glob_ts = aggregate_metrics(
            sub_all_time,
            ["date_id", "year_quarter"],
            [bench_metric],
            weighted=weighted_agg,
        )
        glob_ts["Group"] = "32-Country Mean"

        comp_ts = pd.concat([focus_ts, peer_ts, glob_ts], ignore_index=True).sort_values("date_id")
        agg_txt_b = aggregation_label(weighted_agg, bench_metric)
        fig_comp = px.line(
            comp_ts,
            x="year_quarter",
            y=bench_metric,
            color="Group",
            markers=True,
            color_discrete_map={
                focus_country: "#0D9488",
                f"{peer_mode} Mean": "#1D4ED8",
                "32-Country Mean": "#94A3B8",
            },
            title=f"{focus_country} vs Peers — {METRIC_META[bench_metric]['short']} ({agg_txt_b})",
            labels={"year_quarter": "Quarter", bench_metric: f"{METRIC_META[bench_metric]['short']} ({METRIC_META[bench_metric]['unit']})"},
        )
        add_phase_shading(fig_comp, dates_f)
        fig_comp.update_xaxes(tickangle=-45, nticks=10)
        style_fig(fig_comp, height=440)
        st.plotly_chart(fig_comp, width="stretch")

    # Side-by-side Weighted vs. Unweighted Transparency Table for Focus vs Peers
    with st.expander(f"⚖️ Weighted vs. Unweighted Aggregation Comparison ({focus_country} vs. {peer_mode}, {q_start}–{q_end})"):
        cmp_metrics = ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "beds_per_1000", "health_spend_per_capita_usd", "strain_index"]
        f_sub = sub_all_time[sub_all_time["country_name"] == focus_country]
        p_sub = sub_all_time[sub_all_time["country_name"].isin(peer_list)]
        cmp_rows = []
        for mk in cmp_metrics:
            cmp_rows.append(
                {
                    "Indicator": METRIC_META[mk]["short"],
                    "Unit": METRIC_META[mk]["unit"],
                    f"{focus_country} (Pop.-Wtd)": round(weighted_mean(f_sub[mk], f_sub["population_thousands"]), 2),
                    f"{focus_country} (Unweighted)": round(weighted_mean(f_sub[mk], None), 2),
                    f"{peer_mode} (Pop.-Wtd)": round(weighted_mean(p_sub[mk], p_sub["population_thousands"]), 2),
                    f"{peer_mode} (Unweighted)": round(weighted_mean(p_sub[mk], None), 2),
                }
            )
        st.dataframe(pd.DataFrame(cmp_rows), width="stretch", hide_index=True)
        st.caption(
            "Population weighting weights simulated regions by `population_thousands`. For `Elective Wait`, both columns represent averages of regional medians (not true national patient-level medians)."
        )

    st.markdown("---")

    # Phase Shift Dumbbell (Pre-Pandemic vs Post-Pandemic) + Healthcare Model Boxplot
    col_dumb, col_model = st.columns([3, 2])
    with col_dumb:
        phase_df = compute_phase_comparison(
            perf_df[perf_df["country_name"].isin(sel_countries)],
            bench_metric,
            group_col="country_name",
            weighted=weighted_agg,
        ).dropna(subset=["Pre-Pandemic", "Post-Pandemic"])

        if not phase_df.empty:
            phase_df = phase_df.sort_values("net_change_post_vs_pre", ascending=False)
            if len(phase_df) > 16:
                top_part = phase_df.head(8)
                bot_part = phase_df.tail(7)
                focus_part = phase_df[phase_df["country_name"] == focus_country]
                phase_plot = (
                    pd.concat([top_part, bot_part, focus_part])
                    .drop_duplicates(subset=["country_name"])
                    .sort_values("Post-Pandemic")
                )
            else:
                phase_plot = phase_df.sort_values("Post-Pandemic")

            fig_dumb = go.Figure()
            for _, r in phase_plot.iterrows():
                is_focus = r["country_name"] == focus_country
                fig_dumb.add_trace(
                    go.Scatter(
                        x=[r["Pre-Pandemic"], r["Post-Pandemic"]],
                        y=[r["country_name"], r["country_name"]],
                        mode="lines",
                        line=dict(
                            color="#0D9488" if is_focus else "#CBD5E1",
                            width=3.5 if is_focus else 2.0,
                        ),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )
            fig_dumb.add_trace(
                go.Scatter(
                    x=phase_plot["Pre-Pandemic"],
                    y=phase_plot["country_name"],
                    mode="markers",
                    name="Pre-Pandemic (2018–2020 Q1)",
                    marker=dict(color="#64748B", size=9),
                )
            )
            fig_dumb.add_trace(
                go.Scatter(
                    x=phase_plot["Post-Pandemic"],
                    y=phase_plot["country_name"],
                    mode="markers",
                    name="Post-Pandemic (2023–2024)",
                    marker=dict(color="#E11D48", size=10, symbol="diamond"),
                )
            )
            fig_dumb.update_layout(
                title=f"Pre- vs Post-Pandemic Shift — {METRIC_META[bench_metric]['short']} ({agg_txt_b})",
                xaxis_title=f"{METRIC_META[bench_metric]['short']} ({METRIC_META[bench_metric]['unit']})",
                yaxis_title="",
            )
            style_fig(fig_dumb, height=450)
            st.plotly_chart(fig_dumb, width="stretch")

    with col_model:
        model_country = aggregate_metrics(
            perf_f,
            ["country_name", "healthcare_model", "income_group"],
            [bench_metric],
            weighted=weighted_agg,
        )
        fig_box = px.box(
            model_country,
            x="healthcare_model",
            y=bench_metric,
            color="healthcare_model",
            points="all",
            hover_name="country_name",
            category_orders={"healthcare_model": MODEL_ORDER},
            color_discrete_sequence=PALETTE,
            title=f"{METRIC_META[bench_metric]['short']} by Financing Model",
            labels={"healthcare_model": "", bench_metric: f"{METRIC_META[bench_metric]['short']} ({METRIC_META[bench_metric]['unit']})"},
        )
        fig_box.update_xaxes(tickangle=-25)
        fig_box.update_layout(showlegend=False)
        style_fig(fig_box, height=450)
        st.plotly_chart(fig_box, width="stretch")


# ===========================================================================
# TAB 3: HOSPITAL OPERATIONS & CAPACITY STRAIN
# ===========================================================================
with tab3:
    st.subheader("Emergency Access, ICU Pressure & Operational Resource Efficiency")

    with st.expander("ℹ️ About the Project-Defined Operational Strain Index (0–100)"):
        st.markdown(
            """
            The **Project-Defined Operational Strain Index** is a comparative decision-support composite (**not a clinically validated healthcare risk score**).
            **Higher scores indicate greater combined operational strain** across simulated regional health systems:
            - **Normalisation:** Each component is min-max scaled against its 2nd–98th percentile across all 5,936 region-quarters and clipped to `[0, 1]`.
            - **Component Weights:**
            """
        )
        for _, (comp_label, comp_w) in STRAIN_WEIGHTS.items():
            st.markdown(f"  - **{comp_label}**: `{int(comp_w * 100)}%`")
        st.caption(
            "Supports SDG 12 operational resource-efficiency monitoring via bed occupancy, ED delays, elective backlogs, and avoidable 30-day readmissions (does not measure physical medical waste or emissions)."
        )

    op_c1, op_c2 = st.columns([2, 1])
    with op_c1:
        op_color_by = st.radio(
            "Color Bubbles By",
            options=["healthcare_model", "income_group", "who_region"],
            format_func=lambda x: {
                "healthcare_model": "Healthcare Model",
                "income_group": "Income Group",
                "who_region": "WHO Region",
            }[x],
            horizontal=True,
            key="op_color",
        )
    with op_c2:
        op_q_sel = st.selectbox(
            "Operational Snapshot Quarter",
            options=sorted(perf_f["year_quarter"].unique().tolist(), reverse=True),
            index=0,
            key="op_q",
        )

    op_snap = perf_f[perf_f["year_quarter"] == op_q_sel]
    op_country = aggregate_metrics(
        op_snap,
        ["country_name", "healthcare_model", "income_group", "who_region", "population_millions"],
        [
            "icu_occupancy_pct",
            "ed_4hr_pct",
            "beds_per_1000",
            "elective_wait_weeks",
            "avg_length_of_stay_days",
            "readmission_30d_pct",
            "strain_index",
        ],
        weighted=weighted_agg,
    )

    col_op1, col_op2 = st.columns(2)
    with col_op1:
        fig_quad = px.scatter(
            op_country,
            x="icu_occupancy_pct",
            y="ed_4hr_pct",
            size="population_millions",
            color=op_color_by,
            hover_name="country_name",
            text="country_name",
            hover_data={"strain_index": ":.1f", "readmission_30d_pct": ":.1f", "avg_length_of_stay_days": ":.1f"},
            size_max=42,
            color_discrete_sequence=PALETTE,
            title=f"ICU Occupancy vs. ED 4-Hr Compliance ({op_q_sel})",
            labels={
                "icu_occupancy_pct": "ICU Bed Occupancy (%)",
                "ed_4hr_pct": "ED 4-Hour Compliance (%)",
            },
        )
        fig_quad.update_traces(textposition="top center", textfont_size=9)
        fig_quad.add_vline(
            x=85, line_dash="dash", line_color="#E11D48", annotation_text="85% ICU Pressure"
        )
        fig_quad.add_hline(
            y=76, line_dash="dash", line_color="#D97706", annotation_text="76% ED Benchmark"
        )
        style_fig(fig_quad, height=440)
        st.plotly_chart(fig_quad, width="stretch")

    with col_op2:
        fig_beds = px.scatter(
            op_country,
            x="beds_per_1000",
            y="elective_wait_weeks",
            size="avg_length_of_stay_days",
            color=op_color_by,
            hover_name="country_name",
            text="country_name",
            hover_data={"avg_length_of_stay_days": ":.1f", "readmission_30d_pct": ":.1f"},
            size_max=34,
            color_discrete_sequence=PALETTE,
            title=f"Bed Capacity vs. Avg Regional Elective Wait ({op_q_sel})",
            labels={
                "beds_per_1000": "Hospital Beds / 1,000 Population",
                "elective_wait_weeks": "Avg Regional Median Elective Wait (Weeks)",
            },
        )
        fig_beds.update_traces(textposition="top center", textfont_size=9)
        x_l, y_l, _, r_val, _ = compute_ols_line(
            op_country["beds_per_1000"], op_country["elective_wait_weeks"]
        )
        if len(x_l) > 0:
            fig_beds.add_trace(
                go.Scatter(
                    x=x_l,
                    y=y_l,
                    mode="lines",
                    name=f"OLS Trend (r={r_val:+.2f})",
                    line=dict(color="#0F172A", dash="dot", width=2),
                )
            )
        style_fig(fig_beds, height=440)
        st.plotly_chart(fig_beds, width="stretch")

    st.markdown("---")
    st.subheader("Simulated Sub-System Regional Drill-Down (212 Synthetic Regions)")
    st.caption(
        "**Synthetic Geography Note:** Regional identifiers (e.g., `GBR-R01`, `NGA-R01`) are fictional simulation units — "
        "not real states, provinces, districts, or administrative boundaries. `area_type` sets regional population/hospital share only and carries no urban/rural rate gradient."
    )

    dr_c1, dr_c2 = st.columns([2, 2])
    with dr_c1:
        drill_country = st.selectbox(
            "Inspect Intra-Country Simulated Regional Dispersion",
            options=sorted(perf_f["country_name"].unique().tolist()),
            index=(
                sorted(perf_f["country_name"].unique().tolist()).index("United Kingdom")
                if "United Kingdom" in perf_f["country_name"].unique()
                else 0
            ),
            key="drill_country",
        )
    with dr_c2:
        drill_metric = st.selectbox(
            "Regional Heatmap Metric",
            options=[
                "strain_index",
                "ed_4hr_pct",
                "elective_wait_weeks",
                "icu_occupancy_pct",
                "beds_per_1000",
                "readmission_30d_pct",
                "avg_length_of_stay_days",
                "excess_mortality_per_100k",
            ],
            format_func=lambda k: METRIC_META[k]["label"],
            key="drill_metric",
        )

    reg_df = perf_f[perf_f["country_name"] == drill_country].sort_values(["system_code", "date_id"])
    piv_reg = reg_df.pivot(index="system_code", columns="year_quarter", values=drill_metric)

    col_hm, col_tbl = st.columns([3, 2])
    with col_hm:
        fig_hm = px.imshow(
            piv_reg,
            aspect="auto",
            color_continuous_scale=(
                "Tealgrn" if METRIC_META[drill_metric]["higher_is_better"] else "YlOrRd"
            ),
            title=f"{drill_country} Simulated Regions — {METRIC_META[drill_metric]['short']} ({METRIC_META[drill_metric]['unit']})",
            labels=dict(x="Quarter", y="Simulated Region ID", color=METRIC_META[drill_metric]["short"]),
        )
        fig_hm.update_xaxes(tickangle=-45)
        style_fig(fig_hm, height=410)
        st.plotly_chart(fig_hm, width="stretch")

    with col_tbl:
        reg_summary = (
            reg_df[reg_df["year_quarter"] == op_q_sel][
                [
                    "system_code",
                    "area_type",
                    "population_thousands",
                    "hospitals_count",
                    "strain_index",
                    "ed_4hr_pct",
                    "elective_wait_weeks",
                    "icu_occupancy_pct",
                    "readmission_30d_pct",
                    "avg_length_of_stay_days",
                ]
            ]
            .sort_values("strain_index", ascending=False)
            .rename(
                columns={
                    "system_code": "Sim. Region",
                    "area_type": "Area",
                    "population_thousands": "Pop (k)",
                    "hospitals_count": "Hosp.",
                    "strain_index": "Strain",
                    "ed_4hr_pct": "ED 4hr %",
                    "elective_wait_weeks": "Wait (wks)",
                    "icu_occupancy_pct": "ICU %",
                    "readmission_30d_pct": "Readm %",
                    "avg_length_of_stay_days": "LOS (d)",
                }
            )
        )
        st.markdown(f"**{drill_country} Simulated Regional Scorecard ({op_q_sel})**")
        st.dataframe(reg_summary, width="stretch", hide_index=True, height=345)


# ===========================================================================
# TAB 4: WORKFORCE CRISIS & BURNOUT ANALYTICS
# ===========================================================================
with tab4:
    if work_f.empty:
        st.warning(
            "No annual Q4 workforce survey records fall inside the selected quarter range. "
            "Workforce data is collected once per year in Q4 (2018 Q4–2024 Q4)."
        )
    else:
        st.subheader("Annual Q4 Staff Survey (2018–2024) & Observational Care Associations")
        st.info(
            "**Measurement Frequency Note:** Workforce metrics come from an **annual Q4 staff survey** "
            "(1 observation per simulated region per year, `1,484` total records), whereas hospital performance metrics "
            "are recorded quarterly (`5,936` records). All cross-table workforce–performance comparisons below are matched strictly on **Q4 quarters only**."
        )

        latest_yr = int(work_f["survey_year"].max())
        w_lat = work_f[work_f["survey_year"] == latest_yr]
        w_base = work_df[
            work_df["country_name"].isin(sel_countries) & (work_df["survey_year"].isin([2018, 2019]))
        ]
        wt_l = w_lat["population_thousands"] if weighted_agg else None
        wt_b = w_base["population_thousands"] if weighted_agg else None

        render_kpi_grid(
            [
                (mk, weighted_mean(w_lat[mk], wt_l), weighted_mean(w_base[mk], wt_b), "vs 2018–19 Q4")
                for mk in WORKFORCE_METRICS
            ]
        )

        # Explicit Vacancy-Burnout Observational Association Callout (Recalculated from Active Data)
        vb_active = compute_workforce_association(work_f, "vacancy_rate_pct", "burnout_index")
        vb_full = compute_workforce_association(work_df, "vacancy_rate_pct", "burnout_index")
        if not np.isnan(vb_active["r"]):
            st.caption(
                f"**Observational Association (Vacancy Rate vs. Burnout Index):** Across the active filtered Q4 survey records "
                f"(n = {vb_active['n']:,}, {vb_active['year_min']}–{vb_active['year_max']} Q4), Pearson **r = {vb_active['r']:+.3f}** "
                f"(R² = {vb_active['r2']:.3f}; full 32-country dataset n = {vb_full['n']:,}: **r = {vb_full['r']:+.3f}**). "
                f"*This reflects a positive observational association in annual Q4 survey data and does not establish direct causation.*"
            )

        col_wf1, col_wf2 = st.columns(2)
        with col_wf1:
            wf_trend = aggregate_metrics(
                work_f,
                ["survey_year", "income_group"],
                ["burnout_index", "vacancy_rate_pct"],
                weighted=weighted_agg,
            ).sort_values("survey_year")

            fig_burn = px.line(
                wf_trend,
                x="survey_year",
                y="burnout_index",
                color="income_group",
                markers=True,
                category_orders={"income_group": INCOME_ORDER},
                color_discrete_sequence=PALETTE,
                title=f"Staff Burnout Index Trajectory (Annual Q4, {aggregation_label(weighted_agg)})",
                labels={"survey_year": "Survey Year (Q4)", "burnout_index": "Burnout Index (0–100)"},
            )
            style_fig(fig_burn, height=390)
            st.plotly_chart(fig_burn, width="stretch")

        with col_wf2:
            fig_vac = px.line(
                wf_trend,
                x="survey_year",
                y="vacancy_rate_pct",
                color="income_group",
                markers=True,
                category_orders={"income_group": INCOME_ORDER},
                color_discrete_sequence=PALETTE,
                title=f"Clinical Vacancy Rate Trajectory (Annual Q4, {aggregation_label(weighted_agg)})",
                labels={"survey_year": "Survey Year (Q4)", "vacancy_rate_pct": "Vacancy Rate (%)"},
            )
            style_fig(fig_vac, height=390)
            st.plotly_chart(fig_vac, width="stretch")

        st.markdown("---")
        st.subheader("Observational Associations: Annual Q4 Workforce vs. Q4 Hospital Indicators")

        wl1, wl2, wl3 = st.columns([2, 2, 1])
        with wl1:
            wf_x = st.selectbox(
                "Workforce Indicator (X-Axis, Q4)",
                options=WORKFORCE_METRICS,
                index=WORKFORCE_METRICS.index("vacancy_rate_pct"),
                format_func=lambda k: METRIC_META[k]["label"],
                key="wf_x",
            )
        with wl2:
            wf_y = st.selectbox(
                "Comparison Indicator (Y-Axis, Q4)",
                options=[
                    "burnout_index",
                    "ed_4hr_pct",
                    "elective_wait_weeks",
                    "icu_occupancy_pct",
                    "readmission_30d_pct",
                    "strain_index",
                    "excess_mortality_per_100k",
                ],
                index=0,
                format_func=lambda k: METRIC_META[k]["label"],
                key="wf_y",
            )
        with wl3:
            wf_grain = st.radio(
                "Granularity",
                options=["All Regions (Q4)", "Country-Year (Q4)"],
                horizontal=True,
                key="wf_grain",
            )

        if wf_x == wf_y:
            st.info("Select two different indicators on the X and Y axes to inspect their association.")
        else:
            if wf_grain == "Country-Year (Q4)":
                wf_link_df = aggregate_metrics(
                    integrated_f,
                    ["country_name", "survey_year", "income_group", "healthcare_model"],
                    [wf_x, wf_y],
                    weighted=weighted_agg,
                )
                hover_col = "country_name"
            else:
                wf_link_df = integrated_f[
                    ["system_code", "country_name", "survey_year", "income_group", wf_x, wf_y]
                ].dropna()
                hover_col = "system_code"

            col_sc, col_intl = st.columns([3, 2])
            with col_sc:
                x_l, y_l, _, r_val, r2_val = compute_ols_line(wf_link_df[wf_x], wf_link_df[wf_y])
                fig_wsc = px.scatter(
                    wf_link_df,
                    x=wf_x,
                    y=wf_y,
                    color="income_group",
                    hover_name=hover_col,
                    hover_data=["country_name", "survey_year"],
                    opacity=0.68,
                    category_orders={"income_group": INCOME_ORDER},
                    color_discrete_sequence=PALETTE,
                    title=(
                        f"Observational Association: {METRIC_META[wf_x]['short']} vs. {METRIC_META[wf_y]['short']} "
                        f"(r = {r_val:+.3f}, n = {len(wf_link_df):,})"
                    ),
                    labels={
                        wf_x: f"{METRIC_META[wf_x]['short']} ({METRIC_META[wf_x]['unit']})",
                        wf_y: f"{METRIC_META[wf_y]['short']} ({METRIC_META[wf_y]['unit']})",
                    },
                )
                if len(x_l) > 0:
                    fig_wsc.add_trace(
                        go.Scatter(
                            x=x_l,
                            y=y_l,
                            mode="lines",
                            name=f"Linear Association (R²={r2_val:.2f})",
                            line=dict(color="#0F172A", width=2.5, dash="dash"),
                        )
                    )
                style_fig(fig_wsc, height=430)
                st.plotly_chart(fig_wsc, width="stretch")

            with col_intl:
                intl_agg = aggregate_metrics(
                    w_lat,
                    ["country_name", "income_group"],
                    ["international_recruit_pct", "doctors_per_1000", "nurses_per_1000"],
                    weighted=weighted_agg,
                ).sort_values("international_recruit_pct", ascending=False)
                top_intl = intl_agg.head(14).sort_values("international_recruit_pct", ascending=True)
                fig_intl = px.bar(
                    top_intl,
                    x="international_recruit_pct",
                    y="country_name",
                    color="income_group",
                    orientation="h",
                    category_orders={"income_group": INCOME_ORDER},
                    color_discrete_sequence=PALETTE,
                    title=f"Foreign-Trained Doctor Share ({latest_yr} Q4)",
                    labels={
                        "international_recruit_pct": "Doctors Trained Abroad (%)",
                        "country_name": "",
                    },
                )
                style_fig(fig_intl, height=430)
                st.plotly_chart(fig_intl, width="stretch")


# ===========================================================================
# TAB 5: DISEASE BURDEN, MORTALITY & SPEND EFFICIENCY
# ===========================================================================
with tab5:
    st.subheader("Healthcare Expenditure (Independent Financial Indicator) & Operational Outcomes")
    st.caption(
        "Healthcare spending per capita is an **independent financial indicator**—higher expenditure does not automatically indicate higher efficiency or better clinical outcomes."
    )

    sp_c1, sp_c2 = st.columns([2, 1])
    with sp_c1:
        eff_y = st.selectbox(
            "Operational / Outcome Indicator (Y-Axis)",
            options=[
                "ed_4hr_pct",
                "elective_wait_weeks",
                "excess_mortality_per_100k",
                "readmission_30d_pct",
                "avg_length_of_stay_days",
                "strain_index",
                "diabetes_prevalence_pct",
            ],
            index=5,
            format_func=lambda k: METRIC_META[k]["label"],
            key="eff_y",
        )
    with sp_c2:
        log_x = st.toggle("Log-Scale Spend Axis (USD)", value=True, key="eff_logx")

    spend_country = aggregate_metrics(
        perf_f,
        ["country_name", "income_group", "healthcare_model", "population_millions"],
        [
            "health_spend_per_capita_usd",
            eff_y,
            "cardiovascular_prevalence_pct",
            "diabetes_prevalence_pct",
            "cancer_incidence_per_100k",
            "respiratory_illness_pct",
            "mortality_per_1000",
        ],
        weighted=weighted_agg,
    )

    col_sp1, col_sp2 = st.columns([3, 2])
    with col_sp1:
        fig_eff = px.scatter(
            spend_country,
            x="health_spend_per_capita_usd",
            y=eff_y,
            size="population_millions",
            color="healthcare_model",
            hover_name="country_name",
            text="country_name",
            log_x=log_x,
            size_max=40,
            category_orders={"healthcare_model": MODEL_ORDER},
            color_discrete_sequence=PALETTE,
            title=f"Spend / Capita vs. {METRIC_META[eff_y]['short']} ({q_start}–{q_end})",
            labels={
                "health_spend_per_capita_usd": "Health Spend / Capita (USD / yr)",
                eff_y: f"{METRIC_META[eff_y]['short']} ({METRIC_META[eff_y]['unit']})",
            },
        )
        fig_eff.update_traces(textposition="top center", textfont_size=9)
        style_fig(fig_eff, height=440)
        st.plotly_chart(fig_eff, width="stretch")

    with col_sp2:
        resp_ts = aggregate_metrics(
            perf_f,
            ["date_id", "year_quarter", "income_group"],
            ["respiratory_illness_pct", "excess_mortality_per_100k"],
            weighted=weighted_agg,
        ).sort_values("date_id")
        fig_resp = px.line(
            resp_ts,
            x="year_quarter",
            y="respiratory_illness_pct",
            color="income_group",
            markers=True,
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=PALETTE,
            title="Respiratory Illness Consultation Share (%, Crude Quarterly)",
            labels={
                "year_quarter": "Quarter",
                "respiratory_illness_pct": "Respiratory Consultations (%)",
            },
        )
        add_phase_shading(fig_resp, dates_f)
        fig_resp.update_xaxes(tickangle=-45, nticks=8)
        style_fig(fig_resp, height=440)
        st.plotly_chart(fig_resp, width="stretch")

    st.markdown("---")

    col_dis, col_corr = st.columns([2, 3])
    with col_dis:
        st.markdown("#### Chronic Disease Burden Profile (Measurement Definitions)")
        dis_metric = st.selectbox(
            "Disease Burden Indicator",
            options=[
                "diabetes_prevalence_pct",
                "cardiovascular_prevalence_pct",
                "cancer_incidence_per_100k",
                "mortality_per_1000",
            ],
            format_func=lambda k: METRIC_META[k]["label"],
            key="dis_m",
        )
        st.info(
            f"**Measurement Type:** {METRIC_META[dis_metric]['measurement_type']}. "
            f"{METRIC_META[dis_metric]['note']}"
        )
        top_dis = spend_country.sort_values(dis_metric, ascending=False).head(12)
        fig_dis = px.bar(
            top_dis.sort_values(dis_metric, ascending=True),
            x=dis_metric,
            y="country_name",
            color="income_group",
            orientation="h",
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=PALETTE,
            title=f"Top 12 — {METRIC_META[dis_metric]['short']}",
            labels={
                dis_metric: f"{METRIC_META[dis_metric]['short']} ({METRIC_META[dis_metric]['unit']})",
                "country_name": "",
            },
        )
        style_fig(fig_dis, height=390)
        st.plotly_chart(fig_dis, width="stretch")
        st.caption(
            "⚠️ Do not compare crude all-age rates (`CVD`, `Cancer`, `Mortality`) and age-adjusted `Diabetes (20–79)` as equivalent measures."
        )

    with col_corr:
        st.markdown("#### Cross-Metric Pearson Correlation Matrix (Annual Q4 Matched)")
        corr_cols = [
            "beds_per_1000",
            "icu_occupancy_pct",
            "ed_4hr_pct",
            "elective_wait_weeks",
            "readmission_30d_pct",
            "avg_length_of_stay_days",
            "excess_mortality_per_100k",
            "health_spend_per_capita_usd",
            "doctors_per_1000",
            "nurses_per_1000",
            "vacancy_rate_pct",
            "burnout_index",
        ]
        if len(integrated_f) >= 5:
            corr_mat = integrated_f[corr_cols].corr()
            short_labels = [METRIC_META[c]["short"] for c in corr_cols]
            corr_mat.index = short_labels
            corr_mat.columns = short_labels
            fig_corr = px.imshow(
                corr_mat.round(2),
                text_auto=True,
                zmin=-1,
                zmax=1,
                color_continuous_scale="RdBu_r",
                aspect="auto",
                title=f"Observational Correlations (Q4 Matched, n = {len(integrated_f):,})",
            )
            fig_corr.update_xaxes(tickangle=-35)
            style_fig(fig_corr, height=495)
            st.plotly_chart(fig_corr, width="stretch")
        else:
            st.info("Select more countries or Q4 years to compute the correlation matrix.")


# ===========================================================================
# TAB 6: WHAT-IF SCENARIO SIMULATOR & DATA EXPLORER
# ===========================================================================
with tab6:
    st.subheader("🎛️ CareFlow What-If Operational Scenario Simulator")
    st.warning(
        "**Scenario Disclaimer:** Scenario estimates are generated from historical observational relationships. "
        "They are exploratory decision-support outputs, not causal estimates or guaranteed future outcomes. "
        "Simulated changes are conditional on the Ridge model's learned historical associations (2018–2024 Q4); "
        "this is scenario analysis anchored to each country's **2024 Q4** baseline, not a real-time forecasting system."
    )

    models = fit_what_if_models(integrated_q4_df, alpha=RIDGE_ALPHA, n_splits=5)
    any_reliable = any(m.get("reliable", False) for m in models.values())

    if not any_reliable:
        first_warn = next(iter(models.values())).get("warning", "Insufficient data to evaluate models.")
        st.error(f"What-If models could not be reliably evaluated: {first_warn}")
    else:
        sample_m = next(iter(models.values()))
        feat_ranges = sample_m.get("feature_ranges", {})

        sim_c1, sim_c2 = st.columns([1, 2])
        with sim_c1:
            sim_country = st.selectbox(
                "Target Reference Country (2024 Q4 Baseline)",
                options=sorted(countries_df["country_name"].tolist()),
                index=sorted(countries_df["country_name"].tolist()).index("United Kingdom"),
                key="sim_country",
            )
            base_2024 = integrated_q4_df[
                (integrated_q4_df["country_name"] == sim_country)
                & (integrated_q4_df["survey_year"] == 2024)
            ]
            wt_sim = base_2024["population_thousands"] if weighted_agg else None
            baseline_state = {
                col: weighted_mean(base_2024[col], wt_sim)
                for col in [
                    "beds_per_1000",
                    "doctors_per_1000",
                    "nurses_per_1000",
                    "vacancy_rate_pct",
                    "burnout_index",
                    "health_spend_per_capita_usd",
                    "ed_4hr_pct",
                    "elective_wait_weeks",
                    "icu_occupancy_pct",
                    "readmission_30d_pct",
                ]
            }

            st.markdown("**Bounded Scenario Levers (Relative to 2024 Q4 Baseline)**")
            st.caption("Sliders are physically bounded to prevent negative capacity/staffing or out-of-range percentages.")

            # Dynamically enforce physical non-negativity & 0–100% bounds on every slider
            def _safe_delta_slider(
                label: str,
                col_key: str,
                base_val: float,
                pref_min: float,
                pref_max: float,
                pref_default: float,
                step: float,
            ) -> float:
                phys_lo, phys_hi = INPUT_PHYSICAL_BOUNDS[col_key]
                min_d = round(max(pref_min, phys_lo - base_val), 2)
                max_d = round(min(pref_max, phys_hi - base_val), 2)
                if min_d >= max_d:
                    min_d, max_d = 0.0, step
                default_d = float(np.clip(pref_default, min_d, max_d))
                # Align default to step grid cleanly
                default_d = round(round(default_d / step) * step, 2)
                default_d = float(np.clip(default_d, min_d, max_d))
                return st.slider(
                    label,
                    min_value=float(min_d),
                    max_value=float(max_d),
                    value=float(default_d),
                    step=float(step),
                    key=f"sim_{sim_country}_{col_key}",
                )

            d_beds = _safe_delta_slider(
                f"Δ Hospital Beds / 1,000 (Base: {baseline_state['beds_per_1000']:.2f})",
                "beds_per_1000",
                baseline_state["beds_per_1000"],
                -1.5,
                2.5,
                0.5,
                0.1,
            )
            d_docs = _safe_delta_slider(
                f"Δ Doctors / 1,000 (Base: {baseline_state['doctors_per_1000']:.2f})",
                "doctors_per_1000",
                baseline_state["doctors_per_1000"],
                -1.0,
                2.0,
                0.3,
                0.1,
            )
            d_nurses = _safe_delta_slider(
                f"Δ Nurses / 1,000 (Base: {baseline_state['nurses_per_1000']:.2f})",
                "nurses_per_1000",
                baseline_state["nurses_per_1000"],
                -2.0,
                4.0,
                1.0,
                0.2,
            )
            d_vac = _safe_delta_slider(
                f"Δ Clinical Vacancy Rate pp (Base: {baseline_state['vacancy_rate_pct']:.1f}%)",
                "vacancy_rate_pct",
                baseline_state["vacancy_rate_pct"],
                -10.0,
                10.0,
                -3.0,
                0.5,
            )
            d_burn = _safe_delta_slider(
                f"Δ Staff Burnout Index pts (Base: {baseline_state['burnout_index']:.1f})",
                "burnout_index",
                baseline_state["burnout_index"],
                -20.0,
                20.0,
                -6.0,
                1.0,
            )
            d_spend = st.slider(
                f"Δ Health Spend / Capita % (Base: ${baseline_state['health_spend_per_capita_usd']:,.0f})",
                min_value=-20,
                max_value=40,
                value=10,
                step=2,
                key=f"sim_{sim_country}_spend",
            )

        with sim_c2:
            proj, diag = predict_what_if(
                baseline_state,
                {
                    "beds_per_1000": d_beds,
                    "doctors_per_1000": d_docs,
                    "nurses_per_1000": d_nurses,
                    "vacancy_rate_pct": d_vac,
                    "burnout_index": d_burn,
                    "spend_pct": d_spend,
                },
                models,
            )

            # Display physical validity or extrapolation alerts prominently
            if diag["validity_errors"]:
                st.error("**Physical Input Constraint Triggered:** " + " ".join(diag["validity_errors"]))
            if diag["out_of_range_warnings"]:
                st.error(
                    "**Substantial Extrapolation Warning (Outside Observed Training Data Range):**\n- "
                    + "\n- ".join(diag["out_of_range_warnings"])
                    + "\n\nScenario outputs beyond the training range are unsupported by observed data and should be interpreted with extreme caution."
                )
            elif diag["tail_warnings"]:
                st.warning(
                    "**Outer-Tail Scenario Notice (5th–95th Percentile Edge):**\n- "
                    + "\n- ".join(diag["tail_warnings"])
                )
            if diag["output_clamp_warnings"]:
                st.warning("**Bounded Output Notice:** " + " ".join(diag["output_clamp_warnings"]))

            st.markdown(f"#### Exploratory Scenario Estimates for **{sim_country}** (2024 Q4 Baseline)")
            render_kpi_grid(
                [
                    (tgt, proj[tgt]["projected"], proj[tgt]["baseline"], "vs 2024 Q4 Base")
                    for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]
                ]
            )

            # Relative change bar chart
            pct_changes = []
            for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]:
                base_v = proj[tgt]["baseline"]
                pct = (proj[tgt]["delta"] / base_v * 100.0) if base_v else 0.0
                higher_better = METRIC_META[tgt]["higher_is_better"]
                favorable = (pct > 0 and higher_better) or (pct < 0 and not higher_better)
                pct_changes.append(
                    {
                        "Metric": METRIC_META[tgt]["short"],
                        "Relative Change (%)": pct,
                        "Direction": "Favourable Shift" if favorable else "Unfavourable Shift",
                    }
                )
            fig_sim = px.bar(
                pd.DataFrame(pct_changes),
                x="Metric",
                y="Relative Change (%)",
                color="Direction",
                color_discrete_map={"Favourable Shift": "#059669", "Unfavourable Shift": "#E11D48"},
                text_auto=".1f",
                title=f"Exploratory Relative Shift from {sim_country} 2024 Q4 Baseline (%)",
            )
            fig_sim.add_hline(y=0, line_color="#64748B", line_width=1)
            style_fig(fig_sim, height=300)
            st.plotly_chart(fig_sim, width="stretch")

            # Comprehensive Model Validation & Transparency Table (GroupKFold + Chronological + Training)
            st.markdown(
                f"**Model Validation Transparency** — `Ridge Regression (α = {RIDGE_ALPHA})` · "
                f"`n = {sample_m['n_obs']:,} Q4 region-years` across `{sample_m['n_systems']} simulated health systems` · "
                f"Primary Validation: `{sample_m['validation_method']}` · Temporal Holdout: `{sample_m['chrono_split_label']}`"
            )
            sim_rows = []
            for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]:
                m_info = models[tgt]
                sim_rows.append(
                    {
                        "Outcome": METRIC_META[tgt]["short"],
                        "2024 Q4 Base": round(proj[tgt]["baseline"], 2),
                        "Scenario Est.": round(proj[tgt]["projected"], 2),
                        "Shift": round(proj[tgt]["delta"], 2),
                        "GroupKFold R²": round(m_info["group_cv_r2"], 3),
                        "GroupKFold RMSE": round(m_info["group_cv_rmse"], 2),
                        "Chrono R²": round(m_info["chrono_r2"], 3),
                        "Chrono RMSE": round(m_info["chrono_rmse"], 2),
                        "Training R² (In-Sample)": round(m_info["train_r2"], 3),
                    }
                )
            st.dataframe(pd.DataFrame(sim_rows), width="stretch", hide_index=True)
            st.caption(
                "**Important Model Limitations:** Negative R² values (e.g., `30d Readmission` GroupKFold R² = -0.023, and chronological R² on `Elective Wait` / `ICU Occupancy`) are preserved unclipped and indicate that linear cross-sectional levers do not reliably predict those targets out-of-sample or across post-pandemic regime shifts. Training R² is reported separately from validation R²."
            )

            with st.expander("🔍 Inspect Scenario Input Values vs. Observed Training Ranges"):
                inp_rows = []
                for col in [
                    "beds_per_1000",
                    "doctors_per_1000",
                    "nurses_per_1000",
                    "vacancy_rate_pct",
                    "burnout_index",
                    "health_spend_per_capita_usd",
                ]:
                    rng = feat_ranges.get(col, {})
                    sv = diag["scenario_inputs"][col]
                    in_rng = rng and (rng["min"] <= sv <= rng["max"])
                    inp_rows.append(
                        {
                            "Lever": METRIC_META[col]["short"],
                            "2024 Q4 Baseline": format_input_val(col, baseline_state[col]),
                            "Scenario Input": format_input_val(col, sv),
                            "Observed Training Range": (
                                f"{format_input_val(col, rng['min'])} – {format_input_val(col, rng['max'])}"
                                if rng
                                else "N/A"
                            ),
                            "Status": "In Range" if in_rng else "EXTRAPOLATION",
                        }
                    )
                st.dataframe(pd.DataFrame(inp_rows), width="stretch", hide_index=True)

    st.markdown("---")
    st.subheader("📂 Interactive Data Explorer & CSV Export")

    exp_choice = st.radio(
        "Export / Preview Dataset View",
        options=[
            "Curated Performance Data Export (17 selected fields)",
            "Full Merged Performance Dataset Export (all 35 fields)",
            "Annual Q4 Workforce Survey Export (Filtered)",
            "Country Reference Table (32 Countries)",
            "Simulated Health System Regions (212 Synthetic Regions)",
        ],
        horizontal=False,
        key="exp_choice",
    )

    if exp_choice == "Curated Performance Data Export (17 selected fields)":
        view_df = perf_f[
            [
                "year_quarter",
                "pandemic_phase",
                "country_name",
                "who_region",
                "income_group",
                "healthcare_model",
                "system_code",
                "area_type",
                "population_thousands",
                "strain_index",
                "beds_per_1000",
                "icu_occupancy_pct",
                "ed_4hr_pct",
                "elective_wait_weeks",
                "excess_mortality_per_100k",
                "readmission_30d_pct",
                "health_spend_per_capita_usd",
            ]
        ]
        fname = "careflow_curated_performance_export.csv"
        export_note = (
            "Contains **17 curated operational & reference fields** (filtered by sidebar). "
            "Select *Full Merged Performance Dataset Export* above to download all 35 merged performance, disease-burden, date, country, and region fields."
        )
    elif exp_choice == "Full Merged Performance Dataset Export (all 35 fields)":
        view_df = perf_f.copy()
        fname = "careflow_full_merged_performance_export.csv"
        export_note = (
            "Contains **all 35 merged fields** from `fact_health_performance` joined with `health_system`, `country`, `date`, and project-defined `strain_index` (filtered by sidebar)."
        )
    elif exp_choice == "Annual Q4 Workforce Survey Export (Filtered)":
        view_df = work_f[
            [
                "survey_year",
                "year_quarter",
                "country_id",
                "iso3",
                "country_name",
                "income_group",
                "healthcare_model",
                "system_id",
                "system_code",
                "area_type",
                "population_thousands",
                "doctors_per_1000",
                "nurses_per_1000",
                "vacancy_rate_pct",
                "burnout_index",
                "international_recruit_pct",
            ]
        ]
        fname = "careflow_workforce_q4_export.csv"
        export_note = "Annual Q4 staff survey records joined with country and simulated health-system identifiers (filtered by sidebar)."
    elif exp_choice == "Country Reference Table (32 Countries)":
        view_df = countries_df
        fname = "careflow_countries_32.csv"
        export_note = "Complete 32-country reference dimension table (`data/raw/country.csv`)."
    else:
        view_df = systems_df[
            [
                "system_id",
                "system_code",
                "system_name",
                "country_id",
                "country_name",
                "who_region",
                "income_group",
                "area_type",
                "population_thousands",
                "hospitals_count",
            ]
        ]
        fname = "careflow_simulated_regions_212.csv"
        export_note = "Complete 212 simulated regional health-system records (fictional sub-national identifiers)."

    st.caption(f"{export_note} · Showing **{len(view_df):,} rows × {len(view_df.columns)} columns**.")
    st.dataframe(view_df, width="stretch", hide_index=True, height=340)

    csv_bytes = view_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label=f"⬇️ Download {exp_choice.split(' (')[0]} ({fname})",
        data=csv_bytes,
        file_name=fname,
        mime="text/csv",
    )

    with st.expander("📖 View Full Data Dictionary (DATA_DICTIONARY.md)"):
        st.markdown(data["data_dictionary"])
