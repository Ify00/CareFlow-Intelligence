"""CareFlow Intelligence — Global & UK Health System Performance Analytics Platform."""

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
    compute_ols_line,
    compute_phase_comparison,
    compute_radar_profile,
    fit_what_if_models,
    generate_executive_insights,
    predict_what_if,
)
from data_loader import (
    AREA_ORDER,
    INCOME_ORDER,
    METRIC_META,
    MODEL_ORDER,
    PERFORMANCE_METRICS,
    PHASE_COLORS,
    PHASE_ORDER,
    WORKFORCE_METRICS,
    aggregate_metrics,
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
        margin-bottom: 1.1rem;
        box-shadow: 0 4px 20px rgba(15, 23, 42, 0.12);
    }
    .cf-hero h1 {
        margin: 0 0 0.25rem 0;
        font-size: 1.75rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .cf-hero p {
        margin: 0;
        color: #CBD5E1;
        font-size: 0.94rem;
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
        font-size: 0.76rem;
        font-weight: 500;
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
        padding: 0.55rem 0.9rem;
        font-size: 0.79rem;
        color: #475569;
        margin-bottom: 0.9rem;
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


# ---------------------------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🏥 CareFlow Intelligence")
    st.caption("Global & UK Health System Analytics · 2018–2024")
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

    st.markdown("#### 2. Cohort & Geography")
    preset = st.selectbox(
        "Quick Country Preset",
        options=[
            "All 32 Countries",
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

    # Determine preset country list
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

    st.markdown("#### 3. Methodology")
    weighted_agg = st.toggle(
        "Population-Weighted Averages",
        value=True,
        help="Weights health system regions by population_thousands when rolling up to country or cohort averages.",
    )
    st.divider()
    st.caption(
        f"**Active Scope:** {len(sel_countries)} countries · "
        f"{q_start} → {q_end}"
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
# Hero Banner & Synthetic Data Notice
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
        <h1>🏥 CareFlow Intelligence — Health System Performance & Resilience</h1>
        <p>Decision-intelligence platform tracking hospital capacity, emergency access, elective backlogs, workforce burnout, disease burden, and spending across UK & global health systems (2018–2024).</p>
        <div class="cf-pill-row">
            <span class="cf-pill">🌍 {len(sel_countries)} / 32 Countries</span>
            <span class="cf-pill">🏥 {n_regions_active} / 212 Health Regions</span>
            <span class="cf-pill">📅 {n_quarters_active} Quarters ({q_start} – {q_end})</span>
            <span class="cf-pill">👥 {total_pop_m:,.1f}M Covered Population</span>
            <span class="cf-pill">⚖️ {'Population-Weighted' if weighted_agg else 'Unweighted Regional Mean'}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="cf-disclaimer">
        <strong>Dataset Note:</strong> Synthetic training dataset (2018 Q1–2024 Q4) anchored to realistic country scales; fictional regional splits.
        <em>Mortality, cardiovascular prevalence, and cancer incidence are crude all-age rates</em> (older populations show higher levels), whereas <em>diabetes prevalence (20–79) is age-adjusted</em>.
        Eastern Mediterranean (Egypt) and South-East Asia (India) contain one country each.
    </div>
    """,
    unsafe_allow_html=True,
)

if perf_f.empty:
    st.warning("No records match the current sidebar filters. Please widen your country, phase, or quarter selection.")
    st.stop()


# ---------------------------------------------------------------------------
# Six Analytical Tabs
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
    # Compute latest-quarter KPIs vs Pre-Pandemic baseline for selected countries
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
    else:
        latest_wy = 2024
        burnout_cur, burnout_pre = float("nan"), float("nan")

    st.caption(f"Headline KPIs show **{latest_label}** (Workforce: **Q4 {latest_wy}**) compared against the selected cohort's **Pre-Pandemic (2018 Q1–2020 Q1)** baseline.")
    render_kpi_grid(
        [
            ("ed_4hr_pct", weighted_mean(latest_perf["ed_4hr_pct"], w_cur), weighted_mean(pre_perf_cohort["ed_4hr_pct"], w_pre), "vs Pre-Pandemic"),
            ("elective_wait_weeks", weighted_mean(latest_perf["elective_wait_weeks"], w_cur), weighted_mean(pre_perf_cohort["elective_wait_weeks"], w_pre), "vs Pre-Pandemic"),
            ("icu_occupancy_pct", weighted_mean(latest_perf["icu_occupancy_pct"], w_cur), weighted_mean(pre_perf_cohort["icu_occupancy_pct"], w_pre), "vs Pre-Pandemic"),
            ("excess_mortality_per_100k", weighted_mean(latest_perf["excess_mortality_per_100k"], w_cur), weighted_mean(pre_perf_cohort["excess_mortality_per_100k"], w_pre), "vs Pre-Pandemic"),
            ("health_spend_per_capita_usd", weighted_mean(latest_perf["health_spend_per_capita_usd"], w_cur), weighted_mean(pre_perf_cohort["health_spend_per_capita_usd"], w_pre), "vs Pre-Pandemic"),
            ("burnout_index", burnout_cur, burnout_pre, "vs 2018–19"),
        ]
    )

    # Automated Dynamic Insights Strip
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

    # Row 2: Global Choropleth Map + Country Ranking Bar
    c_map_ctrl1, c_map_ctrl2 = st.columns([2, 1])
    with c_map_ctrl1:
        map_metric = st.selectbox(
            "Global Footprint Metric",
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
        st.info("No data available for this metric in the selected date window.")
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
                labels={map_metric: METRIC_META[map_metric]["short"]},
                color_continuous_scale=color_scale,
                title=f"Global Distribution: {METRIC_META[map_metric]['short']} ({snap_label})",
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
                title=f"Top 12 Countries — {METRIC_META[map_metric]['short']} ({snap_label})",
                labels={map_metric: METRIC_META[map_metric]["label"], "country_name": ""},
            )
            style_fig(fig_rank, height=430)
            st.plotly_chart(fig_rank, width="stretch")

    st.markdown("---")

    # Row 3: Pandemic Phase Trajectory Explorer
    st.subheader("Pandemic Phase Trajectory (2018 Q1 – 2024 Q4)")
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
            fig_ts = px.line(
                ts_agg,
                x="year_quarter",
                y=mk,
                color=ts_group_by,
                markers=True,
                color_discrete_sequence=PALETTE,
                title=f"{METRIC_META[mk]['label']} Across Pandemic Phases",
                labels={"year_quarter": "Quarter", mk: METRIC_META[mk]["label"]},
            )
            add_phase_shading(fig_ts, dates_f)
            fig_ts.update_xaxes(tickangle=-45, nticks=10)
            style_fig(fig_ts, height=400)
            st.plotly_chart(fig_ts, width="stretch")


# ===========================================================================
# TAB 2: UK & GLOBAL PEER BENCHMARKING
# ===========================================================================
with tab2:
    st.subheader("Focus Country vs. Global Peer Cohorts")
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
                "OECD Members",
                "EU Members",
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
    elif peer_mode == "OECD Members":
        peer_list = countries_df[
            countries_df["is_oecd_member"] & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    elif peer_mode == "EU Members":
        peer_list = countries_df[
            countries_df["is_eu_member"] & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    else:
        peer_list = [c for c in sel_countries if c != focus_country]

    st.caption(
        f"**{focus_country}** ({f_row['who_region']} · {f_row['income_group']} · {f_row['healthcare_model']} · "
        f"Pop: {f_row['population_millions']:.1f}M) benchmarked against **{len(peer_list)} peer countries** ({peer_mode})."
    )

    col_radar, col_trend = st.columns([2, 3])
    with col_radar:
        radar_df = compute_radar_profile(
            perf_df[perf_df["date_id"].between(id_start, id_end)],
            work_df[work_df["date_id"].between(id_start, id_end)],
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
                ("Global Mean (32)", "Global Mean", "#94A3B8", "rgba(148, 163, 184, 0.05)"),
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
                title="6-Dimension Resilience Profile (0–100)",
            )
            style_fig(fig_rad, height=440)
            fig_rad.update_layout(margin=dict(l=70, r=70, t=92, b=38))
            st.plotly_chart(fig_rad, width="stretch")

    with col_trend:
        # Focus country vs Peer cohort vs Global trajectory on selected metric
        sub_all_time = perf_df[perf_df["date_id"].between(id_start, id_end)].copy()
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
        glob_ts["Group"] = "Global Mean (32)"

        comp_ts = pd.concat([focus_ts, peer_ts, glob_ts], ignore_index=True).sort_values("date_id")
        fig_comp = px.line(
            comp_ts,
            x="year_quarter",
            y=bench_metric,
            color="Group",
            markers=True,
            color_discrete_map={
                focus_country: "#0D9488",
                f"{peer_mode} Mean": "#1D4ED8",
                "Global Mean (32)": "#94A3B8",
            },
            title=f"{focus_country} vs Peers — {METRIC_META[bench_metric]['label']}",
            labels={"year_quarter": "Quarter", bench_metric: METRIC_META[bench_metric]["label"]},
        )
        add_phase_shading(fig_comp, dates_f)
        fig_comp.update_xaxes(tickangle=-45, nticks=10)
        style_fig(fig_comp, height=430)
        st.plotly_chart(fig_comp, width="stretch")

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
            # Show up to 16 countries (always include focus_country)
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
                title=f"Pre- vs Post-Pandemic Structural Shift — {METRIC_META[bench_metric]['short']}",
                xaxis_title=METRIC_META[bench_metric]["label"],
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
            title=f"{METRIC_META[bench_metric]['short']} by Healthcare Financing Model",
            labels={"healthcare_model": "", bench_metric: METRIC_META[bench_metric]["label"]},
        )
        fig_box.update_xaxes(tickangle=-25)
        fig_box.update_layout(showlegend=False)
        style_fig(fig_box, height=450)
        st.plotly_chart(fig_box, width="stretch")


# ===========================================================================
# TAB 3: HOSPITAL OPERATIONS & CAPACITY STRAIN
# ===========================================================================
with tab3:
    st.subheader("Emergency Access, ICU Pressure & Elective Backlog Dynamics")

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
            size_max=42,
            color_discrete_sequence=PALETTE,
            title=f"ICU Occupancy vs. ED 4-Hr Access ({op_q_sel})",
            labels={
                "icu_occupancy_pct": "ICU Bed Occupancy (%)",
                "ed_4hr_pct": "ED 4-Hour Compliance (%)",
            },
        )
        fig_quad.update_traces(textposition="top center", textfont_size=9)
        fig_quad.add_vline(
            x=85, line_dash="dash", line_color="#E11D48", annotation_text="85% ICU Strain"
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
            size_max=34,
            color_discrete_sequence=PALETTE,
            title=f"Bed Capacity vs. Elective Wait Backlog ({op_q_sel})",
            labels={
                "beds_per_1000": "Hospital Beds / 1,000 Population",
                "elective_wait_weeks": "Median Elective Wait (Weeks)",
            },
        )
        fig_beds.update_traces(textposition="top center", textfont_size=9)
        x_l, y_l, _, r_val, r2_val = compute_ols_line(
            op_country["beds_per_1000"], op_country["elective_wait_weeks"]
        )
        if len(x_l) > 0:
            fig_beds.add_trace(
                go.Scatter(
                    x=x_l,
                    y=y_l,
                    mode="lines",
                    name=f"OLS Trend (r={r_val:.2f})",
                    line=dict(color="#0F172A", dash="dot", width=2),
                )
            )
        style_fig(fig_beds, height=440)
        st.plotly_chart(fig_beds, width="stretch")

    st.markdown("---")
    st.subheader("Regional Sub-System Drill-Down (212 Health System Regions)")

    dr_c1, dr_c2 = st.columns([2, 2])
    with dr_c1:
        drill_country = st.selectbox(
            "Inspect Intra-Country Regional Dispersion",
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
            title=f"{drill_country} Regions — {METRIC_META[drill_metric]['label']} Over Time",
            labels=dict(x="Quarter", y="Health Region", color=METRIC_META[drill_metric]["short"]),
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
                ]
            ]
            .sort_values("strain_index", ascending=False)
            .rename(
                columns={
                    "system_code": "Region",
                    "area_type": "Area",
                    "population_thousands": "Pop (k)",
                    "hospitals_count": "Hospitals",
                    "strain_index": "Strain",
                    "ed_4hr_pct": "ED 4hr %",
                    "elective_wait_weeks": "Wait (wks)",
                    "icu_occupancy_pct": "ICU %",
                }
            )
        )
        st.markdown(f"**{drill_country} Regional Scorecard ({op_q_sel})**")
        st.dataframe(reg_summary, width="stretch", hide_index=True, height=340)
        st.caption(
            "Per the data dictionary, `area_type` sets regional population and hospital share only; rates carry no urban/rural gradient."
        )


# ===========================================================================
# TAB 4: WORKFORCE CRISIS & BURNOUT ANALYTICS
# ===========================================================================
with tab4:
    if work_f.empty:
        st.warning("No annual Q4 workforce survey records fall inside the selected quarter range.")
    else:
        st.subheader("Annual Staff Survey (Q4, 2018–2024) & Care Impact")

        latest_yr = int(work_f["survey_year"].max())
        w_lat = work_f[work_f["survey_year"] == latest_yr]
        w_base = work_df[
            work_df["country_name"].isin(sel_countries) & (work_df["survey_year"].isin([2018, 2019]))
        ]
        wt_l = w_lat["population_thousands"] if weighted_agg else None
        wt_b = w_base["population_thousands"] if weighted_agg else None

        render_kpi_grid(
            [
                (mk, weighted_mean(w_lat[mk], wt_l), weighted_mean(w_base[mk], wt_b), "vs 2018–19")
                for mk in WORKFORCE_METRICS
            ]
        )

        st.markdown("")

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
                title="Staff Burnout Index Trajectory (2018–2024)",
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
                title="Clinical Vacancy Rate Trajectory (2018–2024)",
                labels={"survey_year": "Survey Year (Q4)", "vacancy_rate_pct": "Vacancy Rate (%)"},
            )
            style_fig(fig_vac, height=390)
            st.plotly_chart(fig_vac, width="stretch")

        st.markdown("---")
        st.subheader("Linking Workforce Strain to Hospital Outcomes (Q4 Integrated)")

        wl1, wl2, wl3 = st.columns([2, 2, 1])
        with wl1:
            wf_x = st.selectbox(
                "Workforce Driver (X-Axis)",
                options=WORKFORCE_METRICS,
                index=WORKFORCE_METRICS.index("burnout_index"),
                format_func=lambda k: METRIC_META[k]["label"],
                key="wf_x",
            )
        with wl2:
            wf_y = st.selectbox(
                "Hospital Performance Outcome (Y-Axis)",
                options=[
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
                options=["Country-Year", "All Regions"],
                horizontal=True,
                key="wf_grain",
            )

        if wf_grain == "Country-Year":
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
                opacity=0.72,
                category_orders={"income_group": INCOME_ORDER},
                color_discrete_sequence=PALETTE,
                title=(
                    f"{METRIC_META[wf_x]['short']} vs. {METRIC_META[wf_y]['short']} "
                    f"(Pearson r = {r_val:+.2f}, R² = {r2_val:.2f})"
                ),
                labels={wf_x: METRIC_META[wf_x]["label"], wf_y: METRIC_META[wf_y]["label"]},
            )
            if len(x_l) > 0:
                fig_wsc.add_trace(
                    go.Scatter(
                        x=x_l,
                        y=y_l,
                        mode="lines",
                        name="OLS Trendline",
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
                title=f"Foreign-Trained Doctor Reliance ({latest_yr})",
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
    st.subheader("Health Spending Efficiency vs. Clinical Outcomes")

    sp_c1, sp_c2 = st.columns([2, 1])
    with sp_c1:
        eff_y = st.selectbox(
            "Outcome / Access Metric (Y-Axis)",
            options=[
                "ed_4hr_pct",
                "elective_wait_weeks",
                "excess_mortality_per_100k",
                "readmission_30d_pct",
                "strain_index",
                "diabetes_prevalence_pct",
            ],
            index=2,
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
            title=f"Spend per Capita vs. {METRIC_META[eff_y]['label']} (Period Avg)",
            labels={
                "health_spend_per_capita_usd": "Health Spend / Capita (USD)",
                eff_y: METRIC_META[eff_y]["label"],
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
            title="Respiratory Illness Consultation Surge (%)",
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
        st.markdown("#### Chronic Disease Burden Profile")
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
        st.caption(METRIC_META[dis_metric]["note"])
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
            labels={dis_metric: METRIC_META[dis_metric]["label"], "country_name": ""},
        )
        style_fig(fig_dis, height=420)
        st.plotly_chart(fig_dis, width="stretch")

    with col_corr:
        st.markdown("#### Cross-Metric Correlation Matrix (Q4 Integrated)")
        corr_cols = [
            "beds_per_1000",
            "icu_occupancy_pct",
            "ed_4hr_pct",
            "elective_wait_weeks",
            "readmission_30d_pct",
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
                title="Pearson Correlations Across Performance, Spending & Workforce",
            )
            fig_corr.update_xaxes(tickangle=-35)
            style_fig(fig_corr, height=465)
            st.plotly_chart(fig_corr, width="stretch")
        else:
            st.info("Select more countries or years to compute the correlation matrix.")


# ===========================================================================
# TAB 6: WHAT-IF SIMULATOR & DATA EXPLORER
# ===========================================================================
with tab6:
    st.subheader("🎛️ CareFlow What-If Capacity & Workforce Simulator")
    st.caption(
        "Adjust hospital capacity, clinical workforce staffing, burnout, and spending levers to estimate "
        "associated shifts in emergency access, elective waits, ICU occupancy, and 30-day readmissions "
        "(empirical regularized linear model fitted on the Q4 integrated synthetic dataset — illustrative associations, not causal forecasts)."
    )

    models = fit_what_if_models(integrated_q4_df)

    sim_c1, sim_c2 = st.columns([1, 2])
    with sim_c1:
        sim_country = st.selectbox(
            "Target Health System (Country Baseline)",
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

        st.markdown("**Policy & Operational Levers (2024 Q4 Baseline)**")
        d_beds = st.slider(
            f"Δ Hospital Beds / 1,000 (Base: {baseline_state['beds_per_1000']:.2f})",
            min_value=-1.5,
            max_value=2.5,
            value=0.5,
            step=0.1,
        )
        d_docs = st.slider(
            f"Δ Doctors / 1,000 (Base: {baseline_state['doctors_per_1000']:.2f})",
            min_value=-1.0,
            max_value=2.0,
            value=0.3,
            step=0.1,
        )
        d_nurses = st.slider(
            f"Δ Nurses / 1,000 (Base: {baseline_state['nurses_per_1000']:.2f})",
            min_value=-2.0,
            max_value=4.0,
            value=1.0,
            step=0.2,
        )
        d_vac = st.slider(
            f"Δ Clinical Vacancy Rate pp (Base: {baseline_state['vacancy_rate_pct']:.1f}%)",
            min_value=-10.0,
            max_value=10.0,
            value=-3.0,
            step=0.5,
        )
        d_burn = st.slider(
            f"Δ Staff Burnout Index pts (Base: {baseline_state['burnout_index']:.1f})",
            min_value=-20.0,
            max_value=20.0,
            value=-6.0,
            step=1.0,
        )
        d_spend = st.slider(
            f"Δ Health Spend / Capita % (Base: ${baseline_state['health_spend_per_capita_usd']:,.0f})",
            min_value=-20,
            max_value=40,
            value=10,
            step=2,
        )

    with sim_c2:
        proj = predict_what_if(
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

        st.markdown(f"#### Projected Operational Impact for **{sim_country}**")
        render_kpi_grid(
            [
                (tgt, proj[tgt]["projected"], proj[tgt]["baseline"], "vs 2024 Base")
                for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]
            ]
        )

        sim_rows = []
        for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]:
            sim_rows.append(
                {
                    "Outcome Metric": METRIC_META[tgt]["label"],
                    "2024 Q4 Baseline": round(proj[tgt]["baseline"], 2),
                    "Simulated Scenario": round(proj[tgt]["projected"], 2),
                    "Projected Shift": round(proj[tgt]["delta"], 2),
                    "Model R²": round(proj[tgt]["r2"], 2),
                }
            )
        sim_tbl = pd.DataFrame(sim_rows)

        # Normalized % change bar chart for visual clarity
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
                    "Direction": "Improvement" if favorable else "Deterioration",
                }
            )
        fig_sim = px.bar(
            pd.DataFrame(pct_changes),
            x="Metric",
            y="Relative Change (%)",
            color="Direction",
            color_discrete_map={"Improvement": "#059669", "Deterioration": "#E11D48"},
            text_auto=".1f",
            title=f"Relative Simulated Shift from {sim_country} 2024 Q4 Baseline (%)",
        )
        fig_sim.add_hline(y=0, line_color="#64748B", line_width=1)
        style_fig(fig_sim, height=330)
        st.plotly_chart(fig_sim, width="stretch")
        st.dataframe(sim_tbl, width="stretch", hide_index=True)

    st.markdown("---")
    st.subheader("📂 Interactive Data Explorer & Export")

    exp_choice = st.radio(
        "Dataset View",
        options=[
            "Quarterly Health Performance (Filtered)",
            "Annual Q4 Workforce Survey (Filtered)",
            "Country Reference Table (32)",
            "Health System Regions (212)",
        ],
        horizontal=True,
        key="exp_choice",
    )

    if exp_choice == "Quarterly Health Performance (Filtered)":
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
        fname = "careflow_health_performance_filtered.csv"
    elif exp_choice == "Annual Q4 Workforce Survey (Filtered)":
        view_df = work_f[
            [
                "survey_year",
                "country_name",
                "income_group",
                "healthcare_model",
                "system_code",
                "doctors_per_1000",
                "nurses_per_1000",
                "vacancy_rate_pct",
                "burnout_index",
                "international_recruit_pct",
            ]
        ]
        fname = "careflow_workforce_filtered.csv"
    elif exp_choice == "Country Reference Table (32)":
        view_df = countries_df
        fname = "careflow_countries.csv"
    else:
        view_df = systems_df[
            [
                "system_code",
                "system_name",
                "country_name",
                "who_region",
                "income_group",
                "area_type",
                "population_thousands",
                "hospitals_count",
            ]
        ]
        fname = "careflow_health_systems.csv"

    st.caption(f"Showing **{len(view_df):,} rows** × **{len(view_df.columns)} columns**")
    st.dataframe(view_df, width="stretch", hide_index=True, height=340)

    csv_bytes = view_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label=f"⬇️ Download CSV ({fname})",
        data=csv_bytes,
        file_name=fname,
        mime="text/csv",
    )

    with st.expander("📖 View Full Data Dictionary (DATA_DICTIONARY.md)"):
        st.markdown(data["data_dictionary"])
