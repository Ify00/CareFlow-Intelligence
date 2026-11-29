"""CareFlow Intelligence — Professional Clinical Health System Performance & Decision-Support Platform."""

from __future__ import annotations

import sys
from pathlib import Path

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
    PHASE_ORDER,
    STRAIN_WEIGHTS,
    WORKFORCE_METRICS,
    aggregate_metrics,
    aggregation_label,
    format_metric,
    load_all_data,
    weighted_mean,
)
from ui_components import (
    CHART_PALETTE,
    COLORS,
    add_phase_shading,
    inject_design_system,
    render_comparison_strip,
    render_insight_grid,
    render_kpi_grid,
    render_notice_row,
    render_page_header,
    render_section_heading,
    render_sidebar_brand,
    style_fig,
)

# ---------------------------------------------------------------------------
# Page Configuration & Design System Injection
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="CareFlow Intelligence | Health System Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_design_system()

MODULES = [
    ("Executive Command", ":material/dashboard:", "command"),
    ("UK & Global Benchmarking", ":material/public:", "benchmark"),
    ("Hospital Operations & Strain", ":material/local_hospital:", "operations"),
    ("Workforce & Burnout", ":material/groups:", "workforce"),
    ("Disease Burden & Spend", ":material/monitoring:", "burden"),
    ("What-If Simulator & Data", ":material/tune:", "simulator"),
]
MODULE_NAMES = [m[0] for m in MODULES]

# ---------------------------------------------------------------------------
# Load Data (Cached, Analytical Logic Unchanged)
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
all_who = sorted(countries_df["who_region"].unique().tolist())
all_countries = sorted(countries_df["country_name"].tolist())

PRESET_OPTIONS = [
    "All 32 Dataset Countries",
    "UK & High-Income Peers (19)",
    "G7 + Nordic Benchmark (11)",
    "OECD Members (21)",
    "EU Members + UK (11)",
    "Low & Middle Income (13)",
    "Beveridge Systems (12)",
    "Bismarck Systems (8)",
]


def _countries_for_preset(preset_name: str) -> list[str]:
    if preset_name == "UK & High-Income Peers (19)":
        return sorted(countries_df[countries_df["income_group"] == "High income"]["country_name"].tolist())
    if preset_name == "G7 + Nordic Benchmark (11)":
        return sorted([
            "United Kingdom", "United States", "Canada", "France", "Germany", "Italy",
            "Japan", "Sweden", "Norway", "Denmark", "Finland",
        ])
    if preset_name == "OECD Members (21)":
        return sorted(countries_df[countries_df["is_oecd_member"]]["country_name"].tolist())
    if preset_name == "EU Members + UK (11)":
        return sorted(countries_df[countries_df["is_eu_member"] | (countries_df["iso3"] == "GBR")]["country_name"].tolist())
    if preset_name == "Low & Middle Income (13)":
        return sorted(countries_df[countries_df["income_group"] != "High income"]["country_name"].tolist())
    if preset_name == "Beveridge Systems (12)":
        return sorted(countries_df[countries_df["healthcare_model"] == "Beveridge"]["country_name"].tolist())
    if preset_name == "Bismarck Systems (8)":
        return sorted(countries_df[countries_df["healthcare_model"] == "Bismarck"]["country_name"].tolist())
    return list(all_countries)


