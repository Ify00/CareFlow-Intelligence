"""Reusable clinical UI components, Lucide SVG icons, CareFlow V2 WCAG-verified palette, and Plotly chart system."""

from __future__ import annotations

import html
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_loader import METRIC_META, format_metric, get_phase_bounds

# ---------------------------------------------------------------------------
# CareFlow V2 — WCAG 2.2 AA Verified High-Contrast Healthcare Palette
# ---------------------------------------------------------------------------
COLORS: Dict[str, str] = {
    "primary": "#153B5B",          # 11.61:1 on #FFFFFF, 10.89:1 on #F5F8FA (AAA)
    "secondary": "#087E83",        # 4.86:1 on #FFFFFF (AA graphical/accent)
    "secondary_text": "#076B70",   # 6.28:1 on #FFFFFF, 5.88:1 on #F5F8FA (AA+)
    "third": "#527FA5",            # Tertiary chart series (non-text >= 3:1)
    "page_bg": "#F5F8FA",
    "card_bg": "#FFFFFF",
    # V2 Darker, High-Readability Typography Tokens (all >= 5.35:1 on both backgrounds)
    "text_primary": "#172B3A",     # 14.55:1 on #FFFFFF, 13.64:1 on #F5F8FA (AAA)
    "text_secondary": "#405568",   # 7.73:1 on #FFFFFF, 7.25:1 on #F5F8FA (AAA)
    "text_supporting": "#526579",  # 6.01:1 on #FFFFFF, 5.63:1 on #F5F8FA (AA+)
    "text_muted": "#5B6875",       # 5.70:1 on #FFFFFF, 5.35:1 on #F5F8FA (AA+)
    "border": "#D4DFE6",
    "gridline": "#E5EDF2",
    "neutral": "#6B7C8C",
    # Semantic graphical colours
    "positive": "#16845B",
    "negative": "#B54745",
    "warning": "#A66A16",
    # WCAG AA text-safe semantic shades (>= 5.76:1 on both #FFFFFF and #F5F8FA)
    "positive_text": "#126E4B",    # 6.25:1 on #FFFFFF, 5.86:1 on #F5F8FA
    "negative_text": "#A33B39",    # 6.48:1 on #FFFFFF, 6.07:1 on #F5F8FA
    "warning_text": "#8A560F",     # 6.14:1 on #FFFFFF, 5.76:1 on #F5F8FA
    # Subtle tinted backgrounds for semantic pills
    "positive_bg": "#EAF6F0",
    "negative_bg": "#FDEFEF",
    "warning_bg": "#FBF4E6",
    "info_bg": "#EDF4F8",
    "teal_bg": "#E9F5F6",
}

# Restrained clinical series palette (consistent across all six modules)
CHART_PALETTE: List[str] = [
    "#153B5B",  # Primary navy
    "#087E83",  # Healthcare teal
    "#527FA5",  # Steel blue
    "#6B7C8C",  # Slate neutral
    "#16845B",  # Clinical emerald
    "#B54745",  # Clinical crimson
    "#A66A16",  # Muted ochre
    "#3B5B78",  # Deep slate blue
    "#2F7C82",  # Muted cyan-teal
    "#526579",  # Cool dark grey
]

CLINICAL_PHASE_SHADING: Dict[str, str] = {
    "Pre-Pandemic": "rgba(107, 124, 140, 0.08)",
    "Acute Pandemic": "rgba(181, 71, 69, 0.09)",
    "Recovery": "rgba(166, 106, 22, 0.09)",
    "Post-Pandemic": "rgba(8, 126, 131, 0.07)",
}

