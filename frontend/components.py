"""Centralized design system, locally bundled fonts, and shared UI components."""

from __future__ import annotations

import base64
import html
from typing import Sequence

import streamlit as st

from frontend.config import (
    APP_SHORT_TITLE,
    APP_SUBTITLE,
    CPCB_SCALE,
    EDUCATIONAL_DISCLAIMER,
    HERO_IMAGE_PATH,
    HISTORICAL_DISCLAIMER,
    IBM_PLEX_MONO_400_PATH,
    IBM_PLEX_MONO_500_PATH,
    IBM_PLEX_SANS_400_PATH,
    IBM_PLEX_SANS_500_PATH,
    IBM_PLEX_SANS_600_PATH,
    get_theme_tokens,
)


@st.cache_data(show_spinner=False)
def _load_base64(path_str: str) -> str:
    """Read a local binary asset and return its base64 string (cached)."""
    with open(path_str, "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")


def _font_face_css() -> str:
    """Build offline @font-face declarations for locally bundled IBM Plex Sans & Mono."""
    rules: list[str] = []
    font_specs = [
        ("IBM Plex Sans", 400, IBM_PLEX_SANS_400_PATH),
        ("IBM Plex Sans", 500, IBM_PLEX_SANS_500_PATH),
        ("IBM Plex Sans", 600, IBM_PLEX_SANS_600_PATH),
        ("IBM Plex Mono", 400, IBM_PLEX_MONO_400_PATH),
        ("IBM Plex Mono", 500, IBM_PLEX_MONO_500_PATH),
    ]
    for family, weight, path in font_specs:
        if path.exists():
            b64 = _load_base64(str(path))
            rules.append(
                "@font-face {"
                f" font-family: '{family}';"
                " font-style: normal;"
                f" font-weight: {weight};"
                " font-display: swap;"
                f" src: url('data:font/woff2;base64,{b64}') format('woff2');"
                "}"
            )
    return "\n".join(rules)


def _hero_image_css() -> str:
    """Return local atmospheric backdrop image CSS (without scrim)."""
    if HERO_IMAGE_PATH.exists():
        b64 = _load_base64(str(HERO_IMAGE_PATH))
        return (
            f"background-image: url('data:image/jpeg;base64,{b64}');"
            " background-size: cover;"
            " background-position: center 65%;"
        )
    return "background: transparent;"