# ---------------------------------------------------------------------------
# Session State Defaults & Callbacks
# ---------------------------------------------------------------------------
def _init_state() -> None:
    defaults = {
        "active_module": MODULE_NAMES[0],
        "flt_phases": list(PHASE_ORDER),
        "flt_preset": PRESET_OPTIONS[0],
        "flt_who": list(all_who),
        "flt_income": list(INCOME_ORDER),
        "flt_models": list(MODEL_ORDER),
        "flt_countries": list(all_countries),
        "flt_weighted": True,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _apply_preset_callback() -> None:
    p = st.session_state["flt_preset"]
    st.session_state["flt_who"] = list(all_who)
    st.session_state["flt_income"] = list(INCOME_ORDER)
    st.session_state["flt_models"] = list(MODEL_ORDER)
    st.session_state["flt_countries"] = _countries_for_preset(p)


def _reset_filters_callback() -> None:
    st.session_state.pop("flt_q_range", None)
    st.session_state["flt_phases"] = list(PHASE_ORDER)
    st.session_state["flt_preset"] = PRESET_OPTIONS[0]
    st.session_state["flt_who"] = list(all_who)
    st.session_state["flt_income"] = list(INCOME_ORDER)
    st.session_state["flt_models"] = list(MODEL_ORDER)
    st.session_state["flt_countries"] = list(all_countries)
    st.session_state["flt_weighted"] = True


_init_state()

# ---------------------------------------------------------------------------
# Sidebar: Brand, Six-Module Navigation & Compact Collapsible Filter Groups
# ---------------------------------------------------------------------------
with st.sidebar:
    render_sidebar_brand(latest_dataset_quarter)

    st.markdown('<div class="cf-nav-label">Analytical Modules</div>', unsafe_allow_html=True)
    for mod_name, mat_icon, _ in MODULES:
        is_active = st.session_state["active_module"] == mod_name
        if st.button(
            mod_name,
            key=f"nav_{mod_name}",
            icon=mat_icon,
            type="primary" if is_active else "secondary",
            width="stretch",
        ):
            st.session_state["active_module"] = mod_name
            st.rerun()

    st.markdown('<div class="cf-nav-label">Filters</div>', unsafe_allow_html=True)

    # 1. Global Filters (Frequently Used — Expanded by Default)
    n_ph = len(st.session_state["flt_phases"])
    with st.expander(f"Global Filters — {n_ph} phases", expanded=True, icon=":material/calendar_month:"):
        q_start, q_end = st.select_slider(
            "Time Horizon (Quarter Range)",
            options=all_quarters,
            value=(all_quarters[0], all_quarters[-1]),
            key="flt_q_range",
        )
        sel_phases = st.multiselect(
            f"Pandemic Phase — {n_ph} selected",
            options=PHASE_ORDER,
            key="flt_phases",
        )

    # 2. Geography Filters (Collapsed by Default to Prevent Chip Bloat)
    n_ctry = len(st.session_state["flt_countries"])
    n_who = len(st.session_state["flt_who"])
    n_inc = len(st.session_state["flt_income"])
    with st.expander(
        f"Geography — {n_ctry} countries, {n_who} regions",
        expanded=False,
        icon=":material/public:",
    ):
        st.selectbox(
            "Quick Cohort Preset",
            options=PRESET_OPTIONS,
            key="flt_preset",
            on_change=_apply_preset_callback,
        )
        sel_who = st.multiselect(
            f"WHO Region — {n_who} selected",
            options=all_who,
            key="flt_who",
        )
        sel_income = st.multiselect(
            f"Income Group — {n_inc} selected",
            options=INCOME_ORDER,
            key="flt_income",
        )
        sel_countries_raw = st.multiselect(
            f"Countries — {n_ctry} selected",
            options=all_countries,
            key="flt_countries",
        )

    # 3. Healthcare Characteristics (Collapsed by Default)
    n_mod = len(st.session_state["flt_models"])
    with st.expander(
        f"Healthcare — {n_mod} models",
        expanded=False,
        icon=":material/medical_services:",
    ):
        sel_models = st.multiselect(
            f"Healthcare Model — {n_mod} selected",
            options=MODEL_ORDER,
            key="flt_models",
        )
        weighted_agg = st.toggle(
            "Population-Weighted Regional Average",
            key="flt_weighted",
            help=(
                "Weights simulated regional records by population_thousands. Note: a population-weighted "
                "average of regional medians (such as elective waiting weeks) is not a true national median, "
                "and weighted regional rates do not recreate pooled patient-level denominators."
            ),
        )

    st.button(
        "Reset Filters",
        key="btn_reset_filters",
        icon=":material/restart_alt:",
        width="stretch",
        on_click=_reset_filters_callback,
    )

    # Intersect geography/model constraints cleanly with selected countries
    sel_countries = countries_df[
        countries_df["country_name"].isin(sel_countries_raw)
        & countries_df["who_region"].isin(sel_who)
        & countries_df["income_group"].isin(sel_income)
        & countries_df["healthcare_model"].isin(sel_models)
    ]["country_name"].tolist()

    st.markdown(
        f"""
        <div class="cf-filter-summary">
            <strong>Active Scope</strong><br/>
            Countries: {len(sel_countries)} / 32 &nbsp;·&nbsp; WHO Regions: {len(sel_who)} / 6<br/>
            Period: {q_start} – {q_end} ({len(sel_phases)} phases)<br/>
            Rollup: {'Pop.-weighted avg' if weighted_agg else 'Unweighted mean'}
        </div>
        """,
        unsafe_allow_html=True,
    )

# Apply Global Filters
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

active_module = st.session_state["active_module"]
n_regions_active = int(perf_f["system_id"].nunique()) if not perf_f.empty else 0

COMMON_META = [
    ("Period", f"{q_start} – {q_end}", False),
    ("Latest Data", latest_dataset_quarter, False),
    ("Dataset", f"{len(sel_countries)}/32 Countries · Synthetic", False),
    ("Alignment", "SDG 3 & SDG 12 Operational", True),
]

DATASET_NOTICE = (
    "info",
    "Historical & Synthetic Dataset (Through 2024 Q4):",
    "32 reference countries and 212 simulated regions (not real administrative boundaries or live hospital monitoring). "
    "Population-weighted averages of regional medians (e.g., elective waiting weeks) are not true national medians; "
    "CVD, cancer, and mortality are crude all-age rates while diabetes (20–79) is age-adjusted.",
)
SDG_NOTICE = (
    "leaf",
    "SDG 3 & SDG 12 Resource Efficiency Scope:",
    "CareFlow Intelligence supports SDG 3 (health system capacity) and SDG 12 (operational resource efficiency) through operational proxies "
    "(avoidable readmissions, prolonged LOS, ED delays, ICU pressure, workforce strain, expenditure). "
    "The supplied dataset does not directly measure medicine inventory, stockouts, expiry, physical medical waste, or carbon emissions.",
)

if perf_f.empty:
    render_page_header(
        "CareFlow Intelligence",
        active_module,
        "No historical records match the active sidebar filters.",
        COMMON_META,
        icon="alert",
    )
    st.warning(
        "No records match the current sidebar filter combination. Use **Reset Filters** in the sidebar or widen your country, phase, or quarter selection."
    )
    st.stop()


# ===========================================================================
# MODULE 1: EXECUTIVE COMMAND
# ===========================================================================
if active_module == "Executive Command":
    render_page_header(
        "Executive Overview",
        "Executive Command",
        "32-country healthcare performance, capacity pressure, and operational resilience (2018 Q1–2024 Q4).",
        COMMON_META,
        icon="command",
    )
    render_notice_row([DATASET_NOTICE, SDG_NOTICE])

    with st.expander("Methodology, Operational Proxies & Essential Supplies Data Requirements", icon=":material/info:"):
        st.markdown(
            "- **Operational Resource-Efficiency Proxies (SDG 3 & SDG 12):** High ICU occupancy signals reduced reserve capacity; low ED 4-hr compliance signals emergency congestion; rising elective waits signal planned-care backlogs; elevated 30-day readmissions and prolonged length of stay highlight potential repeat-care and bed-utilisation inefficiencies. These are **operational proxies**, not direct measurements of physical waste or emissions.\n"
            "- **Essential Supplies & Procurement Data Gap:** The supplied dataset contains no medicine stock balances, stockouts, expiry dates, procurement orders, or waste/emissions records. Future deployment requires integrating facility-level inventory, opening/closing balances, stockout logs, expiry/waste logs, procurement/supplier orders, and dispensing records (detailed in `documentation/METHODOLOGY.md`)."
        )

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
        wf_lbl = f"Annual Q4: {latest_wy} Q4"
    else:
        burnout_cur, burnout_pre = float("nan"), float("nan")
        wf_lbl = "Annual Q4: None in range"

    render_section_heading(
        "Headline Performance Indicators",
        f"Latest selected quarter: {latest_label} ({wf_lbl}) · {aggregation_label(weighted_agg)}",
        icon="pulse",
    )
    render_kpi_grid(
        [
            ("ed_4hr_pct", weighted_mean(latest_perf["ed_4hr_pct"], w_cur), weighted_mean(pre_perf_cohort["ed_4hr_pct"], w_pre), "vs Pre-Pandemic"),
            ("elective_wait_weeks", weighted_mean(latest_perf["elective_wait_weeks"], w_cur), weighted_mean(pre_perf_cohort["elective_wait_weeks"], w_pre), "vs Pre-Pandemic (avg reg. median)"),
            ("icu_occupancy_pct", weighted_mean(latest_perf["icu_occupancy_pct"], w_cur), weighted_mean(pre_perf_cohort["icu_occupancy_pct"], w_pre), "vs Pre-Pandemic"),
            ("excess_mortality_per_100k", weighted_mean(latest_perf["excess_mortality_per_100k"], w_cur), weighted_mean(pre_perf_cohort["excess_mortality_per_100k"], w_pre), "vs Pre-Pandemic (crude)"),
            ("health_spend_per_capita_usd", weighted_mean(latest_perf["health_spend_per_capita_usd"], w_cur), weighted_mean(pre_perf_cohort["health_spend_per_capita_usd"], w_pre), "vs Pre-Pandemic"),
            ("burnout_index", burnout_cur, burnout_pre, "vs 2018–19 Q4"),
        ]
    )

    # Dynamic Executive Insights
    insights = generate_executive_insights(perf_f, work_f, perf_df, weighted=weighted_agg)
    if insights:
        render_section_heading(
            "Dynamic Dashboard Insights",
            "Computed directly from the active filtered cohort and reporting window",
            icon="info",
        )
        render_insight_grid(insights)

    # Global Footprint Section (Balanced Map + Country Ranking)
    render_section_heading(
        "32-Country Comparative Footprint",
        "Country-level comparisons across the 32 reference countries in this dataset (unshaded nations are outside the dataset)",
        icon="map",
    )
    c_map_ctrl1, c_map_ctrl2 = st.columns([2, 1])
    with c_map_ctrl1:
        map_metric = st.selectbox(
            "Select Indicator for 32-Country Map & Ranking",
            options=PERFORMANCE_METRICS + WORKFORCE_METRICS,
            index=PERFORMANCE_METRICS.index("strain_index"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="exec_map_metric",
        )
    with c_map_ctrl2:
        map_period = st.radio(
            "Reporting Snapshot",
            options=["Latest Selected Quarter", "Selected Period Average"],
            horizontal=True,
            key="exec_map_period",
        )

    is_wf_metric = METRIC_META[map_metric]["table"] == "workforce"
    src_df = work_f if is_wf_metric else perf_f
    if src_df.empty:
        st.info("No data available for this indicator in the selected window (workforce data is recorded annually in Q4 only).")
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
            color_scale = [[0.0, "#EBF3F7"], [0.5, "#527FA5"], [1.0, "#153B5B"]]
        elif higher_better is False:
            color_scale = [[0.0, "#EDF7F2"], [0.5, "#E0B36B"], [1.0, "#B54745"]]
        else:
            color_scale = [[0.0, "#EEF5F9"], [0.5, "#527FA5"], [1.0, "#153B5B"]]

        col_map, col_rank = st.columns([3, 2], gap="medium")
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
                labels={map_metric: f"{METRIC_META[map_metric]['short']} ({METRIC_META[map_metric]['unit']})"},
                color_continuous_scale=color_scale,
                title=f"32-Country Map — {METRIC_META[map_metric]['short']} ({snap_label})",
            )
            fig_map.update_geos(
                showframe=False,
                showcoastlines=True,
                coastlinecolor="#CBD5DF",
                showland=True,
                landcolor="#F1F5F8",
                projection_type="natural earth",
                bgcolor="#FFFFFF",
            )
            style_fig(fig_map, height=455, show_legend=False)
            fig_map.update_layout(
                margin=dict(l=4, r=4, t=48, b=60),
                coloraxis_colorbar=dict(
                    orientation="h",
                    y=-0.12,
                    yanchor="top",
                    x=0.5,
                    xanchor="center",
                    thickness=10,
                    len=0.78,
                    title_font_size=11,
                    tickfont_size=11,
                ),
            )
            st.plotly_chart(fig_map, width="stretch")
            st.caption(
                f"Coverage: **{len(map_agg)} of 32** reference countries · Aggregation: *{agg_desc_map}*. {METRIC_META[map_metric]['note']}"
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
                color_discrete_sequence=CHART_PALETTE,
                category_orders={"income_group": INCOME_ORDER},
                text=map_metric,
                title=f"Top 12 Countries — {METRIC_META[map_metric]['short']} ({snap_label})",
                labels={
                    map_metric: f"{METRIC_META[map_metric]['short']} ({METRIC_META[map_metric]['unit']})",
                    "country_name": "",
                },
            )
            fig_rank.update_traces(
                texttemplate="%{text:.1f}",
                textposition="outside",
                cliponaxis=False,
                textfont_size=11,
            )
            style_fig(fig_rank, height=455)
            fig_rank.update_layout(margin=dict(l=10, r=42, t=52, b=102))
            st.plotly_chart(fig_rank, width="stretch")

    # Historical Trend Section
    render_section_heading(
        "Historical Pandemic Phase Trends",
        f"Quarterly trajectories across 2018 Q1–2024 Q4 · {aggregation_label(weighted_agg)}",
        icon="burden",
    )
    tc1, tc2, tc3 = st.columns([2, 2, 2])
    with tc1:
        ts_metric_1 = st.selectbox(
            "Primary Trend Indicator",
            options=PERFORMANCE_METRICS,
            index=PERFORMANCE_METRICS.index("ed_4hr_pct"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="ts_m1",
        )
    with tc2:
        ts_metric_2 = st.selectbox(
            "Secondary Trend Indicator",
            options=PERFORMANCE_METRICS,
            index=PERFORMANCE_METRICS.index("elective_wait_weeks"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="ts_m2",
        )
    with tc3:
        ts_group_by = st.selectbox(
            "Group Series By",
            options=["income_group", "healthcare_model", "who_region", "country_name"],
            format_func=lambda x: {
                "income_group": "World Bank Income Group",
                "healthcare_model": "Healthcare Financing Model",
                "who_region": "WHO Region",
                "country_name": "Top 8 Selected Countries (by Population)",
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

    col_ts1, col_ts2 = st.columns(2, gap="medium")
    for col, mk in [(col_ts1, ts_metric_1), (col_ts2, ts_metric_2)]:
        with col:
            agg_txt = aggregation_label(weighted_agg, mk)
            fig_ts = px.line(
                ts_agg,
                x="year_quarter",
                y=mk,
                color=ts_group_by,
                markers=True,
                color_discrete_sequence=CHART_PALETTE,
                title=f"{METRIC_META[mk]['short']} ({METRIC_META[mk]['unit']})",
                labels={"year_quarter": "Quarter", mk: f"{METRIC_META[mk]['short']} ({METRIC_META[mk]['unit']})"},
            )
            fig_ts.update_traces(line=dict(width=2.2), marker=dict(size=5))
            add_phase_shading(fig_ts, dates_f)
            fig_ts.update_xaxes(tickangle=-35, nticks=9)
            style_fig(fig_ts, height=400)
            st.plotly_chart(fig_ts, width="stretch")


# ===========================================================================
# MODULE 2: UK & GLOBAL BENCHMARKING
# ===========================================================================
elif active_module == "UK & Global Benchmarking":
    render_page_header(
        "Peer Comparison",
        "UK & Global Benchmarking",
        "Structured cohort benchmarking of focus countries against High-Income, EU, OECD, and financing-model peers within the 32-country dataset.",
        COMMON_META,
        icon="benchmark",
    )

    available_focus = sorted(perf_f["country_name"].unique().tolist())
    default_focus_idx = available_focus.index("United Kingdom") if "United Kingdom" in available_focus else 0

    bc1, bc2, bc3 = st.columns([2, 2, 2])
    with bc1:
        focus_country = st.selectbox("Focus Country", options=available_focus, index=default_focus_idx, key="bench_focus")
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
            "Spotlight Comparison Indicator",
            options=PERFORMANCE_METRICS,
            index=PERFORMANCE_METRICS.index("elective_wait_weeks"),
            format_func=lambda k: METRIC_META[k]["label"],
            key="bench_metric",
        )

    f_row = countries_df[countries_df["country_name"] == focus_country].iloc[0]
    if peer_mode == "Same Income Group":
        peer_list = countries_df[
            (countries_df["income_group"] == f_row["income_group"]) & (countries_df["country_name"] != focus_country)
        ]["country_name"].tolist()
    elif peer_mode == "Same Healthcare Model":
        peer_list = countries_df[
            (countries_df["healthcare_model"] == f_row["healthcare_model"]) & (countries_df["country_name"] != focus_country)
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

    sub_all_time = perf_df[perf_df["date_id"].between(id_start, id_end)].copy()
    f_sub = sub_all_time[sub_all_time["country_name"] == focus_country]
    p_sub = sub_all_time[sub_all_time["country_name"].isin(peer_list)]
    wf_f = f_sub["population_thousands"] if weighted_agg else None
    wf_p = p_sub["population_thousands"] if weighted_agg else None
    wf_g = sub_all_time["population_thousands"] if weighted_agg else None

    f_val = weighted_mean(f_sub[bench_metric], wf_f)
    p_val = weighted_mean(p_sub[bench_metric], wf_p)
    g_val = weighted_mean(sub_all_time[bench_metric], wf_g)
    f_spend = weighted_mean(f_sub["health_spend_per_capita_usd"], wf_f)
    p_spend = weighted_mean(p_sub["health_spend_per_capita_usd"], wf_p)

    render_comparison_strip(
        [
            (f"{focus_country} ({METRIC_META[bench_metric]['short']})", format_metric(bench_metric, f_val), f"{f_row['income_group']} · {f_row['healthcare_model']}"),
            (f"{peer_mode} ({len(peer_list)} countries)", format_metric(bench_metric, p_val), f"{q_start} – {q_end} · {aggregation_label(weighted_agg, bench_metric)}"),
            ("32-Country Dataset Mean", format_metric(bench_metric, g_val), f"{q_start} – {q_end}"),
            ("Independent Financial Context", f"${f_spend:,.0f} vs ${p_spend:,.0f}", f"{focus_country} vs {peer_mode} Spend/Capita (excluded from radar)"),
        ]
    )

    render_section_heading(
        "Relative Comparison Profile & Historical Trajectory",
        f"Reporting window: {q_start} – {q_end} · 5 operational, clinical, and workforce pillars (spending excluded)",
        icon="benchmark",
    )

    col_radar, col_trend = st.columns([2, 3], gap="medium")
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
                (focus_country, "Focus", COLORS["primary"], "rgba(21, 59, 91, 0.16)"),
                (f"{peer_mode} Mean", "Peer Cohort Mean", COLORS["secondary"], "rgba(8, 126, 131, 0.10)"),
                ("32-Country Mean", "32-Country Mean", COLORS["neutral"], "rgba(132, 149, 163, 0.05)"),
            ]:
                vals = radar_df[col_key].tolist()
                fig_rad.add_trace(
                    go.Scatterpolar(
                        r=vals + [vals[0]],
                        theta=dims_closed,
                        fill="toself",
                        fillcolor=fill,
                        line=dict(color=color, width=2.4 if col_key == "Focus" else 1.7),
                        name=series_name,
                    )
                )
            fig_rad.update_layout(
                polar=dict(
                    bgcolor="#FFFFFF",
                    radialaxis=dict(visible=True, range=[0, 100], tickfont_size=10, gridcolor=COLORS["gridline"]),
                    angularaxis=dict(tickfont_size=11, gridcolor=COLORS["gridline"]),
                ),
                title="5-Pillar Relative Profile (0–100)",
            )
            style_fig(fig_rad, height=430)
            fig_rad.update_layout(margin=dict(l=64, r=64, t=54, b=88))
            st.plotly_chart(fig_rad, width="stretch")

            with st.expander("Radar Methodology & Relative Scaling Notes", icon=":material/info:"):
                st.markdown(
                    f"- **Relative Tool Only:** Scores (`0–100`, higher = more favourable) are min-max normalised across the **32 reference countries** over **{q_start}–{q_end}**. A score of 80 reflects relative standing in this dataset, not an international clinical standard.\n"
                    "- **Spending Excluded:** Healthcare expenditure per capita is presented separately as an independent financial indicator so higher spending does not inflate resilience scores."
                )
                for rd in RADAR_DIMENSIONS:
                    st.markdown(f"- **{rd['plain_name']}**: {rd['formula']}")

    with col_trend:
        focus_ts = aggregate_metrics(f_sub, ["date_id", "year_quarter"], [bench_metric], weighted=weighted_agg)
        focus_ts["Group"] = focus_country
        peer_ts = aggregate_metrics(p_sub, ["date_id", "year_quarter"], [bench_metric], weighted=weighted_agg)
        peer_ts["Group"] = f"{peer_mode} Mean"
        glob_ts = aggregate_metrics(sub_all_time, ["date_id", "year_quarter"], [bench_metric], weighted=weighted_agg)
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
                focus_country: COLORS["primary"],
                f"{peer_mode} Mean": COLORS["secondary"],
                "32-Country Mean": COLORS["neutral"],
            },
            title=f"{focus_country} vs. Peers — {METRIC_META[bench_metric]['short']}",
            labels={"year_quarter": "Quarter", bench_metric: f"{METRIC_META[bench_metric]['short']} ({METRIC_META[bench_metric]['unit']})"},
        )
        fig_comp.update_traces(line=dict(width=2.3), marker=dict(size=5))
        add_phase_shading(fig_comp, dates_f)
        fig_comp.update_xaxes(tickangle=-35, nticks=10)
        style_fig(fig_comp, height=430)
        st.plotly_chart(fig_comp, width="stretch")

    with st.expander(f"Weighted vs. Unweighted Aggregation Comparison ({focus_country} vs. {peer_mode})", icon=":material/balance:"):
        cmp_metrics = ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "beds_per_1000", "health_spend_per_capita_usd", "strain_index"]
        cmp_rows = [
            {
                "Indicator": METRIC_META[mk]["short"],
                "Unit": METRIC_META[mk]["unit"],
                f"{focus_country} (Pop.-Wtd)": round(weighted_mean(f_sub[mk], f_sub["population_thousands"]), 2),
                f"{focus_country} (Unweighted)": round(weighted_mean(f_sub[mk], None), 2),
                f"{peer_mode} (Pop.-Wtd)": round(weighted_mean(p_sub[mk], p_sub["population_thousands"]), 2),
                f"{peer_mode} (Unweighted)": round(weighted_mean(p_sub[mk], None), 2),
            }
            for mk in cmp_metrics
        ]
        st.dataframe(pd.DataFrame(cmp_rows), width="stretch", hide_index=True)
        st.caption(
            "Population weighting weights simulated regions by population_thousands. For Elective Wait, both columns represent averages of regional medians (not true national medians)."
        )

    render_section_heading(
        "Pre- vs. Post-Pandemic Structural Shift & Financing Models",
        f"Comparing Pre-Pandemic (2018 Q1–2020 Q1) against Post-Pandemic (2023 Q1–2024 Q4) · {agg_txt_b}",
        icon="operations",
    )

    col_dumb, col_model = st.columns([3, 2], gap="medium")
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
                phase_plot = (
                    pd.concat([phase_df.head(8), phase_df.tail(7), phase_df[phase_df["country_name"] == focus_country]])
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
                        line=dict(color=COLORS["primary"] if is_focus else "#CBD5DF", width=3.2 if is_focus else 2.0),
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
                    marker=dict(color=COLORS["neutral"], size=9),
                )
            )
            fig_dumb.add_trace(
                go.Scatter(
                    x=phase_plot["Post-Pandemic"],
                    y=phase_plot["country_name"],
                    mode="markers",
                    name="Post-Pandemic (2023–2024)",
                    marker=dict(color=COLORS["negative"], size=10, symbol="diamond"),
                )
            )
            fig_dumb.update_layout(
                title=f"Pre- vs. Post-Pandemic Shift — {METRIC_META[bench_metric]['short']}",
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
            color_discrete_sequence=CHART_PALETTE,
            title=f"{METRIC_META[bench_metric]['short']} by Financing Model",
            labels={"healthcare_model": "", bench_metric: f"{METRIC_META[bench_metric]['short']} ({METRIC_META[bench_metric]['unit']})"},
        )
        fig_box.update_xaxes(tickangle=-22)
        style_fig(fig_box, height=450, show_legend=False)
        st.plotly_chart(fig_box, width="stretch")