# ---------------------------------------------------------------------------
# Lucide-Style Line Icons (Inline SVG, 1.8px stroke, currentColor)
# ---------------------------------------------------------------------------
_SVG_PATHS: Dict[str, str] = {
    "pulse": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "command": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>',
    "benchmark": '<circle cx="12" cy="12" r="9"/><line x1="3.6" y1="9" x2="20.4" y2="9"/><line x1="3.6" y1="15" x2="20.4" y2="15"/><path d="M12 3a14 14 0 0 1 0 18"/><path d="M12 3a14 14 0 0 0 0 18"/>',
    "operations": '<path d="M12 6v4"/><path d="M14 14h-4"/><path d="M14 18h-4"/><path d="M14 8h-4"/><path d="M18 12h2a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-9a2 2 0 0 1 2-2h2"/><path d="M18 22V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v18"/>',
    "workforce": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "burden": '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
    "simulator": '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/>',
    "info": '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "table": '<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="9" y1="9" x2="9" y2="21"/>',
    "map": '<polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/>',
    "sliders": '<line x1="21" y1="4" x2="14" y2="4"/><line x1="10" y1="4" x2="3" y2="4"/><line x1="21" y1="12" x2="12" y2="12"/><line x1="8" y1="12" x2="3" y2="12"/><line x1="21" y1="20" x2="16" y2="20"/><line x1="12" y1="20" x2="3" y2="20"/><line x1="14" y1="2" x2="14" y2="6"/><line x1="8" y1="10" x2="8" y2="14"/><line x1="16" y1="18" x2="16" y2="22"/>',
}