def inject_global_styles(theme_mode: str = "dark") -> None:
    """Inject bundled fonts and a cohesive dual-theme CSS system (8px rhythm)."""
    t = get_theme_tokens(theme_mode)
    font_css = _font_face_css()

    st.markdown(
        f"""
        <style>
        {font_css}

        :root {{
            color-scheme: {theme_mode};
            --aq-bg: {t["bg"]};
            --aq-surface: {t["surface"]};
            --aq-surface-alt: {t["surface_alt"]};
            --aq-sidebar: {t["sidebar_bg"]};
            --aq-text: {t["text"]};
            --aq-text-2: {t["text_secondary"]};
            --aq-muted: {t["text_muted"]};
            --aq-border: {t["border"]};
            --aq-border-subtle: {t["border_subtle"]};
            --aq-accent: {t["accent"]};
            --aq-accent-hover: {t["accent_hover"]};
            --aq-accent-soft: {t["accent_soft"]};
            --aq-accent-border: {t["accent_border"]};
            --aq-accent-on: {t["accent_on"]};
            --aq-danger-bg: {t["danger_bg"]};
            --aq-danger-border: {t["danger_border"]};
            --aq-danger-text: {t["danger_text"]};
            --aq-warning-bg: {t["warning_bg"]};
            --aq-warning-border: {t["warning_border"]};
            --aq-warning-text: {t["warning_text"]};
            --aq-info-bg: {t["info_bg"]};
            --aq-info-border: {t["info_border"]};
            --aq-info-text: {t["info_text"]};
            --aq-nav-active: {t["nav_active_bg"]};
            --aq-nav-hover: {t["nav_hover_bg"]};
            --aq-row-hover: {t["row_hover_bg"]};
        }}

        /* -----------------------------------------------------------
           App Canvas & Typography
           ----------------------------------------------------------- */
        [data-testid="stAppViewContainer"],
        .stApp {{
            background-color: var(--aq-bg) !important;
            color: var(--aq-text) !important;
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        }}
        [data-testid="stHeader"] {{
            background-color: {t["bg"]}cc !important;
            backdrop-filter: blur(8px) !important;
            -webkit-backdrop-filter: blur(8px) !important;
        }}
        .block-container {{
            padding: 24px 32px 48px 32px !important;
            max-width: 1160px !important;
        }}

        html, body, p, li, label, div,
        span:not([data-testid="stIconMaterial"]):not([class*="material"]) {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        span[data-testid="stIconMaterial"] {{
            font-family: 'Material Symbols Rounded' !important;
            font-variation-settings: 'FILL' 0, 'wght' 350, 'GRAD' 0, 'opsz' 20;
        }}
        h1, h2, h3, h4 {{
            font-family: 'IBM Plex Sans', -apple-system, sans-serif !important;
            color: var(--aq-text) !important;
            font-weight: 600 !important;
            letter-spacing: -0.02em;
        }}
        p, li {{
            color: var(--aq-text-2);
            font-size: 14px;
            line-height: 1.6;
        }}
        [data-testid="stMarkdownContainer"] strong {{
            color: var(--aq-text);
            font-weight: 600;
        }}
        [data-testid="stMarkdownContainer"] code {{
            background-color: var(--aq-surface-alt);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 5px;
            padding: 1px 5px;
            color: var(--aq-accent);
            font-size: 12.5px;
        }}
        [data-testid="stMarkdownContainer"] a {{
            color: var(--aq-accent);
            text-decoration: none;
        }}
        [data-testid="stMarkdownContainer"] a:hover {{
            text-decoration: underline;
        }}
        [data-testid="stCaptionContainer"] p {{
            color: var(--aq-muted) !important;
            font-size: 12px !important;
            line-height: 1.5 !important;
        }}
        hr {{
            border-color: var(--aq-border-subtle) !important;
            margin: 16px 0 !important;
        }}

        /* -----------------------------------------------------------
           Native Streamlit Sidebar Navigation (100% left-aligned)
           Uses st.navigation + st.Page (<a data-testid="stSidebarNavLink">)
           instead of centered button wrappers.
           ----------------------------------------------------------- */
        section[data-testid="stSidebar"] {{
            background-color: var(--aq-sidebar) !important;
            border-right: 1px solid var(--aq-border-subtle) !important;
        }}
        /* Scrollbars — dual-theme parity */
        * {{
            scrollbar-width: thin;
            scrollbar-color: var(--aq-border) transparent;
        }}
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        ::-webkit-scrollbar-thumb {{
            background-color: var(--aq-border);
            border-radius: 999px;
            border: 2px solid transparent;
            background-clip: content-box;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background-color: var(--aq-muted);
        }}

        /* Keyboard accessibility & reduced motion */
        a:focus-visible,
        button:focus-visible,
        summary:focus-visible,
        input:focus-visible,
        [role="tab"]:focus-visible,
        [data-baseweb="select"]:focus-within {{
            outline: 2px solid var(--aq-accent) !important;
            outline-offset: 2px !important;
        }}
        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                transition: none !important;
                animation: none !important;
                scroll-behavior: auto !important;
            }}
        }}

        /* Plotly hover-only modebar restraint */
        .modebar {{
            background: transparent !important;
        }}
        .modebar-btn path {{
            fill: var(--aq-muted) !important;
        }}
        .modebar-btn:hover path {{
            fill: var(--aq-text) !important;
        }}

        /* Dark-mode framing for white-background static PNG diagnostics */
        .aq-diag-frame {{
            background-color: var(--aq-surface);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 8px;
            padding: 10px;
            margin-bottom: 12px;
        }}
        .aq-diag-frame-dark img {{
            filter: invert(0.89) hue-rotate(180deg) brightness(0.96);
            border-radius: 4px;
        }}

        section[data-testid="stSidebar"] [data-testid="stLogo"] {{
            max-width: 210px;
            height: 40px;
        }}
        [data-testid="stSidebarNav"] {{
            padding-top: 8px !important;
        }}
        [data-testid="stSidebarNavItems"] {{
            padding: 4px 12px 8px 12px !important;
            gap: 2px;
        }}
        [data-testid="stSidebarNavLink"] {{
            display: flex !important;
            flex-direction: row !important;
            align-items: center !important;
            justify-content: flex-start !important;
            gap: 10px !important;
            min-height: 40px !important;
            padding: 8px 12px !important;
            border-radius: 8px !important;
            text-decoration: none !important;
            color: var(--aq-text-2) !important;
            background-color: transparent !important;
            transition: background-color 120ms ease, color 120ms ease;
        }}
        [data-testid="stSidebarNavLink"]:hover {{
            background-color: var(--aq-nav-hover) !important;
            color: var(--aq-text) !important;
        }}
        [data-testid="stSidebarNavLink"][aria-current="page"] {{
            background-color: var(--aq-nav-active) !important;
            color: var(--aq-text) !important;
        }}
        [data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] {{
            width: 20px !important;
            min-width: 20px !important;
            font-size: 18px !important;
            line-height: 1 !important;
            text-align: center !important;
            flex-shrink: 0 !important;
            color: var(--aq-muted) !important;
        }}
        [data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] {{
            color: var(--aq-accent) !important;
        }}
        [data-testid="stSidebarNavLink"] span:not([data-testid="stIconMaterial"]) {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            font-size: 14px !important;
            font-weight: 500 !important;
            line-height: 1.35 !important;
            color: inherit !important;
            white-space: nowrap !important;
            overflow: hidden;
            text-overflow: ellipsis;
            text-align: left !important;
        }}
        [data-testid="stSidebarNavSeparator"] {{
            border-color: var(--aq-border-subtle) !important;
            margin: 4px 12px 8px 12px !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            padding: 12px 20px 24px 20px !important;
            border-top: 1px solid var(--aq-border-subtle);
            margin-top: 8px;
        }}
        section[data-testid="stSidebar"] [data-testid="stCheckbox"] label,
        section[data-testid="stSidebar"] [data-testid="stToggle"] label {{
            font-size: 13.5px !important;
            color: var(--aq-text-2) !important;
            display: flex;
            align-items: center;
        }}
        section[data-testid="stSidebar"] [data-testid="stToggle"] p {{
            font-size: 13.5px !important;
            color: var(--aq-text-2) !important;
            margin: 0 !important;
        }}
        .aq-sidebar-note {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            font-size: 12px;
            line-height: 1.4;
            color: var(--aq-muted);
            padding: 12px 0 0 0;
            margin: 0;
        }}

        /* Sidebar collapse control contrast */
        [data-testid="stSidebarCollapseButton"] button,
        [data-testid="stExpandSidebarButton"] button {{
            color: var(--aq-text) !important;
            opacity: 0.78 !important;
        }}
        [data-testid="stSidebarCollapseButton"] button:hover,
        [data-testid="stExpandSidebarButton"] button:hover {{
            opacity: 1 !important;
            background-color: var(--aq-nav-hover) !important;
        }}

        /* -----------------------------------------------------------
           Native Controls — Cohesive Dual-Theme Styling
           (Explicit overrides prevent Streamlit dark-base bleed in Light mode)
           ----------------------------------------------------------- */
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label {{
            font-size: 12.5px !important;
            font-weight: 500 !important;
            color: var(--aq-text-2) !important;
            margin-bottom: 4px !important;
        }}
        [data-testid="stSelectbox"] > div,
        [data-testid="stMultiSelect"] > div {{
            background-color: transparent !important;
        }}
        [data-testid="stSelectbox"] [data-baseweb="select"],
        [data-testid="stMultiSelect"] [data-baseweb="select"],
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] div[data-baseweb="select"] > div,
        [data-testid="stSelectbox"] [role="combobox"],
        [data-testid="stMultiSelect"] [role="combobox"],
        [data-testid="stSelectbox"] div[class*="control"],
        [data-testid="stMultiSelect"] div[class*="control"] {{
            background-color: var(--aq-surface) !important;
            border-color: var(--aq-border) !important;
            color: var(--aq-text) !important;
        }}
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
            border: 1px solid var(--aq-border) !important;
            border-radius: 8px !important;
            min-height: 40px !important;
        }}
        [data-testid="stSelectbox"] div[data-baseweb="select"] span,
        [data-testid="stSelectbox"] div[data-baseweb="select"] div,
        [data-testid="stSelectbox"] div[data-baseweb="select"] input,
        [data-testid="stSelectbox"] input,
        [data-testid="stMultiSelect"] div[data-baseweb="select"] input,
        [data-testid="stMultiSelect"] input {{
            color: var(--aq-text) !important;
            -webkit-text-fill-color: var(--aq-text) !important;
            background-color: transparent !important;
            font-size: 13.5px !important;
        }}
        [data-testid="stSelectbox"] > div > div,
        [data-testid="stSelectbox"] > div > div > div,
        [data-testid="stSelectbox"] button,
        [data-testid="stSelectbox"] button[aria-haspopup="listbox"],
        [data-testid="stMultiSelect"] > div > div,
        [data-testid="stMultiSelect"] > div > div > div,
        [data-testid="stMultiSelect"] button,
        [data-testid="stDateInput"] > div > div,
        [data-testid="stDateInput"] > div > div > div,
        [data-testid="stDateInput"] [data-testid="stDateInputField"] {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
            border-color: var(--aq-border) !important;
            color-scheme: {theme_mode} !important;
        }}
        [data-testid="stSelectbox"] button svg,
        [data-testid="stSelectbox"] button[aria-haspopup="listbox"] svg,
        [data-testid="stMultiSelect"] button svg {{
            fill: var(--aq-text-2) !important;
            color: var(--aq-text-2) !important;
        }}
        [data-testid="stSelectbox"] > div > div > div {{
            border-radius: 8px !important;
        }}
        [data-testid="stSelectbox"] svg,
        [data-testid="stMultiSelect"] svg {{
            fill: var(--aq-text-2) !important;
            color: var(--aq-text-2) !important;
        }}
        [data-testid="stMultiSelect"] span[data-baseweb="tag"] {{
            background-color: var(--aq-accent-soft) !important;
            border: 1px solid var(--aq-accent-border) !important;
            color: var(--aq-text) !important;
        }}
        [data-testid="stMultiSelect"] span[data-baseweb="tag"] span {{
            color: var(--aq-text) !important;
        }}
        /* Dropdown menus, popovers, calendars (BaseWeb portals) */
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        [data-testid="stPopoverBody"] {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
            border: 1px solid var(--aq-border) !important;
            border-radius: 8px !important;
        }}
        [data-testid="stPopoverBody"] p,
        [data-testid="stPopoverBody"] label,
        [data-testid="stPopoverBody"] span {{
            color: var(--aq-text-2) !important;
        }}
        [data-baseweb="menu"],
        [role="listbox"] {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
        }}
        [role="option"] {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
        }}
        [role="option"]:hover,
        [role="option"][aria-selected="true"] {{
            background-color: var(--aq-accent-soft) !important;
            color: var(--aq-text) !important;
        }}
        [data-baseweb="calendar"],
        [data-baseweb="calendar"] div,
        [data-baseweb="calendar"] button {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
        }}
        [data-baseweb="calendar"] button:hover {{
            background-color: var(--aq-surface-alt) !important;
        }}
        /* Popover trigger buttons (Filters / Dates) */
        [data-testid="stPopover"] button,
        [data-testid="stPopover"] > div > button {{
            background-color: var(--aq-surface) !important;
            border: 1px solid var(--aq-border) !important;
            border-radius: 8px !important;
            color: var(--aq-text) !important;
            font-size: 13.5px !important;
            font-weight: 500 !important;
            min-height: 40px !important;
        }}
        [data-testid="stPopover"] button:hover {{
            background-color: var(--aq-surface-alt) !important;
            border-color: var(--aq-accent-border) !important;
        }}
        [data-testid="stPopover"] button p,
        [data-testid="stPopover"] button span,
        [data-testid="stPopover"] button svg {{
            color: var(--aq-text) !important;
            fill: var(--aq-text-2) !important;
        }}
        [data-testid="stDateInput"] div[data-baseweb="input"],
        [data-testid="stDateInput"] div[data-baseweb="base-input"],
        [data-testid="stDateInput"] div:has(> input) {{
            background-color: var(--aq-surface) !important;
            border-color: var(--aq-border) !important;
            border-radius: 8px !important;
            min-height: 40px !important;
            color-scheme: {theme_mode};
        }}
        [data-testid="stDateInput"] div[data-baseweb="input"],
        [data-testid="stDateInput"] div:has(> input) {{
            border: 1px solid var(--aq-border) !important;
        }}
        [data-testid="stDateInput"] input,
        [data-testid="stDateInput"] span,
        [data-testid="stDateInput"] [role="spinbutton"],
        [data-testid="stDateInput"] [role="spinbutton"] * {{
            color: var(--aq-text) !important;
            font-size: 13.5px !important;
            font-variant-numeric: tabular-nums !important;
            -webkit-text-fill-color: var(--aq-text) !important;
            color-scheme: {theme_mode} !important;
        }}
        [data-testid="stDateInput"] input {{
            background-color: var(--aq-surface) !important;
        }}
        [data-testid="stPopoverBody"] [data-testid="stDateInput"] span,
        [data-testid="stPopoverBody"] [data-testid="stDateInput"] [role="spinbutton"] {{
            color: var(--aq-text) !important;
            color-scheme: {theme_mode} !important;
        }}
        [data-testid="stDateInput"] svg,
        [data-testid="stDateInput"] button {{
            fill: var(--aq-text-2) !important;
            color: var(--aq-text-2) !important;
            background-color: transparent !important;
        }}
        /* PyDeck / MapLibre controls parity */
        .maplibregl-ctrl-group,
        .mapboxgl-ctrl-group {{
            background-color: var(--aq-surface) !important;
            border: 1px solid var(--aq-border) !important;
            box-shadow: none !important;
        }}
        .maplibregl-ctrl-group button,
        .mapboxgl-ctrl-group button {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
        }}
        .maplibregl-ctrl-group button:hover,
        .mapboxgl-ctrl-group button:hover {{
            background-color: var(--aq-surface-alt) !important;
        }}
        .maplibregl-ctrl-icon {{
            filter: {"invert(0.85)" if theme_mode == "dark" else "none"} !important;
        }}
        [data-testid="stCheckbox"] label p,
        [data-testid="stToggle"] label p {{
            color: var(--aq-text-2) !important;
            font-size: 13.5px !important;
        }}

        /* Segmented controls */
        [data-testid="stButtonGroup"] button {{
            background-color: var(--aq-surface) !important;
            border-color: var(--aq-border) !important;
            color: var(--aq-text-2) !important;
            font-size: 13px !important;
            font-weight: 500 !important;
        }}
        [data-testid="stButtonGroup"] button:hover {{
            background-color: var(--aq-surface-alt) !important;
            color: var(--aq-text) !important;
        }}
        [data-testid="stButtonGroup"] button[aria-checked="true"],
        [data-testid="stButtonGroup"] button[aria-pressed="true"] {{
            background-color: var(--aq-accent-soft) !important;
            border-color: var(--aq-accent-border) !important;
            color: var(--aq-text) !important;
            font-weight: 600 !important;
        }}

        /* Tabs */
        [data-testid="stTabs"] button[data-baseweb="tab"] {{
            color: var(--aq-text-2) !important;
            font-size: 13.5px !important;
            font-weight: 500 !important;
            padding: 8px 4px !important;
        }}
        [data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {{
            color: var(--aq-text) !important;
            font-weight: 600 !important;
        }}
        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
            background-color: var(--aq-accent) !important;
        }}
        [data-testid="stTabs"] [data-baseweb="tab-border"] {{
            background-color: var(--aq-border-subtle) !important;
        }}

        /* Expanders */
        [data-testid="stExpander"] details {{
            background-color: var(--aq-surface) !important;
            border: 1px solid var(--aq-border-subtle) !important;
            border-radius: 8px !important;
        }}
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] details[open] summary,
        [data-testid="stExpander"] summary:hover {{
            background-color: var(--aq-surface) !important;
            color: var(--aq-text) !important;
            font-size: 14px !important;
            font-weight: 500 !important;
            border-radius: 8px !important;
        }}
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] details[open] summary p,
        [data-testid="stExpander"] summary span {{
            color: var(--aq-text) !important;
            font-weight: 500 !important;
        }}
        [data-testid="stExpander"] summary svg {{
            fill: var(--aq-text-2) !important;
            color: var(--aq-text-2) !important;
        }}

        /* Download button */
        [data-testid="stDownloadButton"] button {{
            background-color: var(--aq-surface) !important;
            border: 1px solid var(--aq-border) !important;
            border-radius: 8px !important;
            color: var(--aq-text) !important;
            font-size: 13.5px !important;
            font-weight: 500 !important;
        }}
        [data-testid="stDownloadButton"] button:hover {{
            border-color: var(--aq-accent-border) !important;
            background-color: var(--aq-accent-soft) !important;
        }}
        [data-testid="stDownloadButton"] button p {{
            color: inherit !important;
            margin: 0 !important;
        }}

        /* Alerts (theme-safe contrast in both Dark & Light) */
        [data-testid="stAlert"] [data-baseweb="notification"] {{
            border-radius: 8px !important;
            font-size: 13.5px !important;
        }}
        [data-testid="stAlertContentInfo"] p,
        [data-testid="stAlertContentWarning"] p,
        [data-testid="stAlertContentError"] p,
        [data-testid="stAlertContentSuccess"] p {{
            color: var(--aq-text) !important;
            font-size: 13.5px !important;
        }}
        [data-testid="stAlert"] div[role="alert"] {{
            background-color: var(--aq-surface-alt) !important;
            border: 1px solid var(--aq-border) !important;
            color: var(--aq-text) !important;
        }}

        /* Bordered containers */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: var(--aq-surface) !important;
            border: 1px solid var(--aq-border-subtle) !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }}

        /* -----------------------------------------------------------
           Page Headers & Section Titles
           ----------------------------------------------------------- */
        .aq-page-header {{
            margin-bottom: 16px;
        }}
        [data-testid="stMarkdownContainer"] h1.aq-page-title,
        .aq-page-title {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            font-size: 32px !important;
            font-weight: 600 !important;
            color: var(--aq-text) !important;
            letter-spacing: -0.025em !important;
            line-height: 1.2 !important;
            margin: 0 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-page-desc,
        .aq-page-desc {{
            font-size: 14px !important;
            color: var(--aq-text-2) !important;
            margin: 4px 0 0 0 !important;
            line-height: 1.5 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-disclaimer-quiet,
        .aq-disclaimer-quiet {{
            font-size: 12px !important;
            color: var(--aq-muted) !important;
            margin: 6px 0 0 0 !important;
            line-height: 1.45 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-section-title,
        .aq-section-title {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            font-size: 18px !important;
            font-weight: 500 !important;
            color: var(--aq-text) !important;
            letter-spacing: -0.015em !important;
            margin: 0 0 4px 0 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-section-sub,
        .aq-section-sub {{
            font-size: 13px !important;
            color: var(--aq-muted) !important;
            margin: 0 0 12px 0 !important;
            line-height: 1.5 !important;
        }}

        /* -----------------------------------------------------------
           Shared Surface Cards, Stat Cards & Responsive Grids
           ----------------------------------------------------------- */
        .aq-card {{
            background-color: var(--aq-surface);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 10px;
            padding: 24px;
            margin-bottom: 16px;
        }}
        .aq-card-header-row {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 20px;
        }}
        .aq-card-title {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            font-size: 16px;
            font-weight: 600;
            color: var(--aq-text);
            margin: 0 0 8px 0;
            letter-spacing: -0.01em;
        }}
        .aq-card-body {{
            font-size: 13.5px;
            color: var(--aq-text-2);
            line-height: 1.6;
            margin: 0;
        }}
        .aq-card-list {{
            padding-left: 18px;
            margin: 0;
            font-size: 13.5px;
            color: var(--aq-text-2);
            line-height: 1.7;
        }}

        .aq-stat-card {{
            background-color: var(--aq-surface);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 8px;
            padding: 16px 18px;
            margin-bottom: 16px;
            min-height: 112px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .aq-stat-card-compact {{
            padding: 14px 16px;
            margin-bottom: 14px;
            min-height: 92px;
        }}
        [data-testid="stMarkdownContainer"] p.aq-stat-label,
        .aq-stat-label {{
            font-size: 11px !important;
            font-weight: 500 !important;
            color: var(--aq-muted) !important;
            margin: 0 0 6px 0 !important;
            letter-spacing: 0.02em !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-stat-value,
        .aq-stat-value {{
            font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
            font-size: 28px !important;
            font-weight: 500 !important;
            line-height: 1.1 !important;
            color: var(--aq-text) !important;
            margin: 0 !important;
            font-variant-numeric: tabular-nums !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-stat-value-sm,
        .aq-stat-value-sm {{
            font-size: 24px !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-stat-sub,
        .aq-stat-sub {{
            font-size: 11.5px !important;
            color: var(--aq-muted) !important;
            margin: 5px 0 0 0 !important;
            line-height: 1.35 !important;
        }}

        .aq-grid-2 {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
        }}
        .aq-grid-3 {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 24px;
            align-items: end;
        }}

        /* -----------------------------------------------------------
           Status Pills, Banners & Category Dots (Dual-Theme Safe)
           ----------------------------------------------------------- */
        .aq-cat-dot {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 999px;
            margin-right: 6px;
            vertical-align: middle;
            flex-shrink: 0;
        }}
        .aq-alert-pill {{
            display: inline-block;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            background-color: var(--aq-danger-bg);
            color: var(--aq-danger-text);
            border: 1px solid var(--aq-danger-border);
            white-space: nowrap;
        }}
        .aq-alert-pill-neutral {{
            display: inline-block;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 500;
            background-color: var(--aq-surface-alt);
            color: var(--aq-text-2);
            border: 1px solid var(--aq-border-subtle);
            white-space: nowrap;
        }}
        .aq-status-banner {{
            background-color: var(--aq-surface-alt);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 8px;
            padding: 12px 16px;
            margin-bottom: 18px;
        }}
        .aq-status-banner-danger {{
            background-color: var(--aq-danger-bg);
            border: 1px solid var(--aq-danger-border);
            border-left: 3px solid #DC2626;
        }}
        .aq-status-banner-title {{
            font-size: 13.5px;
            font-weight: 600;
            color: var(--aq-text);
            margin: 0 0 3px 0;
        }}
        .aq-status-banner-danger .aq-status-banner-title {{
            color: var(--aq-danger-text);
        }}
        .aq-status-banner-body {{
            font-size: 12.5px;
            color: var(--aq-text-2);
            margin: 0;
            line-height: 1.5;
            font-variant-numeric: tabular-nums;
        }}

        /* -----------------------------------------------------------
           Themed HTML Tables (100% Light & Dark mode parity)
           ----------------------------------------------------------- */
        .aq-table-wrap {{
            background-color: var(--aq-surface);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 8px;
            padding: 4px 16px 12px 16px;
            margin-bottom: 16px;
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
        }}
        .aq-table {{
            width: 100%;
            border-collapse: collapse;
            min-width: 480px;
        }}
        .aq-table thead tr {{
            border-bottom: 1px solid var(--aq-border);
        }}
        .aq-table th {{
            position: sticky;
            top: 0;
            background-color: var(--aq-surface);
            z-index: 1;
            padding: 10px 10px 8px 10px;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: var(--aq-muted);
            text-align: left;
            white-space: nowrap;
        }}
        .aq-table tbody tr {{
            border-bottom: 1px solid var(--aq-border-subtle);
            transition: background-color 100ms ease;
        }}
        .aq-table tbody tr:last-child {{
            border-bottom: none;
        }}
        .aq-table tbody tr:hover {{
            background-color: var(--aq-row-hover);
        }}
        .aq-table tbody tr.aq-row-active {{
            background-color: var(--aq-accent-soft);
        }}
        .aq-table tbody tr.aq-row-active td.aq-cell-strong {{
            color: var(--aq-text);
        }}
        .aq-scroll-hint {{
            display: none;
            font-size: 11px;
            color: var(--aq-muted);
            margin: -10px 0 12px 2px;
        }}
        .aq-badge-muted {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 500;
            background-color: var(--aq-surface-alt);
            color: var(--aq-muted);
            border: 1px solid var(--aq-border-subtle);
            white-space: nowrap;
        }}
        .aq-badge-alert {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 600;
            background-color: var(--aq-danger-bg);
            color: var(--aq-danger-text);
            border: 1px solid var(--aq-danger-border);
            white-space: nowrap;
        }}
        .aq-popover-hint {{
            font-size: 12px;
            color: var(--aq-muted);
            margin: 2px 0 10px 0;
            font-variant-numeric: tabular-nums;
        }}
        .aq-table td {{
            padding: 10px;
            font-size: 13px;
            color: var(--aq-text-2);
            line-height: 1.45;
            vertical-align: top;
            font-variant-numeric: tabular-nums;
        }}
        .aq-table td.aq-cell-strong {{
            color: var(--aq-text);
            font-weight: 500;
        }}
        .aq-table th.aq-num,
        .aq-table td.aq-num {{
            font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
            font-size: 13.5px;
            font-variant-numeric: tabular-nums;
            text-align: right;
            white-space: nowrap;
        }}

        /* -----------------------------------------------------------
           Dominant Atmospheric Hero (Overview Page)
           ----------------------------------------------------------- */
        .aq-hero {{
            position: relative;
            overflow: hidden;
            background-color: var(--aq-surface);
            border: 1px solid var(--aq-border-subtle);
            border-radius: 10px;
            padding: 36px 40px 28px 40px;
            margin: 20px 0 32px 0;
            color: {t["hero_text"]};
        }}
        .aq-hero::before {{
            content: "";
            position: absolute;
            inset: 0;
            {_hero_image_css()}
            filter: saturate(0.12) contrast(0.96);
            pointer-events: none;
            z-index: 0;
        }}
        .aq-hero::after {{
            content: "";
            position: absolute;
            inset: 0;
            background: {t["hero_scrim"]};
            pointer-events: none;
            z-index: 0;
        }}
        .aq-hero > * {{
            position: relative;
            z-index: 1;
        }}
        .aq-hero-top {{
            display: flex;
            flex-wrap: wrap;
            align-items: baseline;
            justify-content: space-between;
            gap: 12px;
            margin-bottom: 36px;
        }}
        [data-testid="stMarkdownContainer"] p.aq-hero-loc,
        .aq-hero-loc {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            font-size: 20px !important;
            font-weight: 500 !important;
            color: {t["hero_text"]} !important;
            letter-spacing: -0.015em !important;
            margin: 0 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-hero-meta,
        .aq-hero-meta {{
            font-size: 12px !important;
            color: {t["hero_sub"]} !important;
            opacity: 0.90 !important;
            margin: 0 !important;
            font-variant-numeric: tabular-nums !important;
        }}
        .aq-hero-figures {{
            display: flex;
            flex-wrap: wrap;
            align-items: flex-end;
            gap: 64px;
            margin-bottom: 32px;
        }}
        [data-testid="stMarkdownContainer"] p.aq-hero-label,
        .aq-hero-label {{
            font-size: 12px !important;
            font-weight: 500 !important;
            letter-spacing: 0.04em !important;
            text-transform: uppercase !important;
            color: {t["hero_sub"]} !important;
            opacity: 0.88 !important;
            margin: 0 0 8px 0 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-hero-number,
        .aq-hero-number {{
            font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
            font-size: 72px !important;
            font-weight: 500 !important;
            line-height: 0.94 !important;
            letter-spacing: -0.03em !important;
            font-variant-numeric: tabular-nums !important;
            color: {t["hero_text"]} !important;
            margin: 0 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-hero-number-sm,
        .aq-hero-number-sm {{
            font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
            font-size: 52px !important;
            font-weight: 500 !important;
            line-height: 1.0 !important;
            letter-spacing: -0.025em !important;
            font-variant-numeric: tabular-nums !important;
            color: {t["hero_text"]} !important;
            opacity: 0.94 !important;
            margin: 0 !important;
        }}
        [data-testid="stMarkdownContainer"] p.aq-hero-caption,
        .aq-hero-caption {{
            font-size: 13px !important;
            color: {t["hero_muted"]} !important;
            margin: 8px 0 0 0 !important;
            font-variant-numeric: tabular-nums !important;
        }}

        /* Whisper-slim CPCB hairline scale inside Hero */
        .aq-cpcb-grid {{
            display: grid;
            grid-template-columns: repeat(6, minmax(0, 1fr));
            gap: 8px;
        }}
        .aq-cpcb-seg {{
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}
        .aq-cpcb-bar {{
            height: 4px;
            border-radius: 999px;
        }}
        .aq-cpcb-text {{
            display: flex;
            justify-content: space-between;
            gap: 4px;
            font-size: 11px;
            color: {t["hero_sub"]};
            font-variant-numeric: tabular-nums;
        }}

        /* Proportional CPCB scale ticks (Forecast Page) */
        .aq-cpcb-ticks {{
            position: relative;
            width: 100%;
            margin-top: 8px;
            height: 16px;
        }}
        .aq-cpcb-tick {{
            position: absolute;
            transform: translateX(-50%);
            font-size: 11px;
            color: var(--aq-muted);
            font-variant-numeric: tabular-nums;
        }}

        /* Health outlook panel (Overview Page) */
        .aq-health-panel {{
            border-top: 1px solid var(--aq-border-subtle);
        }}
        .aq-health-row {{
            padding: 16px 0;
            border-bottom: 1px solid var(--aq-border-subtle);
        }}
        .aq-health-label {{
            font-size: 12px;
            font-weight: 600;
            color: var(--aq-text);
            margin: 0 0 6px 0;
        }}

        /* Editorial & Architecture Diagram (About Page) */
        .aq-arch-kicker {{
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: var(--aq-muted);
            margin: 0 0 10px 0;
        }}
        .aq-arch-row {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 8px;
        }}
        .aq-arch-box {{
            flex: 1 1 120px;
            min-width: 115px;
            background-color: var(--aq-surface-alt);
            border: 1px solid var(--aq-border);
            border-radius: 8px;
            padding: 10px 12px;
            text-align: center;
        }}
        .aq-arch-box-accent {{
            background-color: var(--aq-accent-soft);
            border-color: var(--aq-accent-border);
        }}
        .aq-arch-title {{
            font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            font-size: 12.5px;
            font-weight: 600;
            color: var(--aq-text);
            margin: 0;
        }}
        .aq-arch-sub {{
            font-size: 11px;
            color: var(--aq-muted);
            margin: 3px 0 0 0;
            line-height: 1.3;
        }}
        .aq-arch-arrow {{
            color: var(--aq-muted);
            font-size: 15px;
            flex-shrink: 0;
        }}
        .aq-method-item {{
            padding: 10px 0;
            border-bottom: 1px solid var(--aq-border-subtle);
        }}
        .aq-team-row {{
            padding: 12px 0;
            border-bottom: 1px solid var(--aq-border-subtle);
        }}
        .aq-team-row:last-child {{
            border-bottom: none;
        }}

        /* Whisper-quiet footer */
        .aq-footer {{
            border-top: 1px solid var(--aq-border-subtle);
            margin-top: 48px;
            padding-top: 16px;
            font-size: 12px;
            color: var(--aq-muted);
            line-height: 1.5;
        }}

        /* -----------------------------------------------------------
           Responsive Breakpoints (1024px, 768px, 390px)
           ----------------------------------------------------------- */
        @media (max-width: 1024px) {{
            .block-container {{
                padding: 20px 24px 40px 24px !important;
            }}
            .aq-hero {{
                padding: 30px 32px 24px 32px;
            }}
            .aq-hero-figures {{
                gap: 40px;
            }}
        }}
        @media (max-width: 768px) {{
            .block-container {{
                padding: 16px 18px 36px 18px !important;
            }}
            [data-testid="stMarkdownContainer"] h1.aq-page-title,
            .aq-page-title {{
                font-size: 26px !important;
            }}
            .aq-hero {{
                padding: 24px 22px 20px 22px;
                margin: 16px 0 24px 0;
            }}
            .aq-hero-top {{
                margin-bottom: 24px;
            }}
            .aq-hero-figures {{
                gap: 28px;
                margin-bottom: 24px;
            }}
            [data-testid="stMarkdownContainer"] p.aq-hero-number,
            .aq-hero-number {{
                font-size: 60px !important;
            }}
            [data-testid="stMarkdownContainer"] p.aq-hero-number-sm,
            .aq-hero-number-sm {{
                font-size: 44px !important;
            }}
            .aq-cpcb-grid {{
                grid-template-columns: repeat(3, minmax(0, 1fr));
            }}
            .aq-grid-3 {{
                grid-template-columns: 1fr;
                gap: 16px;
            }}
            .aq-card {{
                padding: 20px;
            }}
        }}
        @media (max-width: 600px) {{
            .aq-grid-2 {{
                grid-template-columns: 1fr;
                gap: 16px;
            }}
            .aq-cpcb-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
            .aq-cpcb-text span:first-child {{
                display: none;
            }}
            .aq-cpcb-tick-minor {{
                display: none;
            }}
            .aq-arch-row {{
                flex-direction: column;
                align-items: stretch;
            }}
            .aq-arch-arrow {{
                text-align: center;
                transform: rotate(90deg);
                line-height: 1;
            }}
            .aq-scroll-hint {{
                display: block;
            }}
            .aq-hero {{
                padding: 20px 18px 18px 18px;
                margin: 12px 0 20px 0;
            }}
            .aq-hero-figures {{
                gap: 20px;
                margin-bottom: 20px;
            }}
            [data-testid="stMarkdownContainer"] p.aq-hero-number,
            .aq-hero-number {{
                font-size: 52px !important;
            }}
            [data-testid="stMarkdownContainer"] p.aq-hero-number-sm,
            .aq-hero-number-sm {{
                font-size: 38px !important;
            }}
            .aq-stat-card {{
                min-height: auto;
                margin-bottom: 10px;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_historical_mode_note() -> None:
    """Render a small muted text indicator for historical dataset mode."""
    st.markdown(
        '<p class="aq-sidebar-note">Historical dataset &middot; Not live</p>',
        unsafe_allow_html=True,
    )


def _strip_html_indent(markup: str) -> str:
    """Remove leading indentation and blank lines so Markdown never treats HTML as a code block."""
    return "\n".join(line.lstrip() for line in markup.splitlines() if line.strip())


def render_page_header(
    title: str,
    description: str = "",
    show_disclaimer: bool = False,
) -> None:
    """Render a quiet, minimal page header with restrained hierarchy."""
    desc_html = (
        f'<p class="aq-page-desc">{html.escape(description)}</p>'
        if description
        else ""
    )
    disc_html = (
        f'<p class="aq-disclaimer-quiet">{html.escape(HISTORICAL_DISCLAIMER)}</p>'
        if show_disclaimer
        else ""
    )
    st.markdown(
        _strip_html_indent(
            f"""
<div class="aq-page-header">
<h1 class="aq-page-title">{html.escape(title)}</h1>
{desc_html}
{disc_html}
</div>
"""
        ),
        unsafe_allow_html=True,
    )


def render_stat_card(
    label: str,
    value: str,
    sub: str = "",
    compact: bool = False,
) -> None:
    """Render a standardized theme-adaptive metric/statistic card."""
    card_cls = "aq-stat-card aq-stat-card-compact" if compact else "aq-stat-card"
    val_cls = "aq-stat-value aq-stat-value-sm" if compact else "aq-stat-value"
    sub_html = f'<p class="aq-stat-sub">{html.escape(sub)}</p>' if sub else ""
    st.markdown(
        _strip_html_indent(
            f"""
            <div class="{card_cls}">
                <p class="aq-stat-label">{html.escape(label)}</p>
                <p class="{val_cls}">{html.escape(value)}</p>
                {sub_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_themed_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    align: Sequence[str] | None = None,
    strong_col: int = 0,
    wrap_title: str | None = None,
    wrap_sub: str | None = None,
    highlight_row_index: int | None = None,
    raw_html_cols: set[int] | None = None,
) -> None:
    """Render a clean HTML table with full Light/Dark theme parity (escapes all cells unless listed in raw_html_cols)."""
    col_align = align or ["left"] * len(headers)
    safe_raw = raw_html_cols or set()
    th_html = "".join(
        f'<th class="{"aq-num" if col_align[i] == "right" else ""}">{html.escape(str(h))}</th>'
        for i, h in enumerate(headers)
    )
    body_rows = []
    for r_idx, row in enumerate(rows):
        tds = []
        for i, cell in enumerate(row):
            classes = []
            if i == strong_col:
                classes.append("aq-cell-strong")
            if col_align[i] == "right":
                classes.append("aq-num")
            cls_attr = f' class="{" ".join(classes)}"' if classes else ""
            content = str(cell) if i in safe_raw else html.escape(str(cell))
            tds.append(f"<td{cls_attr}>{content}</td>")
        tr_cls = ' class="aq-row-active"' if highlight_row_index is not None and r_idx == highlight_row_index else ""
        body_rows.append(f"<tr{tr_cls}>{''.join(tds)}</tr>")

    header_html = ""
    if wrap_title:
        sub_html = (
            f'<p class="aq-section-sub" style="margin:0;">{html.escape(wrap_sub)}</p>'
            if wrap_sub
            else ""
        )
        header_html = (
            f'<div class="aq-card-header-row" style="padding:12px 4px 8px 4px;margin-bottom:0;">'
            f'<p class="aq-card-title" style="margin:0;">{html.escape(wrap_title)}</p>'
            f"{sub_html}</div>"
        )

    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-table-wrap">
                {header_html}
                <table class="aq-table">
                    <thead><tr>{th_html}</tr></thead>
                    <tbody>{''.join(body_rows)}</tbody>
                </table>
            </div>
            <p class="aq-scroll-hint">Swipe horizontally to view all columns &rarr;</p>
            """
        ),
        unsafe_allow_html=True,
    )


def render_hero_section(snapshot: dict) -> None:
    """Render the atmospheric hero section bound to real backend snapshot data."""
    latest_aqi = float(snapshot["latest_aqi"])
    predicted_aqi = float(snapshot["predicted_aqi"])
    delta = float(snapshot["predicted_delta"])
    if abs(delta) < 0.05:
        delta = 0.0
    delta_sign = "+" if delta > 0 else ""
    rec_cat = str(snapshot["recorded_category"])
    rec_color = str(snapshot["recorded_color"])
    pred_cat = str(snapshot["predicted_category"])
    pred_color = str(snapshot["predicted_color"])
    alert_active = bool(snapshot["high_pollution_alert"])

    alert_html = (
        '<span style="color:var(--aq-danger-text);font-weight:600;"> &middot; High-pollution alert</span>'
        if alert_active
        else ""
    )

    delta_glyph = "&uarr;" if delta > 0.05 else ("&darr;" if delta < -0.05 else "&rarr;")
    rec_pct = max(0.0, min(100.0, (latest_aqi / 500.0) * 100.0))
    pred_pct = max(0.0, min(100.0, (predicted_aqi / 500.0) * 100.0))

    cpcb_widths = [
        ("Good", "0–50", "#00B050", 10.0),
        ("Satisfactory", "51–100", "#92D050", 10.0),
        ("Moderate", "101–200", "#FFC000", 20.0),
        ("Poor", "201–300", "#FF6600", 20.0),
        ("Very Poor", "301–400", "#FF0000", 20.0),
        ("Severe", "401–500", "#990000", 20.0),
    ]
    norm_pred = pred_cat.lower().replace("moderately polluted", "moderate")
    scale_segs = "".join(
        f'<div style="width:{width}%;background-color:{color};opacity:{"1" if label.lower() == norm_pred else "0.45"};height:7px;" '
        f'title="{html.escape(label)} ({html.escape(rng)})"></div>'
        for label, rng, color, width in cpcb_widths
    )
    ticks = "".join(
        f'<span class="aq-cpcb-tick{" aq-cpcb-tick-minor" if val in (50, 400) else ""}" '
        f'style="left:{pct}%;">{val}</span>'
        for val, pct in [(0, 0), (50, 10), (100, 20), (200, 40), (300, 60), (400, 80), (500, 100)]
    )
    scale_legend = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:5px;white-space:nowrap;'
        f'font-weight:{"600" if label.lower() == norm_pred else "400"};'
        f'opacity:{"1" if label.lower() == norm_pred else "0.78"};">'
        f'<span class="aq-cat-dot" style="width:7px;height:7px;margin-right:0;background:{color};"></span>'
        f"{html.escape(label)}</span>"
        for label, _, color, _ in cpcb_widths
    )
    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-hero">
                <div class="aq-hero-top">
                    <p class="aq-hero-loc">{html.escape(str(snapshot["station_name"]))}, {html.escape(str(snapshot["city"]))}</p>
                    <p class="aq-hero-meta">Recorded {html.escape(str(snapshot["latest_date"]))} &middot; Forecast {html.escape(str(snapshot["forecast_date"]))}</p>
                </div>
                <div class="aq-hero-figures">
                    <div>
                        <p class="aq-hero-label">Recorded AQI</p>
                        <p class="aq-hero-number">{latest_aqi:.1f}</p>
                        <p class="aq-hero-caption">
                            <span class="aq-cat-dot" style="background:{rec_color};"></span>
                            {html.escape(rec_cat)}
                        </p>
                    </div>
                    <div>
                        <p class="aq-hero-label">Next-day forecast</p>
                        <p class="aq-hero-number-sm">{predicted_aqi:.1f}</p>
                        <p class="aq-hero-caption">
                            <span class="aq-cat-dot" style="background:{pred_color};"></span>
                            {html.escape(pred_cat)} &middot; {delta_glyph} {delta_sign}{delta:.1f} vs recorded{alert_html}
                        </p>
                    </div>
                </div>
                <div style="position:relative;padding-top:10px;padding-bottom:18px;">
                    <div style="display:flex;width:100%;border-radius:999px;overflow:hidden;gap:1px;">{scale_segs}</div>
                    <div title="Recorded AQI: {latest_aqi:.1f}"
                        style="position:absolute;top:7px;left:{rec_pct:.2f}%;transform:translateX(-50%);width:11px;height:11px;border-radius:999px;background:transparent;border:2px solid var(--aq-text);"></div>
                    <div title="Forecast AQI: {predicted_aqi:.1f}"
                        style="position:absolute;top:6px;left:{pred_pct:.2f}%;transform:translateX(-50%);width:13px;height:13px;border-radius:999px;background:{pred_color};border:2px solid var(--aq-surface);box-shadow:0 0 0 1.5px var(--aq-text);"></div>
                    <div class="aq-cpcb-ticks">{ticks}</div>
                </div>
                <div style="display:flex;flex-wrap:wrap;gap:14px;font-size:11px;color:var(--aq-text-2);margin-top:4px;">{scale_legend}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_health_outlook(snapshot: dict, newest_dataset_date: str) -> None:
    """Render real CPCB health outlook & alert state bound to the forecast."""
    alert_active = bool(snapshot["high_pollution_alert"])
    pred_color = str(snapshot["predicted_color"])
    pred_cat = str(snapshot["predicted_category"])
    latest_date = str(snapshot["latest_date"])

    alert_text = (
        f"High-pollution alert active (predicted {snapshot['predicted_aqi']:.1f} &gt; 200)"
        if alert_active
        else f"No high-pollution alert (predicted {snapshot['predicted_aqi']:.1f} &le; 200)"
    )
    stale_note = (
        f'<p class="aq-disclaimer-quiet" style="margin-top:12px;">'
        f"Note: Latest record for this station is {html.escape(latest_date)} "
        f"(earlier than newest station date {html.escape(newest_dataset_date)}).</p>"
        if latest_date < newest_dataset_date
        else ""
    )

    st.markdown(
        _strip_html_indent(
            f"""
            <div>
                <p class="aq-section-title">Health outlook</p>
                <p class="aq-section-sub">
                    <span class="aq-cat-dot" style="background:{pred_color};"></span>
                    {html.escape(pred_cat)} &middot; {alert_text}
                </p>
                <div class="aq-health-panel">
                    <div class="aq-health-row">
                        <p class="aq-health-label">Health impact</p>
                        <p class="aq-card-body">{html.escape(str(snapshot["predicted_health_impact"]))}</p>
                    </div>
                    <div class="aq-health-row">
                        <p class="aq-health-label">CPCB advisory</p>
                        <p class="aq-card-body">{html.escape(str(snapshot["predicted_advisory"]))}</p>
                    </div>
                    <div class="aq-health-row">
                        <p class="aq-health-label">Forecast window</p>
                        <p class="aq-card-body" style="font-variant-numeric:tabular-nums;">
                            Based on {html.escape(latest_date)} &rarr; Forecast for {html.escape(str(snapshot["forecast_date"]))}
                        </p>
                    </div>
                </div>
                {stale_note}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_map_legend_caption(attribution: str) -> None:
    """Render a subtle single-line CPCB legend and honest geospatial attribution."""
    dots = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:4px;white-space:nowrap;">'
        f'<span class="aq-cat-dot" style="width:7px;height:7px;margin-right:0;background:{color};"></span>'
        f"{html.escape(label)}</span>"
        for label, _, color in CPCB_SCALE
    )
    st.markdown(
        _strip_html_indent(
            f"""
            <div style="display:flex;flex-wrap:wrap;gap:12px;font-size:11px;color:var(--aq-muted);margin-top:8px;">
                {dots}
            </div>
            <p class="aq-disclaimer-quiet" style="font-size:11px;margin-top:6px;">
                Discrete monitoring stations only (not city-wide coverage or live monitoring).
                Latest available dates vary by station. {html.escape(attribution)}.
                If basemap tiles appear blank offline, station markers and the dropdown selector remain interactive.
            </p>
            """
        ),
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render a whisper-quiet informational footer."""
    st.markdown(
        f'<div class="aq-footer"><strong style="letter-spacing:0.12em;font-weight:500;">{html.escape(APP_SHORT_TITLE)}</strong>'
        f' &mdash; {html.escape(APP_SUBTITLE)} &middot; {html.escape(HISTORICAL_DISCLAIMER)} &middot; '
        f"{html.escape(EDUCATIONAL_DISCLAIMER)}</div>",
        unsafe_allow_html=True,
    )