# ===========================================================================
# MODULE 3: HOSPITAL OPERATIONS & STRAIN
# ===========================================================================
elif active_module == "Hospital Operations & Strain":
    render_page_header(
        "Operations Intelligence",
        "Hospital Operations & Strain",
        "Capacity utilisation, emergency throughput, elective waiting times, length of stay, and avoidable readmissions.",
        COMMON_META,
        icon="operations",
    )

    # Section 1: Operational Overview
    latest_did = int(perf_f["date_id"].max())
    latest_label = str(perf_f.loc[perf_f["date_id"] == latest_did, "year_quarter"].iloc[0])
    latest_op = perf_f[perf_f["date_id"] == latest_did]
    pre_op = perf_df[perf_df["country_name"].isin(sel_countries) & (perf_df["pandemic_phase"] == "Pre-Pandemic")]
    w_o1 = latest_op["population_thousands"] if weighted_agg else None
    w_o0 = pre_op["population_thousands"] if weighted_agg else None

    render_section_heading(
        "Section 1 — Operational Overview",
        f"Latest selected quarter: {latest_label} vs. Pre-Pandemic baseline · {aggregation_label(weighted_agg)}",
        icon="pulse",
    )
    render_kpi_grid(
        [
            ("icu_occupancy_pct", weighted_mean(latest_op["icu_occupancy_pct"], w_o1), weighted_mean(pre_op["icu_occupancy_pct"], w_o0), "vs Pre-Pandemic"),
            ("ed_4hr_pct", weighted_mean(latest_op["ed_4hr_pct"], w_o1), weighted_mean(pre_op["ed_4hr_pct"], w_o0), "vs Pre-Pandemic"),
            ("elective_wait_weeks", weighted_mean(latest_op["elective_wait_weeks"], w_o1), weighted_mean(pre_op["elective_wait_weeks"], w_o0), "vs Pre-Pandemic (avg reg. median)"),
            ("avg_length_of_stay_days", weighted_mean(latest_op["avg_length_of_stay_days"], w_o1), weighted_mean(pre_op["avg_length_of_stay_days"], w_o0), "vs Pre-Pandemic"),
            ("readmission_30d_pct", weighted_mean(latest_op["readmission_30d_pct"], w_o1), weighted_mean(pre_op["readmission_30d_pct"], w_o0), "vs Pre-Pandemic"),
        ]
    )

    # Section 2: Operational Pressure
    render_section_heading(
        "Section 2 — Operational Pressure & Project-Defined Strain Index",
        "Comparative capacity bottlenecks across reference countries",
        icon="operations",
    )
    with st.expander("About the Project-Defined Operational Strain Index (0–100)", icon=":material/info:"):
        st.markdown(
            "The **Project-Defined Operational Strain Index** is a comparative decision-support composite "
            "(**not a clinically validated healthcare risk score**). **Higher scores indicate greater combined operational strain.**\n"
            "- **Normalisation:** Each component is min-max scaled against its 2nd–98th percentile across all 5,936 region-quarters and clipped to `[0, 1]`.\n"
            "- **Component Weights:**"
        )
        for _, (comp_label, comp_w) in STRAIN_WEIGHTS.items():
            st.markdown(f"  - **{comp_label}**: `{int(comp_w * 100)}%`")

    op_c1, op_c2 = st.columns([2, 1])
    with op_c1:
        op_color_by = st.radio(
            "Group Bubbles By",
            options=["healthcare_model", "income_group", "who_region"],
            format_func=lambda x: {"healthcare_model": "Healthcare Model", "income_group": "Income Group", "who_region": "WHO Region"}[x],
            horizontal=True,
            key="op_color",
        )
    with op_c2:
        op_q_sel = st.selectbox(
            "Snapshot Quarter",
            options=sorted(perf_f["year_quarter"].unique().tolist(), reverse=True),
            index=0,
            key="op_q",
        )

    op_snap = perf_f[perf_f["year_quarter"] == op_q_sel]
    op_country = aggregate_metrics(
        op_snap,
        ["country_name", "healthcare_model", "income_group", "who_region", "population_millions"],
        ["icu_occupancy_pct", "ed_4hr_pct", "beds_per_1000", "elective_wait_weeks", "avg_length_of_stay_days", "readmission_30d_pct", "strain_index"],
        weighted=weighted_agg,
    )

    col_op1, col_op2 = st.columns(2, gap="medium")
    with col_op1:
        fig_quad = px.scatter(
            op_country,
            x="icu_occupancy_pct",
            y="ed_4hr_pct",
            size="population_millions",
            color=op_color_by,
            hover_name="country_name",
            hover_data={"strain_index": ":.1f", "readmission_30d_pct": ":.1f", "avg_length_of_stay_days": ":.1f"},
            size_max=36,
            color_discrete_sequence=CHART_PALETTE,
            title=f"ICU Occupancy vs. ED 4-Hr ({op_q_sel})",
            labels={"icu_occupancy_pct": "ICU Bed Occupancy (%)", "ed_4hr_pct": "ED 4-Hour Compliance (%)"},
        )
        fig_quad.add_vline(x=85, line_dash="dash", line_color=COLORS["negative"], annotation_text="85% ICU")
        fig_quad.add_hline(y=76, line_dash="dash", line_color=COLORS["warning"], annotation_text="76% ED")
        style_fig(fig_quad, height=435)
        st.plotly_chart(fig_quad, width="stretch")

    with col_op2:
        fig_beds = px.scatter(
            op_country,
            x="beds_per_1000",
            y="elective_wait_weeks",
            size="avg_length_of_stay_days",
            color=op_color_by,
            hover_name="country_name",
            hover_data={"avg_length_of_stay_days": ":.1f", "readmission_30d_pct": ":.1f"},
            size_max=30,
            color_discrete_sequence=CHART_PALETTE,
            title=f"Beds / 1k vs. Elective Wait ({op_q_sel})",
            labels={"beds_per_1000": "Hospital Beds / 1,000 Population", "elective_wait_weeks": "Avg Regional Median Wait (Weeks)"},
        )
        x_l, y_l, _, r_val, _ = compute_ols_line(op_country["beds_per_1000"], op_country["elective_wait_weeks"])
        if len(x_l) > 0:
            fig_beds.add_trace(
                go.Scatter(x=x_l, y=y_l, mode="lines", name=f"OLS Trend (r={r_val:+.2f})", line=dict(color=COLORS["primary"], dash="dot", width=2))
            )
        style_fig(fig_beds, height=435)
        st.plotly_chart(fig_beds, width="stretch")

    # Section 3: Historical Operational Trends
    render_section_heading(
        "Section 3 — Historical Operational Trends",
        f"Quarterly trajectories by income group ({q_start}–{q_end}) · {aggregation_label(weighted_agg)}",
        icon="burden",
    )
    op_ts = aggregate_metrics(
        perf_f,
        ["date_id", "year_quarter", "income_group"],
        ["icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks"],
        weighted=weighted_agg,
    ).sort_values("date_id")

    tr_c1, tr_c2, tr_c3 = st.columns(3, gap="medium")
    for col, mk, title_s in [
        (tr_c1, "icu_occupancy_pct", "ICU Occupancy (%)"),
        (tr_c2, "ed_4hr_pct", "ED 4-Hour Compliance (%)"),
        (tr_c3, "elective_wait_weeks", "Avg Regional Elective Wait (Weeks)"),
    ]:
        with col:
            fig_t = px.line(
                op_ts,
                x="year_quarter",
                y=mk,
                color="income_group",
                category_orders={"income_group": INCOME_ORDER},
                color_discrete_sequence=CHART_PALETTE,
                title=title_s,
                labels={"year_quarter": "Quarter", mk: METRIC_META[mk]["unit"]},
            )
            fig_t.update_traces(line=dict(width=2.0))
            add_phase_shading(fig_t, dates_f, show_labels=False)
            fig_t.update_xaxes(tickangle=-40, nticks=6)
            style_fig(fig_t, height=360)
            st.plotly_chart(fig_t, width="stretch")

    # Section 4: Comparative Regional Analysis (Simulated Regions)
    render_section_heading(
        "Section 4 — Comparative Analysis & Simulated Sub-System Regions",
        "212 simulated regional identifiers (fictional simulation units; not real administrative boundaries)",
        icon="table",
    )
    dr_c1, dr_c2 = st.columns([2, 2])
    with dr_c1:
        avail_drill = sorted(perf_f["country_name"].unique().tolist())
        drill_country = st.selectbox(
            "Inspect Simulated Regional Dispersion",
            options=avail_drill,
            index=avail_drill.index("United Kingdom") if "United Kingdom" in avail_drill else 0,
            key="drill_country",
        )
    with dr_c2:
        drill_metric = st.selectbox(
            "Regional Heatmap Indicator",
            options=["strain_index", "ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "beds_per_1000", "readmission_30d_pct", "avg_length_of_stay_days"],
            format_func=lambda k: METRIC_META[k]["label"],
            key="drill_metric",
        )

    reg_df = perf_f[perf_f["country_name"] == drill_country].sort_values(["system_code", "date_id"])
    piv_reg = reg_df.pivot(index="system_code", columns="year_quarter", values=drill_metric)

    col_hm, col_tbl = st.columns([3, 2], gap="medium")
    with col_hm:
        hm_scale = (
            [[0.0, "#EBF3F7"], [0.5, "#527FA5"], [1.0, "#153B5B"]]
            if METRIC_META[drill_metric]["higher_is_better"]
            else [[0.0, "#EDF7F2"], [0.5, "#E0B36B"], [1.0, "#B54745"]]
        )
        fig_hm = px.imshow(
            piv_reg,
            aspect="auto",
            color_continuous_scale=hm_scale,
            title=f"{drill_country} Simulated Regions — {METRIC_META[drill_metric]['short']} ({METRIC_META[drill_metric]['unit']})",
            labels=dict(x="Quarter", y="Simulated Region ID", color=METRIC_META[drill_metric]["short"]),
        )
        fig_hm.update_xaxes(tickangle=-40)
        style_fig(fig_hm, height=400, show_legend=False)
        st.plotly_chart(fig_hm, width="stretch")

    with col_tbl:
        reg_summary = (
            reg_df[reg_df["year_quarter"] == op_q_sel][
                ["system_code", "area_type", "population_thousands", "hospitals_count", "strain_index", "ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct", "avg_length_of_stay_days"]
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
        st.caption(f"**{drill_country} Simulated Regional Scorecard ({op_q_sel})** — `area_type` sets volume split only (flat rates).")
        st.dataframe(reg_summary, width="stretch", hide_index=True, height=345)


# ===========================================================================
# MODULE 4: WORKFORCE & BURNOUT
# ===========================================================================
elif active_module == "Workforce & Burnout":
    render_page_header(
        "Workforce Intelligence",
        "Workforce & Burnout",
        "Annual Q4 clinical staffing density, vacancy rates, staff burnout, and observational associations with hospital indicators.",
        COMMON_META,
        icon="workforce",
    )
    render_notice_row(
        [
            (
                "info",
                "Annual Q4 Survey Frequency:",
                "Workforce metrics are annual Q4 staff survey observations (1 per simulated region per year, 1,484 records total), not quarterly records. "
                "All comparisons with hospital performance indicators are matched strictly on Q4 quarters and represent observational associations, not causal proof.",
            )
        ]
    )

    if work_f.empty:
        st.warning("No annual Q4 workforce survey records fall inside the selected quarter range (2018 Q4–2024 Q4).")
    else:
        # Section 1: Workforce Overview
        latest_yr = int(work_f["survey_year"].max())
        w_lat = work_f[work_f["survey_year"] == latest_yr]
        w_base = work_df[work_df["country_name"].isin(sel_countries) & (work_df["survey_year"].isin([2018, 2019]))]
        wt_l = w_lat["population_thousands"] if weighted_agg else None
        wt_b = w_base["population_thousands"] if weighted_agg else None

        render_section_heading(
            "Section 1 — Workforce Overview",
            f"Latest annual survey in range: {latest_yr} Q4 vs. 2018–19 Q4 baseline · {aggregation_label(weighted_agg)}",
            icon="workforce",
        )
        render_kpi_grid(
            [
                (mk, weighted_mean(w_lat[mk], wt_l), weighted_mean(w_base[mk], wt_b), "vs 2018–19 Q4")
                for mk in WORKFORCE_METRICS
            ]
        )

        # Section 2: Workforce Pressure (Vacancy vs Burnout + International Recruitment)
        vb_active = compute_workforce_association(work_f, "vacancy_rate_pct", "burnout_index")
        vb_full = compute_workforce_association(work_df, "vacancy_rate_pct", "burnout_index")
        render_section_heading(
            "Section 2 — Workforce Pressure",
            f"Vacancy–Burnout observational association: r = {vb_active['r']:+.3f} (active n={vb_active['n']:,}) · Full Q4 dataset r = {vb_full['r']:+.3f} (n={vb_full['n']:,})",
            icon="alert",
        )

        col_vp1, col_vp2 = st.columns([3, 2], gap="medium")
        with col_vp1:
            vb_country = aggregate_metrics(
                work_f,
                ["country_name", "survey_year", "income_group"],
                ["vacancy_rate_pct", "burnout_index"],
                weighted=weighted_agg,
            )
            x_l, y_l, _, r_c, r2_c = compute_ols_line(vb_country["vacancy_rate_pct"], vb_country["burnout_index"])
            fig_vb = px.scatter(
                vb_country,
                x="vacancy_rate_pct",
                y="burnout_index",
                color="income_group",
                hover_name="country_name",
                hover_data=["survey_year"],
                opacity=0.72,
                category_orders={"income_group": INCOME_ORDER},
                color_discrete_sequence=CHART_PALETTE,
                title=f"Vacancy vs. Burnout (Annual Q4, r = {r_c:+.3f})",
                labels={"vacancy_rate_pct": "Clinical Vacancy Rate (%)", "burnout_index": "Staff Burnout Index (0–100)"},
            )
            if len(x_l) > 0:
                fig_vb.add_trace(
                    go.Scatter(x=x_l, y=y_l, mode="lines", name=f"Linear Association (R²={r2_c:.2f})", line=dict(color=COLORS["primary"], width=2.2, dash="dash"))
                )
            style_fig(fig_vb, height=420)
            st.plotly_chart(fig_vb, width="stretch")

        with col_vp2:
            intl_agg = aggregate_metrics(
                w_lat,
                ["country_name", "income_group"],
                ["international_recruit_pct", "doctors_per_1000", "nurses_per_1000"],
                weighted=weighted_agg,
            ).sort_values("international_recruit_pct", ascending=False)
            top_intl = intl_agg.head(12).sort_values("international_recruit_pct", ascending=True)
            fig_intl = px.bar(
                top_intl,
                x="international_recruit_pct",
                y="country_name",
                color="income_group",
                orientation="h",
                text="international_recruit_pct",
                category_orders={"income_group": INCOME_ORDER},
                color_discrete_sequence=CHART_PALETTE,
                title=f"Foreign-Trained Doctor Share ({latest_yr} Q4)",
                labels={"international_recruit_pct": "Doctors Trained Abroad (%)", "country_name": ""},
            )
            fig_intl.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False, textfont_size=11)
            style_fig(fig_intl, height=420)
            fig_intl.update_layout(margin=dict(l=10, r=44, t=52, b=102))
            st.plotly_chart(fig_intl, width="stretch")

        # Section 3: Historical Patterns
        render_section_heading(
            "Section 3 — Historical Workforce Patterns (2018–2024 Q4)",
            f"Annual Q4 trajectories by World Bank income group · {aggregation_label(weighted_agg)}",
            icon="burden",
        )
        wf_trend = aggregate_metrics(
            work_f,
            ["survey_year", "income_group"],
            ["burnout_index", "vacancy_rate_pct", "nurses_per_1000", "doctors_per_1000"],
            weighted=weighted_agg,
        ).sort_values("survey_year")

        wt1, wt2, wt3 = st.columns(3, gap="medium")
        for col, mk, title_s in [
            (wt1, "burnout_index", "Staff Burnout Index (0–100)"),
            (wt2, "vacancy_rate_pct", "Clinical Vacancy Rate (%)"),
            (wt3, "nurses_per_1000", "Practising Nurses / 1,000"),
        ]:
            with col:
                fig_w = px.line(
                    wf_trend,
                    x="survey_year",
                    y=mk,
                    color="income_group",
                    markers=True,
                    category_orders={"income_group": INCOME_ORDER},
                    color_discrete_sequence=CHART_PALETTE,
                    title=title_s,
                    labels={"survey_year": "Survey Year (Q4)", mk: METRIC_META[mk]["unit"]},
                )
                fig_w.update_traces(line=dict(width=2.1), marker=dict(size=5))
                style_fig(fig_w, height=340)
                st.plotly_chart(fig_w, width="stretch")

        # Section 4: Workforce Insights & Q4 Matched Explorer
        render_section_heading(
            "Section 4 — Workforce Insights & Q4 Performance Associations",
            "Explore observational associations between annual Q4 workforce indicators and Q4 hospital metrics",
            icon="info",
        )
        wl1, wl2, wl3 = st.columns([2, 2, 1])
        with wl1:
            wf_x = st.selectbox(
                "Workforce Indicator (X-Axis, Annual Q4)",
                options=WORKFORCE_METRICS,
                index=WORKFORCE_METRICS.index("burnout_index"),
                format_func=lambda k: METRIC_META[k]["label"],
                key="wf_x",
            )
        with wl2:
            wf_y = st.selectbox(
                "Hospital Indicator (Y-Axis, Q4 Matched)",
                options=["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct", "strain_index", "excess_mortality_per_100k"],
                index=0,
                format_func=lambda k: METRIC_META[k]["label"],
                key="wf_y",
            )
        with wl3:
            wf_grain = st.radio("Observation Grain", options=["All Regions (Q4)", "Country-Year (Q4)"], horizontal=False, key="wf_grain")

        if wf_grain == "Country-Year (Q4)":
            wf_link_df = aggregate_metrics(
                integrated_f, ["country_name", "survey_year", "income_group"], [wf_x, wf_y], weighted=weighted_agg
            )
            hover_col = "country_name"
        else:
            wf_link_df = integrated_f[["system_code", "country_name", "survey_year", "income_group", wf_x, wf_y]].dropna()
            hover_col = "system_code"

        x_l, y_l, _, r_val, r2_val = compute_ols_line(wf_link_df[wf_x], wf_link_df[wf_y])
        fig_wsc = px.scatter(
            wf_link_df,
            x=wf_x,
            y=wf_y,
            color="income_group",
            hover_name=hover_col,
            hover_data=["country_name", "survey_year"],
            opacity=0.65,
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=CHART_PALETTE,
            title=f"{METRIC_META[wf_x]['short']} vs. {METRIC_META[wf_y]['short']} (r = {r_val:+.3f})",
            labels={
                wf_x: f"{METRIC_META[wf_x]['short']} ({METRIC_META[wf_x]['unit']})",
                wf_y: f"{METRIC_META[wf_y]['short']} ({METRIC_META[wf_y]['unit']})",
            },
        )
        if len(x_l) > 0:
            fig_wsc.add_trace(
                go.Scatter(x=x_l, y=y_l, mode="lines", name=f"Linear Association (R²={r2_val:.2f})", line=dict(color=COLORS["primary"], width=2.2, dash="dash"))
            )
        style_fig(fig_wsc, height=400)
        st.plotly_chart(fig_wsc, width="stretch")


# ===========================================================================
# MODULE 5: DISEASE BURDEN & SPEND
# ===========================================================================
elif active_module == "Disease Burden & Spend":
    render_page_header(
        "Epidemiology & Finance",
        "Disease Burden & Healthcare Spend",
        "Chronic and respiratory burden indicators presented separately from independent per-capita healthcare expenditure.",
        COMMON_META,
        icon="burden",
    )

    # Section 1: Disease Burden Overview
    latest_did = int(perf_f["date_id"].max())
    latest_label = str(perf_f.loc[perf_f["date_id"] == latest_did, "year_quarter"].iloc[0])
    latest_d = perf_f[perf_f["date_id"] == latest_did]
    w_d = latest_d["population_thousands"] if weighted_agg else None

    render_section_heading(
        "Section 1 — Disease Burden Overview",
        f"Latest selected quarter: {latest_label} · Crude all-age vs. age-adjusted definitions clearly distinguished",
        icon="pulse",
    )
    render_kpi_grid(
        [
            ("cardiovascular_prevalence_pct", weighted_mean(latest_d["cardiovascular_prevalence_pct"], w_d), None, "", "Crude all-age rate"),
            ("diabetes_prevalence_pct", weighted_mean(latest_d["diabetes_prevalence_pct"], w_d), None, "", "Age-adjusted (adults 20–79)"),
            ("cancer_incidence_per_100k", weighted_mean(latest_d["cancer_incidence_per_100k"], w_d), None, "", "Crude all-age annualised"),
            ("respiratory_illness_pct", weighted_mean(latest_d["respiratory_illness_pct"], w_d), None, "", "Quarterly crude consultation %"),
        ]
    )

    spend_country = aggregate_metrics(
        perf_f,
        ["country_name", "income_group", "healthcare_model", "population_millions"],
        [
            "health_spend_per_capita_usd", "ed_4hr_pct", "elective_wait_weeks", "excess_mortality_per_100k",
            "readmission_30d_pct", "avg_length_of_stay_days", "strain_index",
            "cardiovascular_prevalence_pct", "diabetes_prevalence_pct", "cancer_incidence_per_100k",
            "respiratory_illness_pct", "mortality_per_1000",
        ],
        weighted=weighted_agg,
    )

    dis_col1, dis_col2 = st.columns([2, 3], gap="medium")
    with dis_col1:
        dis_metric = st.selectbox(
            "Select Disease Burden Indicator",
            options=["diabetes_prevalence_pct", "cardiovascular_prevalence_pct", "cancer_incidence_per_100k", "mortality_per_1000"],
            format_func=lambda k: METRIC_META[k]["label"],
            key="dis_m",
        )
        render_notice_row(
            [
                (
                    "info",
                    f"Measurement Definition ({METRIC_META[dis_metric]['measurement_type']}):",
                    METRIC_META[dis_metric]["note"],
                )
            ]
        )
    with dis_col2:
        top_dis = spend_country.sort_values(dis_metric, ascending=False).head(12)
        fig_dis = px.bar(
            top_dis.sort_values(dis_metric, ascending=True),
            x=dis_metric,
            y="country_name",
            color="income_group",
            orientation="h",
            text=dis_metric,
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=CHART_PALETTE,
            title=f"Top 12 — {METRIC_META[dis_metric]['short']} ({q_start}–{q_end})",
            labels={dis_metric: f"{METRIC_META[dis_metric]['short']} ({METRIC_META[dis_metric]['unit']})", "country_name": ""},
        )
        fig_dis.update_traces(texttemplate="%{text:.1f}", textposition="outside", cliponaxis=False, textfont_size=11)
        style_fig(fig_dis, height=420)
        fig_dis.update_layout(margin=dict(l=10, r=44, t=52, b=102))
        st.plotly_chart(fig_dis, width="stretch")

    # Section 2: Healthcare Expenditure (Independent Financial Indicator)
    render_section_heading(
        "Section 2 — Healthcare Expenditure (Independent Financial Indicator)",
        "Higher healthcare spending does not automatically indicate better operational efficiency or clinical outcomes",
        icon="benchmark",
    )
    sp_c1, sp_c2 = st.columns([2, 1])
    with sp_c1:
        eff_y = st.selectbox(
            "Compare Spend / Capita Against Operational or Outcome Indicator",
            options=["strain_index", "ed_4hr_pct", "elective_wait_weeks", "excess_mortality_per_100k", "readmission_30d_pct", "avg_length_of_stay_days"],
            index=0,
            format_func=lambda k: METRIC_META[k]["label"],
            key="eff_y",
        )
    with sp_c2:
        log_x = st.toggle("Log-Scale Spend Axis (USD)", value=True, key="eff_logx")

    ex1, ex2 = st.columns([3, 2], gap="medium")
    with ex1:
        fig_eff = px.scatter(
            spend_country,
            x="health_spend_per_capita_usd",
            y=eff_y,
            size="population_millions",
            color="healthcare_model",
            hover_name="country_name",
            log_x=log_x,
            size_max=34,
            category_orders={"healthcare_model": MODEL_ORDER},
            color_discrete_sequence=CHART_PALETTE,
            title=f"Spend / Capita vs. {METRIC_META[eff_y]['short']}",
            labels={"health_spend_per_capita_usd": "Health Spend / Capita (USD / yr)", eff_y: f"{METRIC_META[eff_y]['short']} ({METRIC_META[eff_y]['unit']})"},
        )
        style_fig(fig_eff, height=430)
        st.plotly_chart(fig_eff, width="stretch")

    with ex2:
        inc_spend = aggregate_metrics(perf_f, ["income_group"], ["health_spend_per_capita_usd"], weighted=weighted_agg)
        inc_spend["income_group"] = pd.Categorical(inc_spend["income_group"], categories=INCOME_ORDER, ordered=True)
        inc_spend = inc_spend.sort_values("income_group")
        fig_isp = px.bar(
            inc_spend,
            x="income_group",
            y="health_spend_per_capita_usd",
            color="income_group",
            text="health_spend_per_capita_usd",
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=CHART_PALETTE,
            title="Spend / Capita by Income Group",
            labels={"income_group": "", "health_spend_per_capita_usd": "USD / person / yr"},
        )
        fig_isp.update_traces(texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False, textfont_size=11)
        fig_isp.update_xaxes(tickangle=-18)
        style_fig(fig_isp, height=420, show_legend=False)
        st.plotly_chart(fig_isp, width="stretch")

    # Section 3: Historical Patterns
    render_section_heading(
        "Section 3 — Historical Disease & Expenditure Patterns",
        f"Quarterly trajectories by income group ({q_start}–{q_end}) · {aggregation_label(weighted_agg)}",
        icon="burden",
    )
    ds_ts = aggregate_metrics(
        perf_f,
        ["date_id", "year_quarter", "income_group"],
        ["respiratory_illness_pct", "health_spend_per_capita_usd"],
        weighted=weighted_agg,
    ).sort_values("date_id")

    ht1, ht2 = st.columns(2, gap="medium")
    with ht1:
        fig_resp = px.line(
            ds_ts,
            x="year_quarter",
            y="respiratory_illness_pct",
            color="income_group",
            markers=True,
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=CHART_PALETTE,
            title="Respiratory Consultations (%, Crude)",
            labels={"year_quarter": "Quarter", "respiratory_illness_pct": "Consultations (%)"},
        )
        fig_resp.update_traces(line=dict(width=2.1), marker=dict(size=4))
        add_phase_shading(fig_resp, dates_f)
        fig_resp.update_xaxes(tickangle=-35, nticks=8)
        style_fig(fig_resp, height=380)
        st.plotly_chart(fig_resp, width="stretch")

    with ht2:
        fig_spt = px.line(
            ds_ts,
            x="year_quarter",
            y="health_spend_per_capita_usd",
            color="income_group",
            markers=True,
            category_orders={"income_group": INCOME_ORDER},
            color_discrete_sequence=CHART_PALETTE,
            title="Annualised Health Spend / Capita Trajectory (USD)",
            labels={"year_quarter": "Quarter", "health_spend_per_capita_usd": "USD / person / yr"},
        )
        fig_spt.update_traces(line=dict(width=2.1), marker=dict(size=4))
        add_phase_shading(fig_spt, dates_f)
        fig_spt.update_xaxes(tickangle=-35, nticks=8)
        style_fig(fig_spt, height=380)
        st.plotly_chart(fig_spt, width="stretch")

    # Section 4: Interpretation Notes & Correlation Matrix
    render_section_heading(
        "Section 4 — Interpretation Notes & Cross-Metric Associations",
        "Measurement definitions, epidemiological limitations, and Q4-matched observational correlations",
        icon="info",
    )
    def_rows = [
        {
            "Indicator": METRIC_META[k]["short"],
            "Measurement Basis": METRIC_META[k]["measurement_type"],
            "Key Interpretation Note": METRIC_META[k]["note"],
        }
        for k in ["diabetes_prevalence_pct", "cardiovascular_prevalence_pct", "cancer_incidence_per_100k", "mortality_per_1000", "respiratory_illness_pct"]
    ]
    st.dataframe(pd.DataFrame(def_rows), width="stretch", hide_index=True)

    with st.expander("View Cross-Metric Pearson Correlation Matrix (Q4 Matched)", icon=":material/grid_on:"):
        corr_cols = [
            "beds_per_1000", "icu_occupancy_pct", "ed_4hr_pct", "elective_wait_weeks",
            "readmission_30d_pct", "avg_length_of_stay_days", "excess_mortality_per_100k",
            "health_spend_per_capita_usd", "doctors_per_1000", "nurses_per_1000",
            "vacancy_rate_pct", "burnout_index",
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
                color_continuous_scale=[[0.0, "#B54745"], [0.5, "#FFFFFF"], [1.0, "#153B5B"]],
                aspect="auto",
                title=f"Observational Pearson Correlations (Q4 Matched, n = {len(integrated_f):,})",
            )
            fig_corr.update_xaxes(tickangle=-35)
            style_fig(fig_corr, height=480, show_legend=False)
            st.plotly_chart(fig_corr, width="stretch")
        else:
            st.info("Select more countries or Q4 years to compute the correlation matrix.")


# ===========================================================================
# MODULE 6: WHAT-IF SIMULATOR & DATA
# ===========================================================================
else:
    render_page_header(
        "Scenario Decision Support",
        "What-If Simulator & Data Explorer",
        "Bounded observational scenario analysis anchored to 2024 Q4 baselines, paired with curated and full CSV exports.",
        COMMON_META,
        icon="simulator",
    )
    render_notice_row(
        [
            (
                "alert",
                "Scenario Disclaimer:",
                "Scenario estimates are generated from historical observational relationships. They are exploratory decision-support outputs, not causal estimates or guaranteed future outcomes. "
                "Estimates are conditional on Ridge Regression (alpha = 1.5) learned associations from 2018–2024 Q4 data and do not constitute real-time forecasting.",
            )
        ]
    )

    models = fit_what_if_models(integrated_q4_df, alpha=RIDGE_ALPHA, n_splits=5)
    any_reliable = any(m.get("reliable", False) for m in models.values())

    if not any_reliable:
        first_warn = next(iter(models.values())).get("warning", "Insufficient data to evaluate models.")
        st.error(f"What-If models could not be reliably evaluated: {first_warn}")
    else:
        sample_m = next(iter(models.values()))
        feat_ranges = sample_m.get("feature_ranges", {})

        # Area A: Baseline Conditions
        render_section_heading(
            "A. Baseline Conditions (2024 Q4)",
            f"Select a reference country · {aggregation_label(weighted_agg)}",
            icon="benchmark",
        )
        sim_country = st.selectbox(
            "Target Reference Country (2024 Q4 Baseline)",
            options=all_countries,
            index=all_countries.index("United Kingdom"),
            key="sim_country",
        )
        base_2024 = integrated_q4_df[
            (integrated_q4_df["country_name"] == sim_country) & (integrated_q4_df["survey_year"] == 2024)
        ]
        wt_sim = base_2024["population_thousands"] if weighted_agg else None
        baseline_state = {
            col: weighted_mean(base_2024[col], wt_sim)
            for col in [
                "beds_per_1000", "doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct",
                "burnout_index", "health_spend_per_capita_usd", "ed_4hr_pct",
                "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct",
            ]
        }

        render_comparison_strip(
            [
                ("Baseline Beds / 1,000", f"{baseline_state['beds_per_1000']:.2f}", f"Spend: ${baseline_state['health_spend_per_capita_usd']:,.0f}/cap"),
                ("Baseline Clinicians / 1k", f"{baseline_state['doctors_per_1000']:.2f} doc · {baseline_state['nurses_per_1000']:.2f} nur", "2024 Q4 annual survey"),
                ("Baseline Workforce Strain", f"{baseline_state['vacancy_rate_pct']:.1f}% vac · {baseline_state['burnout_index']:.1f} burn", "2024 Q4 annual survey"),
                ("Baseline Operations", f"ED {baseline_state['ed_4hr_pct']:.1f}% · Wait {baseline_state['elective_wait_weeks']:.1f}w", f"ICU {baseline_state['icu_occupancy_pct']:.1f}% · Readm {baseline_state['readmission_30d_pct']:.1f}%"),
            ]
        )

        # Area B: Scenario Controls (Balanced Two-Column Grouping)
        render_section_heading(
            "B. Scenario Controls",
            "Physically bounded adjustments relative to 2024 Q4 baseline (prevents negative values or invalid percentages)",
            icon="sliders",
        )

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
            default_d = round(round(float(np.clip(pref_default, min_d, max_d)) / step) * step, 2)
            default_d = float(np.clip(default_d, min_d, max_d))
            return st.slider(
                label,
                min_value=float(min_d),
                max_value=float(max_d),
                value=float(default_d),
                step=float(step),
                key=f"sim_{sim_country}_{col_key}",
            )

        sc_col1, sc_col2 = st.columns(2, gap="large")
        with sc_col1:
            st.markdown("**Workforce Adjustments**")
            d_docs = _safe_delta_slider(
                f"Doctors / 1,000 Adjustment (Base: {baseline_state['doctors_per_1000']:.2f})",
                "doctors_per_1000", baseline_state["doctors_per_1000"], -1.0, 2.0, 0.3, 0.1,
            )
            d_nurses = _safe_delta_slider(
                f"Nurses / 1,000 Adjustment (Base: {baseline_state['nurses_per_1000']:.2f})",
                "nurses_per_1000", baseline_state["nurses_per_1000"], -2.0, 4.0, 1.0, 0.2,
            )
            d_vac = _safe_delta_slider(
                f"Clinical Vacancy Rate Adjustment in pp (Base: {baseline_state['vacancy_rate_pct']:.1f}%)",
                "vacancy_rate_pct", baseline_state["vacancy_rate_pct"], -10.0, 10.0, -3.0, 0.5,
            )
        with sc_col2:
            st.markdown("**Capacity, Wellbeing & Expenditure Adjustments**")
            d_beds = _safe_delta_slider(
                f"Hospital Beds / 1,000 Adjustment (Base: {baseline_state['beds_per_1000']:.2f})",
                "beds_per_1000", baseline_state["beds_per_1000"], -1.5, 2.5, 0.5, 0.1,
            )
            d_burn = _safe_delta_slider(
                f"Staff Burnout Index Adjustment in pts (Base: {baseline_state['burnout_index']:.1f})",
                "burnout_index", baseline_state["burnout_index"], -20.0, 20.0, -6.0, 1.0,
            )
            d_spend = st.slider(
                f"Health Spend / Capita Adjustment in % (Base: ${baseline_state['health_spend_per_capita_usd']:,.0f})",
                min_value=-20, max_value=40, value=10, step=2, key=f"sim_{sim_country}_spend",
            )

        # Area C: Scenario Results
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

        render_section_heading(
            "C. Scenario Results & Model Validation Transparency",
            f"Ridge Regression (α = {RIDGE_ALPHA}) · {sample_m['validation_method']} · n = {sample_m['n_obs']:,} across {sample_m['n_systems']} systems",
            icon="pulse",
        )

        if diag["validity_errors"]:
            st.error("**Physical Input Constraint Triggered:** " + " ".join(diag["validity_errors"]))
        if diag["out_of_range_warnings"]:
            st.error(
                "**Substantial Extrapolation Warning (Outside Observed Training Range):**\n- "
                + "\n- ".join(diag["out_of_range_warnings"])
                + "\n\nScenario outputs beyond the training range are unsupported by observed data."
            )
        elif diag["tail_warnings"]:
            st.warning("**Outer-Tail Notice (5th–95th Percentile Edge):**\n- " + "\n- ".join(diag["tail_warnings"]))
        if diag["output_clamp_warnings"]:
            st.warning("**Bounded Output Notice:** " + " ".join(diag["output_clamp_warnings"]))

        render_kpi_grid(
            [
                (tgt, proj[tgt]["projected"], proj[tgt]["baseline"], "vs 2024 Q4 Base")
                for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]
            ]
        )

        res_c1, res_c2 = st.columns([2, 3], gap="medium")
        with res_c1:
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
                color_discrete_map={"Favourable Shift": COLORS["positive"], "Unfavourable Shift": COLORS["negative"]},
                text_auto=".1f",
                title=f"Relative Shift — {sim_country} (%)",
            )
            fig_sim.add_hline(y=0, line_color=COLORS["neutral"], line_width=1)
            style_fig(fig_sim, height=340)
            st.plotly_chart(fig_sim, width="stretch")

        with res_c2:
            sim_rows = [
                {
                    "Outcome": METRIC_META[tgt]["short"],
                    "2024 Q4 Base": round(proj[tgt]["baseline"], 2),
                    "Scenario Est.": round(proj[tgt]["projected"], 2),
                    "Difference": round(proj[tgt]["delta"], 2),
                    "GroupKFold R²": round(models[tgt]["group_cv_r2"], 3),
                    "GroupKFold RMSE": round(models[tgt]["group_cv_rmse"], 2),
                    "Chrono R²": round(models[tgt]["chrono_r2"], 3),
                    "Training R²": round(models[tgt]["train_r2"], 3),
                }
                for tgt in ["ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "readmission_30d_pct"]
            ]
            st.caption(
                f"Validation compares **5-Fold GroupKFold (by `system_id`)** and **Chronological Holdout ({sample_m['chrono_split_label']})** separately from **Training (in-sample) R²**."
            )
            st.dataframe(pd.DataFrame(sim_rows), width="stretch", hide_index=True)
            st.caption(
                "Negative R² values are preserved unclipped and indicate weak or unreliable linear generalisation (e.g., 30-day readmissions and post-pandemic regime shifts)."
            )

        with st.expander("Inspect Scenario Inputs vs. Observed Training Ranges", icon=":material/fact_check:"):
            inp_rows = []
            for col in ["beds_per_1000", "doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index", "health_spend_per_capita_usd"]:
                rng = feat_ranges.get(col, {})
                sv = diag["scenario_inputs"][col]
                in_rng = rng and (rng["min"] <= sv <= rng["max"])
                inp_rows.append(
                    {
                        "Lever": METRIC_META[col]["short"],
                        "2024 Q4 Base": format_input_val(col, baseline_state[col]),
                        "Scenario Input": format_input_val(col, sv),
                        "Observed Training Range": f"{format_input_val(col, rng['min'])} – {format_input_val(col, rng['max'])}" if rng else "N/A",
                        "Range Status": "Within Observed Range" if in_rng else "EXTRAPOLATION",
                    }
                )
            st.dataframe(pd.DataFrame(inp_rows), width="stretch", hide_index=True)

    # Data Explorer Section
    render_section_heading(
        "Data Explorer & CSV Exports",
        f"Active filters: {len(sel_countries)}/32 countries · {q_start}–{q_end} ({len(sel_phases)} phases) · Latest available: {latest_dataset_quarter}",
        icon="table",
    )

    exp_choice = st.selectbox(
        "Select Dataset View for Preview & Download",
        options=[
            "Curated Performance Data Export (17 selected fields)",
            "Full Merged Performance Dataset Export (all 35 fields)",
            "Annual Q4 Workforce Survey Export (Filtered)",
            "Country Reference Table (32 Countries)",
            "Simulated Health System Regions (212 Synthetic Regions)",
        ],
        key="exp_choice",
    )

    if exp_choice == "Curated Performance Data Export (17 selected fields)":
        view_df = perf_f[
            [
                "year_quarter", "pandemic_phase", "country_name", "who_region", "income_group",
                "healthcare_model", "system_code", "area_type", "population_thousands",
                "strain_index", "beds_per_1000", "icu_occupancy_pct", "ed_4hr_pct",
                "elective_wait_weeks", "excess_mortality_per_100k", "readmission_30d_pct",
                "health_spend_per_capita_usd",
            ]
        ]
        fname = "careflow_curated_performance_export.csv"
        export_note = "17 curated operational & reference fields (filtered by sidebar). Switch to Full Merged Performance Dataset Export for all 35 fields."
    elif exp_choice == "Full Merged Performance Dataset Export (all 35 fields)":
        view_df = perf_f.copy()
        fname = "careflow_full_merged_performance_export.csv"
        export_note = "All 35 merged fields from fact_health_performance joined with health_system, country, date, and project-defined strain_index."
    elif exp_choice == "Annual Q4 Workforce Survey Export (Filtered)":
        view_df = work_f[
            [
                "survey_year", "year_quarter", "country_id", "iso3", "country_name",
                "income_group", "healthcare_model", "system_id", "system_code", "area_type",
                "population_thousands", "doctors_per_1000", "nurses_per_1000",
                "vacancy_rate_pct", "burnout_index", "international_recruit_pct",
            ]
        ]
        fname = "careflow_workforce_q4_export.csv"
        export_note = "Annual Q4 staff survey observations joined with country and simulated health-system identifiers."
    elif exp_choice == "Country Reference Table (32 Countries)":
        view_df = countries_df
        fname = "careflow_countries_32.csv"
        export_note = "Complete 32-country reference table (data/raw/country.csv)."
    else:
        view_df = systems_df[
            ["system_id", "system_code", "system_name", "country_id", "country_name", "who_region", "income_group", "area_type", "population_thousands", "hospitals_count"]
        ]
        fname = "careflow_simulated_regions_212.csv"
        export_note = "Complete 212 simulated regional health-system records (fictional sub-national identifiers)."

    dl_c1, dl_c2 = st.columns([3, 1])
    with dl_c1:
        st.caption(f"{export_note} · Showing **{len(view_df):,} rows × {len(view_df.columns)} columns**.")
    with dl_c2:
        csv_bytes = view_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="Download CSV",
            data=csv_bytes,
            file_name=fname,
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
        )

    st.dataframe(view_df, width="stretch", hide_index=True, height=360)

    with st.expander("View Full Data Dictionary (DATA_DICTIONARY.md)", icon=":material/menu_book:"):
        st.markdown(data["data_dictionary"])