def lucide_icon(name: str, size: int = 17, color: str = "currentColor") -> str:
    """Return a crisp Lucide-style inline SVG icon."""
    path = _SVG_PATHS.get(name, _SVG_PATHS["info"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.85" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
        f'style="flex-shrink:0;vertical-align:middle;">{path}</svg>'
    )


# ---------------------------------------------------------------------------
# CareFlow V2 Global Design System CSS (High Readability & Contrast)
# ---------------------------------------------------------------------------
DESIGN_SYSTEM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {
        --cf-primary: #153B5B;
        --cf-secondary: #087E83;
        --cf-secondary-text: #076B70;
        --cf-third: #527FA5;
        --cf-page-bg: #F5F8FA;
        --cf-card-bg: #FFFFFF;
        --cf-text: #172B3A;
        --cf-text-secondary: #405568;
        --cf-text-supporting: #526579;
        --cf-text-muted: #5B6875;
        --cf-border: #D4DFE6;
        --cf-pos: #126E4B;
        --cf-neg: #A33B39;
        --cf-warn: #8A560F;
        --cf-radius-card: 10px;
        --cf-radius-input: 8px;
        --cf-shadow-subtle: 0 1px 2px rgba(21, 59, 91, 0.05);
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: var(--cf-text);
        font-size: 15px;
    }

    .stApp {
        background-color: var(--cf-page-bg);
        overflow-x: clip;
    }

    .block-container {
        padding-top: 3.6rem !important;
        padding-bottom: 3rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 1440px;
    }

    /* Readable body copy, captions, labels, and form controls across Streamlit */
    .stMarkdown p, .stMarkdown li {
        font-size: 0.9375rem; /* 15px */
        color: #172B3A;
        line-height: 1.55;
    }
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        font-size: 0.84rem !important; /* ~13.5px */
        color: #405568 !important;
        line-height: 1.48 !important;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label {
        font-size: 0.9rem !important; /* 14.4px */
        font-weight: 500 !important;
        color: #172B3A !important;
    }
    div[data-testid="stExpander"] summary p {
        font-size: 0.9375rem !important; /* 15px */
        font-weight: 600 !important;
        color: #172B3A !important;
    }
    div[role="radiogroup"] label p {
        font-size: 0.9rem !important; /* 14.4px */
        color: #172B3A !important;
    }

    /* Accessible visible keyboard focus indicators (WCAG 2.2 AA) */
    button:focus-visible,
    a:focus-visible,
    input:focus-visible,
    select:focus-visible,
    [role="tab"]:focus-visible,
    [tabindex]:focus-visible {
        outline: 2px solid #153B5B !important;
        outline-offset: 2px !important;
    }

    /* Sidebar polish, 15px navigation buttons, 44px touch targets & compact chip scroll */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid var(--cf-border);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1rem !important;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    section[data-testid="stSidebar"] [data-baseweb="select"] > div {
        border-radius: var(--cf-radius-input);
        border-color: var(--cf-border);
        max-height: 118px;
        overflow-y: auto;
        font-size: 0.9rem;
        color: #172B3A;
    }
    section[data-testid="stSidebar"] button {
        min-height: 44px;
        border-radius: var(--cf-radius-input);
        font-size: 0.9375rem !important; /* 15px */
        font-weight: 500;
        transition: background-color 120ms ease, border-color 120ms ease;
    }
    section[data-testid="stSidebar"] button p {
        font-size: 0.9375rem !important; /* 15px */
    }
    section[data-testid="stSidebar"] button[kind="secondary"] {
        color: #172B3A !important;
        border-color: #D4DFE6 !important;
    }
    section[data-testid="stSidebar"] button[kind="secondary"] p {
        color: #172B3A !important;
    }

    /* Sidebar Brand Wordmark */
    .cf-brand {
        display: flex;
        align-items: center;
        gap: 0.7rem;
        padding: 0.25rem 0 0.85rem 0;
        border-bottom: 1px solid var(--cf-border);
        margin-bottom: 0.8rem;
    }
    .cf-brand-mark {
        width: 36px;
        height: 36px;
        border-radius: 8px;
        background: #153B5B;
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .cf-brand-title {
        font-size: 1.0625rem; /* 17px */
        font-weight: 700;
        color: #153B5B;
        line-height: 1.2;
        letter-spacing: -0.01em;
    }
    .cf-brand-sub {
        font-size: 0.8125rem; /* 13px */
        color: #405568;
        line-height: 1.3;
    }
    .cf-nav-label {
        font-size: 0.8125rem; /* 13px */
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #405568;
        margin: 0.85rem 0 0.45rem 0;
    }
    .cf-filter-summary {
        background: #F5F8FA;
        border: 1px solid #D4DFE6;
        border-radius: 8px;
        padding: 0.75rem 0.85rem;
        font-size: 0.84rem; /* ~13.5px */
        color: #172B3A;
        line-height: 1.5;
        margin-top: 0.6rem;
    }

    /* Clean Light Clinical Page Header */
    .cf-page-header {
        background: #FFFFFF;
        border: 1px solid var(--cf-border);
        border-radius: var(--cf-radius-card);
        padding: 1.35rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: var(--cf-shadow-subtle);
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 1.25rem;
        flex-wrap: wrap;
    }
    .cf-page-title-wrap {
        flex: 1 1 380px;
        min-width: 0;
    }
    .cf-page-kicker {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        font-size: 0.8125rem; /* 13px */
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #076B70;
        margin-bottom: 0.3rem;
    }
    .cf-page-title {
        margin: 0 !important;
        padding: 0 !important;
        font-size: 1.8125rem !important; /* 29px */
        font-weight: 600 !important;
        color: #153B5B !important;
        line-height: 1.2 !important;
        letter-spacing: -0.02em;
    }
    .cf-page-subtitle {
        margin: 0.4rem 0 0 0 !important;
        font-size: 0.96875rem !important; /* 15.5px */
        font-weight: 400;
        color: #405568 !important;
        line-height: 1.5;
    }
    .cf-meta-stack {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        align-items: center;
        justify-content: flex-end;
    }
    .cf-meta-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: #F5F8FA;
        border: 1px solid #D4DFE6;
        border-radius: 8px;
        padding: 0.4rem 0.7rem;
        font-size: 0.8125rem; /* 13px */
        color: #405568;
        white-space: nowrap;
    }
    .cf-meta-chip strong {
        color: #172B3A;
        font-weight: 600;
    }
    .cf-meta-chip-teal {
        background: #E9F5F6;
        border-color: #B8DCDE;
        color: #153B5B;
    }

    /* Subtle Informational Notices (High-Contrast V2 Text) */
    .cf-notice-row {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
        gap: 0.8rem;
        margin-bottom: 1.25rem;
    }
    .cf-notice {
        background: #FFFFFF;
        border: 1px solid #D4DFE6;
        border-radius: 10px;
        padding: 0.85rem 1.05rem;
        display: flex;
        align-items: flex-start;
        gap: 0.7rem;
        font-size: 0.90625rem; /* 14.5px */
        color: #172B3A;
        line-height: 1.52;
    }
    .cf-notice-muted {
        background: #FAFCFD;
    }
    .cf-notice-title {
        font-weight: 600;
        color: #153B5B;
        margin-right: 0.3rem;
    }
    .cf-notice-body {
        color: #405568;
    }

    /* Section Headings (20px, weight 600, crisp hierarchy) */
    .cf-section-head {
        margin: 1.6rem 0 0.85rem 0;
        padding-bottom: 0.55rem;
        border-bottom: 1px solid #D4DFE6;
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 0.75rem;
        flex-wrap: wrap;
    }
    .cf-section-title {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 1.25rem !important; /* 20px */
        font-weight: 600 !important;
        color: #153B5B !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.3 !important;
    }
    .cf-section-sub {
        font-size: 0.875rem !important; /* 14px */
        color: #405568 !important;
        margin: 0 !important;
    }

    /* KPI Card Grid (30px values, 14px crisp labels, accessible pills) */
    .cf-kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
        gap: 0.9rem;
        margin-bottom: 1.05rem;
    }
    .cf-kpi-card {
        background: #FFFFFF;
        border: 1px solid #D4DFE6;
        border-radius: 10px;
        padding: 1.05rem 1.15rem;
        box-shadow: var(--cf-shadow-subtle);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 136px;
    }
    .cf-kpi-label {
        font-size: 0.875rem; /* 14px */
        font-weight: 600;
        color: #405568;
        margin-bottom: 0.4rem;
        line-height: 1.3;
    }
    .cf-kpi-val-row {
        display: flex;
        align-items: baseline;
        gap: 0.35rem;
        flex-wrap: wrap;
    }
    .cf-kpi-val {
        font-size: 1.875rem; /* 30px */
        font-weight: 600;
        color: #153B5B;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }
    .cf-kpi-unit {
        font-size: 0.84rem; /* ~13.5px */
        font-weight: 500;
        color: #526579;
    }
    .cf-kpi-footer {
        margin-top: 0.65rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
        flex-wrap: wrap;
        font-size: 0.8125rem; /* 13px */
    }
    .cf-delta-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        padding: 0.18rem 0.5rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.8125rem; /* 13px */
        white-space: nowrap;
    }
    .cf-pill-pos { background: #EAF6F0; color: #126E4B; }
    .cf-pill-neg { background: #FDEFEF; color: #A33B39; }
    .cf-pill-neu { background: #EDF2F6; color: #172B3A; }
    .cf-pill-warn { background: #FBF4E6; color: #8A560F; }
    .cf-kpi-base {
        color: #526579;
        font-size: 0.8125rem; /* 13px */
    }

    /* Insight Cards (17px Card Heading, 14.5px Readable Body) */
    .cf-insight-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 0.9rem;
        margin-bottom: 1.05rem;
    }
    .cf-insight-card {
        background: #FFFFFF;
        border: 1px solid #D4DFE6;
        border-radius: 10px;
        padding: 1rem 1.15rem;
        box-shadow: var(--cf-shadow-subtle);
        display: flex;
        flex-direction: column;
        gap: 0.4rem;
    }
    .cf-insight-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
    }
    .cf-insight-heading {
        font-size: 0.8125rem; /* 13px */
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #405568;
    }
    .cf-insight-finding {
        font-size: 1.0625rem; /* 17px */
        font-weight: 600;
        color: #153B5B;
        line-height: 1.3;
    }
    .cf-insight-detail {
        font-size: 0.90625rem; /* 14.5px */
        color: #405568;
        line-height: 1.48;
    }

    /* Compact Comparison Strip */
    .cf-comp-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 0.8rem;
        margin: 0.8rem 0 1.05rem 0;
    }
    .cf-comp-card {
        background: #FFFFFF;
        border: 1px solid #D4DFE6;
        border-radius: 10px;
        padding: 0.85rem 1rem;
    }
    .cf-comp-label {
        font-size: 0.84rem; /* ~13.5px */
        color: #405568;
        font-weight: 600;
    }
    .cf-comp-val {
        font-size: 1.3125rem; /* 21px */
        font-weight: 600;
        color: #153B5B;
        margin-top: 0.2rem;
        font-variant-numeric: tabular-nums;
    }
    .cf-comp-sub {
        font-size: 0.8125rem; /* 13px */
        color: #526579;
        margin-top: 0.2rem;
        line-height: 1.4;
    }

    /* Clean Inputs, Expanders, Buttons & Tables */
    [data-baseweb="select"] > div,
    .stTextInput input,
    .stNumberInput input {
        border-radius: var(--cf-radius-input) !important;
        border-color: var(--cf-border) !important;
        color: #172B3A !important;
        font-size: 0.9375rem !important;
    }
    .stDownloadButton button,
    .stButton button {
        min-height: 42px;
        border-radius: var(--cf-radius-input);
        font-size: 0.9375rem;
    }
    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #D4DFE6;
        border-radius: 10px;
        margin-bottom: 0.65rem;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #D4DFE6;
        border-radius: 10px;
        overflow: hidden;
    }

    /* Responsive Breakpoints (1366/1440/1920 desktop, 1024/768 tablet, 390/360 mobile) */
    @media (max-width: 1024px) {
        .block-container {
            padding-left: 1.25rem;
            padding-right: 1.25rem;
        }
        .cf-page-title {
            font-size: 1.625rem !important; /* 26px */
        }
    }
    @media (max-width: 768px) {
        .block-container {
            padding-top: 3.85rem !important;
            padding-left: 0.9rem;
            padding-right: 0.9rem;
        }
        .cf-page-header {
            padding: 1.05rem 1.1rem;
        }
        .cf-page-title {
            font-size: 1.5rem !important; /* 24px */
        }
        .cf-meta-stack {
            justify-content: flex-start;
        }
        .cf-kpi-grid {
            grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
            gap: 0.65rem;
        }
        .cf-kpi-val {
            font-size: 1.65rem;
        }
    }
    @media (max-width: 480px) {
        .block-container {
            padding-left: 0.65rem;
            padding-right: 0.65rem;
        }
        .cf-kpi-grid,
        .cf-insight-grid,
        .cf-notice-row,
        .cf-comp-grid {
            grid-template-columns: 1fr;
        }
        .cf-meta-chip {
            white-space: normal;
        }
    }
</style>
"""


def inject_design_system() -> None:
    """Inject the CareFlow V2 clinical design system stylesheet."""
    st.markdown(DESIGN_SYSTEM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Reusable Structural Components
# ---------------------------------------------------------------------------
def render_sidebar_brand(latest_quarter: str) -> None:
    st.markdown(
        f"""
        <div class="cf-brand">
            <div class="cf-brand-mark">{lucide_icon("pulse", size=19, color="#FFFFFF")}</div>
            <div>
                <div class="cf-brand-title">CareFlow Intelligence</div>
                <div class="cf-brand-sub">32-Country Analytics · Through {html.escape(latest_quarter)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(
    kicker: str,
    title: str,
    subtitle: str,
    meta_items: Sequence[Tuple[str, str, bool]],
    icon: str = "command",
) -> None:
    """Render a clean, compact, light clinical page header with right-aligned metadata."""
    chips_html = "".join(
        f'<span class="cf-meta-chip {"cf-meta-chip-teal" if hl else ""}">'
        f'{html.escape(lbl)}: <strong>{html.escape(val)}</strong></span>'
        for lbl, val, hl in meta_items
    )
    st.markdown(
        f"""
        <div class="cf-page-header" role="banner">
            <div class="cf-page-title-wrap">
                <div class="cf-page-kicker">{lucide_icon(icon, size=15, color="#076B70")} {html.escape(kicker)}</div>
                <h1 class="cf-page-title">{html.escape(title)}</h1>
                <p class="cf-page-subtitle">{html.escape(subtitle)}</p>
            </div>
            <div class="cf-meta-stack">{chips_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_notice_row(notices: Sequence[Tuple[str, str, str]]) -> None:
    """Render 1 or 2 readable neutral informational notices side by side."""
    items = "".join(
        f'<div class="cf-notice cf-notice-muted" role="note">'
        f'{lucide_icon(ico, size=17, color="#153B5B")}'
        f'<div><span class="cf-notice-title">{html.escape(title)}</span>'
        f'<span class="cf-notice-body">{html.escape(body)}</span></div>'
        f'</div>'
        for ico, title, body in notices
    )
    st.markdown(f'<div class="cf-notice-row">{items}</div>', unsafe_allow_html=True)


def render_section_heading(title: str, subtitle: str = "", icon: str = "") -> None:
    """Render a clean 20px section heading with subtle divider."""
    ico_html = f'{lucide_icon(icon, size=18, color="#076B70")} ' if icon else ""
    sub_html = f'<p class="cf-section-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="cf-section-head">
            <h2 class="cf-section-title">{ico_html}{html.escape(title)}</h2>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _kpi_card_html(
    metric_key: str,
    current_val: float,
    baseline_val: float | None = None,
    baseline_label: str = "vs Pre-Pandemic",
    context_note: str = "",
) -> str:
    meta = METRIC_META[metric_key]
    val_str = format_metric(metric_key, current_val)
    unit_hint = ""
    if metric_key in ("beds_per_1000", "doctors_per_1000", "nurses_per_1000"):
        unit_hint = "/ 1,000"
    elif metric_key in ("excess_mortality_per_100k", "cancer_incidence_per_100k"):
        unit_hint = "/ 100k"
    elif metric_key in ("burnout_index", "strain_index"):
        unit_hint = "/ 100"

    footer_html = ""
    if baseline_val is not None and not np.isnan(baseline_val) and not np.isnan(current_val):
        diff = current_val - baseline_val
        higher_better = meta["higher_is_better"]
        arrow = "▲" if diff > 1e-6 else ("▼" if diff < -1e-6 else "•")
        if abs(diff) < 1e-6 or higher_better is None:
            pill_cls = "cf-pill-neu"
            status_sr = "Change"
        elif (diff > 0 and higher_better) or (diff < 0 and not higher_better):
            pill_cls = "cf-pill-pos"
            status_sr = "Favourable"
        else:
            pill_cls = "cf-pill-neg"
            status_sr = "Unfavourable"

        sign = "+" if diff > 0 else ""
        if metric_key == "health_spend_per_capita_usd":
            diff_str = f"{sign}${diff:,.0f}"
        elif meta["unit"] == "%":
            diff_str = f"{sign}{diff:.1f} pp"
        elif metric_key in ("beds_per_1000", "mortality_per_1000", "doctors_per_1000", "nurses_per_1000"):
            diff_str = f"{sign}{diff:.2f}"
        else:
            diff_str = f"{sign}{diff:.1f}"

        footer_html = (
            f'<div class="cf-kpi-footer">'
            f'<span class="cf-delta-pill {pill_cls}" title="{status_sr}">{arrow} {html.escape(diff_str)}</span>'
            f'<span class="cf-kpi-base">{html.escape(baseline_label)}</span>'
            f'</div>'
        )
    elif context_note:
        footer_html = f'<div class="cf-kpi-footer"><span class="cf-kpi-base">{html.escape(context_note)}</span></div>'

    unit_span = f'<span class="cf-kpi-unit">{html.escape(unit_hint)}</span>' if unit_hint else ""
    return (
        f'<div class="cf-kpi-card">'
        f'<div>'
        f'<div class="cf-kpi-label">{html.escape(meta["short"])}</div>'
        f'<div class="cf-kpi-val-row"><span class="cf-kpi-val">{html.escape(val_str)}</span>{unit_span}</div>'
        f'</div>'
        f'{footer_html}'
        f'</div>'
    )


def render_kpi_grid(cards: Sequence[Tuple]) -> None:
    """Render an equal-height responsive KPI grid."""
    parts = [
        _kpi_card_html(c[0], c[1], c[2], c[3], c[4]) if len(c) == 5 else _kpi_card_html(c[0], c[1], c[2], c[3])
        for c in cards
    ]
    st.markdown(f'<div class="cf-kpi-grid">{"".join(parts)}</div>', unsafe_allow_html=True)


def render_insight_grid(insights: Sequence[Dict[str, str]]) -> None:
    """Render clean white insight cards with accessible semantic status pills."""
    tone_map = {
        "alert": ("cf-pill-neg", "Elevated"),
        "positive": ("cf-pill-pos", "Lower Strain"),
        "warn": ("cf-pill-warn", "Shift"),
        "info": ("cf-pill-neu", "Survey"),
    }
    cards = []
    for ins in insights:
        pill_cls, pill_txt = tone_map.get(ins.get("tone", "info"), ("cf-pill-neu", "Note"))
        cards.append(
            f'<div class="cf-insight-card">'
            f'<div class="cf-insight-top">'
            f'<span class="cf-insight-heading">{html.escape(ins["badge"])}</span>'
            f'<span class="cf-delta-pill {pill_cls}">{pill_txt}</span>'
            f'</div>'
            f'<div class="cf-insight-finding">{html.escape(ins["title"])}</div>'
            f'<div class="cf-insight-detail">{html.escape(ins["detail"])}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="cf-insight-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_comparison_strip(items: Sequence[Tuple[str, str, str]]) -> None:
    """Render compact comparison cards: (label, value, subtext)."""
    cards = "".join(
        f'<div class="cf-comp-card">'
        f'<div class="cf-comp-label">{html.escape(lbl)}</div>'
        f'<div class="cf-comp-val">{html.escape(val)}</div>'
        f'<div class="cf-comp-sub">{html.escape(sub)}</div>'
        f'</div>'
        for lbl, val, sub in items
    )
    st.markdown(f'<div class="cf-comp-grid">{cards}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# CareFlow V2 Clinical Plotly Chart Design System (13–14px Readable Labels)
# ---------------------------------------------------------------------------
def style_fig(fig: go.Figure, height: int = 440, show_legend: bool = True) -> go.Figure:
    """Apply consistent CareFlow V2 styling, dark high-contrast labels (13–14px), and clean bottom legends."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=52, r=28, t=58, b=114 if show_legend else 58),
        font=dict(
            family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
            size=13,
            color=COLORS["text_primary"],
        ),
        title=dict(
            x=0.01,
            xanchor="left",
            y=0.96,
            yanchor="top",
            font=dict(size=15, color=COLORS["primary"]),
        ),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.27,
            xanchor="left",
            x=0.0,
            title_text="",
            font=dict(size=13, color=COLORS["text_primary"]),
            bgcolor="rgba(255,255,255,0)",
        ),
        hoverlabel=dict(
            bgcolor=COLORS["primary"],
            bordercolor=COLORS["primary"],
            font_color="#FFFFFF",
            font_size=13,
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        showline=True,
        linecolor=COLORS["border"],
        tickfont=dict(size=13, color=COLORS["text_secondary"]),
        title_font=dict(size=13.5, color=COLORS["text_primary"]),
        zeroline=False,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLORS["gridline"],
        gridwidth=1,
        showline=False,
        tickfont=dict(size=13, color=COLORS["text_secondary"]),
        title_font=dict(size=13.5, color=COLORS["text_primary"]),
        zeroline=True,
        zerolinecolor=COLORS["border"],
    )
    return fig


def add_phase_shading(
    fig: go.Figure,
    dates_df: pd.DataFrame,
    show_labels: bool = True,
) -> go.Figure:
    """Add subtle vertical phase bands on year_quarter axes."""
    short_labels = {
        "Pre-Pandemic": "Pre",
        "Acute Pandemic": "Acute",
        "Recovery": "Rec.",
        "Post-Pandemic": "Post",
    }
    bounds = get_phase_bounds(dates_df)
    for phase, x0, x1 in bounds:
        kwargs = dict(
            x0=x0,
            x1=x1,
            fillcolor=CLINICAL_PHASE_SHADING.get(phase, "rgba(107,124,140,0.08)"),
            opacity=1.0,
            layer="below",
            line_width=0,
        )
        if show_labels:
            kwargs.update(
                annotation_text=short_labels.get(phase, phase),
                annotation_position="top left",
                annotation_font_size=11,
                annotation_font_color=COLORS["text_secondary"],
            )
        fig.add_vrect(**kwargs)
    return fig
