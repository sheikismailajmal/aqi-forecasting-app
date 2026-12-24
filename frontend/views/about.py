"""About & Methodology page (Phase 9) — editorial overview, provenance & architecture."""

from __future__ import annotations

import html
import streamlit as st

from frontend.components import _strip_html_indent, render_page_header, render_themed_table
from frontend.config import (
    EDUCATIONAL_DISCLAIMER,
    HISTORICAL_DISCLAIMER,
    HISTORICAL_ONLY_STATIONS,
    PROJECT_TEAM,
    REFERENCE_LINKS,
)
from frontend.data_loader import (
    get_cached_dataset,
    get_cached_historical_aqi,
    get_cached_integrated_pollutants,
    get_model_bundle,
)


def _render_architecture_diagram() -> None:
    """Render a responsive, theme-adaptive HTML architecture flow (zero extra deps)."""
    def box(title: str, sub: str, accent: bool = False) -> str:
        cls = "aq-arch-box aq-arch-box-accent" if accent else "aq-arch-box"
        return (
            f'<div class="{cls}">'
            f'<p class="aq-arch-title">{html.escape(title)}</p>'
            f'<p class="aq-arch-sub">{html.escape(sub)}</p>'
            f"</div>"
        )

    arrow = '<span class="aq-arch-arrow">&rarr;</span>'

    offline_row = arrow.join([
        box("CPCB Data Sources", "54 AQI + 54 hourly CSV"),
        box("Preprocessing", "Clean & aggregate"),
        box("Integrated Dataset", "14 stations, daily"),
        box("Feature Engineering", "27 model features"),
        box("Trained LightGBM", "Saved .pkl pipeline", accent=True),
    ])
    online_row = arrow.join([
        box("Saved Model & Data", "Cached at startup"),
        box("predictor.py", "Delta + MAE inference"),
        box("Streamlit App", "STRATA UI", accent=True),
        box("Outputs", "Forecast & advisories"),
    ])

    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card">
                <p class="aq-arch-kicker">
                    Offline model development (run once outside the app)
                </p>
                <div class="aq-arch-row" style="margin-bottom:20px;">
                    {offline_row}
                </div>
                <div style="border-top:1px dashed var(--aq-border);padding-top:16px;">
                    <p class="aq-arch-kicker" style="color:var(--aq-accent);">
                        Application-time inference (no retraining when selecting stations)
                    </p>
                    <div class="aq-arch-row">
                        {online_row}
                    </div>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render(theme_mode: str = "dark") -> None:
    # Load verified dynamic counts from cached datasets & model bundle
    try:
        ml_df = get_cached_dataset()
        _, features = get_model_bundle()
        ml_rows = len(ml_df)
        ml_stations = int(ml_df["Station"].nunique())
        ml_min = ml_df["Date"].min().strftime("%Y-%m-%d")
        ml_max = ml_df["Date"].max().strftime("%Y-%m-%d")
        feat_count = len(features)
    except Exception:
        ml_rows, ml_stations, ml_min, ml_max, feat_count = 0, 10, "N/A", "N/A", 27

    try:
        hist_df, _, _ = get_cached_historical_aqi()
        hist_total = len(hist_df)
        hist_valid = int(hist_df["AQI"].notna().sum())
        hist_stations = int(hist_df["station_id"].nunique())
    except Exception:
        hist_total, hist_valid, hist_stations = 0, 0, 14

    try:
        pol_df, _, _ = get_cached_integrated_pollutants()
        int_rows = len(pol_df)
        int_pol_rows = int(pol_df[["PM2.5_24h", "PM10_24h", "NO2_24h", "SO2_24h", "NH3_24h", "CO_8h", "Ozone_8h"]].notna().any(axis=1).sum())
    except Exception:
        int_rows, int_pol_rows = 0, 0

    # 1. Editorial project introduction
    render_page_header(
        title="About STRATA",
        description="Air Quality Forecasting and Health Alerts.",
    )
    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="padding:24px 28px;margin-bottom:20px;">
                <p class="aq-card-body" style="font-size:15px;color:var(--aq-text);line-height:1.65;margin:0 0 12px 0;">
                    <strong>STRATA</strong> (<em>Air quality observatory</em>) brings together historical Central Pollution Control Board
                    (CPCB) air quality analysis, next-day AQI forecasting, and category-based health
                    advisories in a single, calm analytical workspace.
                </p>
                <p class="aq-card-body" style="margin:0 0 10px 0;">
                    <strong>Objectives:</strong> Organize multi-year Indian monitoring data cleanly;
                    compare transparent baseline and machine-learning forecasting approaches; communicate
                    CPCB category impacts and high-pollution alert thresholds (&gt; 200); and present
                    known data and model limitations honestly.
                </p>
                <p style="font-size:12.5px;color:var(--aq-muted);margin:0;">
                    <strong>Intended use &amp; scope:</strong> {html.escape(HISTORICAL_DISCLAIMER)}
                    {html.escape(EDUCATIONAL_DISCLAIMER)}
                </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    # 2. Compact dataset overview (stages strictly separated!)
    st.markdown(
        '<p class="aq-section-title">Dataset overview</p>'
        '<p class="aq-section-sub">Each processing stage serves a distinct purpose — counts are kept strictly separate. '
        "Each location represents one individual monitoring station, not an entire city.</p>",
        unsafe_allow_html=True,
    )
    dataset_rows = [
        [
            "Raw archive (Google Drive)",
            "Air Quality Forecasting_dataset.zip",
            "54 AQI .xlsx + 54 hourly .csv files (54 of 70 station-years; 14.29 MB compressed)",
        ],
        [
            "Cleaned hourly pollutants (Drive)",
            "Cleaned Hourly Pollutant_Data.csv",
            "469,344 hourly rows × 28 cols (2022-01-01 to 2026-12-16, 14 stations)",
        ],
        [
            "Cleaned daily AQI",
            "Cleaned AQI_Data.csv",
            f"{hist_total:,} calendar rows ({hist_valid:,} valid AQI, {hist_stations} stations, 2022-01-01 to 2026-12-31)",
        ],
        [
            "Daily aggregated pollutants",
            "Daily Pollutant_Data.csv",
            "19,556 rows × 15 cols (14 stations, 2022-01-01 to 2026-12-16)",
        ],
        [
            "Integrated historical dataset",
            "Merged Air Quality_Dataset.csv",
            f"{int_rows:,} rows × 17 cols ({int_pol_rows:,} rows w/ ≥1 pollutant, {hist_valid:,} valid AQI)",
        ],
        [
            "Final model-ready dataset",
            "data/ML_Ready_Dataset.csv",
            f"{ml_rows:,} rows × 31 cols ({ml_stations} stations, {ml_min} to {ml_max}; {feat_count} input features)",
        ],
    ]
    render_themed_table(
        headers=["Stage", "Artifact", "Verified Size / Scope"],
        rows=dataset_rows,
        align=["left", "left", "left"],
    )
    st.caption(
        "Measured pollutants (7): PM2.5, PM10, NO₂, SO₂, NH₃ (24-hour avg), CO and Ozone (8-hour avg). "
        "Meteorological variables (5): AT, RH, WS, SR, BP (BP units are mixed/unverified across raw files). "
        f"4 shorter/sparser stations are excluded from modeling: {', '.join(HISTORICAL_ONLY_STATIONS)}. "
        "Primary source: [CPCB Data Repository](https://airquality.cpcb.gov.in/ccr/#/caaqm-dashboard-all/caaqm-landing/caaqm-data-repository)."
    )

    # 3. Methodology workflow (10 verified stages)
    st.markdown(
        '<p class="aq-section-title" style="margin-top:24px;">End-to-end methodology</p>'
        '<p class="aq-section-sub">Ten stages traced from the repository notebooks and documentation.</p>',
        unsafe_allow_html=True,
    )
    stages = [
        ("1. Data collection", "Gather CPCB daily AQI Excel calendar sheets and hourly pollutant/weather CSVs across 14 stations (2022–2026)."),
        ("2. Cleaning & validation", "Unpivot AQI wide grids into daily rows, strip unit suffixes, coerce types, mask negative pollutants/WS/RF/SR, RH outside 0–100, WD outside 0–360, and AQI outside 0–500."),
        ("3. Hourly aggregation", "Compute right-closed rolling means at 16:00 (24h window with ≥16 hours for PM/NO₂/SO₂/NH₃/weather; 8h window with ≥6 hours for CO/Ozone)."),
        ("4. Daily integration", "Standardize city/station names to lowercase and left-join daily pollutants onto AQI with one-to-one validation (99.16% date match)."),
        ("5. Exploratory data analysis", "Inspect missingness, station/monthly AQI patterns, regional distributions, correlations, and CPCB categories."),
        ("6. Feature engineering", "Build lag, rolling average/volatility, change, cyclical calendar, and station features targeting next-day AQI (future targets excluded from inputs)."),
        ("7. Chronological split", "Use 2022–2024 for initial training, 2025 for validation/development, 2022–2025 for final training, and 2026 for reported evaluation."),
        ("8. Model comparison", "Benchmark Persistence Baseline, Linear Regression, Random Forest, and LightGBM (Delta + MAE); select LightGBM for best MAE and category accuracy."),
        ("9. Next-day prediction", "Predict expected AQI change (delta), add it to the latest recorded AQI, and clip the result to the valid 0–500 range."),
        ("10. Categories & advisories", "Map clipped AQI to the 6 official CPCB bands and raise an alert flag when predicted AQI exceeds 200."),
    ]
    left_s, right_s = st.columns(2, gap="medium")
    for idx, (st_title, st_desc) in enumerate(stages):
        target = left_s if idx < 5 else right_s
        with target:
            st.markdown(
                f'<div class="aq-method-item">'
                f'<p style="font-size:13.5px;font-weight:600;color:var(--aq-text);margin:0;">{html.escape(st_title)}</p>'
                f'<p style="font-size:12.5px;color:var(--aq-text-2);margin:2px 0 0 0;line-height:1.45;">{html.escape(st_desc)}</p>'
                f"</div>",
                unsafe_allow_html=True,
            )

    # Concise preprocessing & feature engineering details in expanders
    st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
    with st.expander("Preprocessing, feature engineering & model notes"):
        st.markdown(
            "**Data preprocessing specifics:** AQI calendar grids are melted from Day × Month format and "
            "invalid calendar dates (e.g., Feb 30) are removed. Missing measurements are **not** universally "
            "filled or interpolated during cleaning — gaps stay `NaN`. Station prefixes are normalized "
            "(e.g., `THSR→Thrissur`, `Kollam→Polayathode`). Hourly timestamps are aggregated at `16:00` "
            "(`closed=\"right\"`) to align with CPCB's daily bulletin convention. Note: raw unit suffixes "
            "were stripped without converting `BP` between `mmHg` and `hPa/mbar` (see `DATA_DICTIONARY.md`)."
        )
        st.markdown(
            f"**Model feature groups ({feat_count} input features):** "
            "`AQI` · AQI lags (`Lag_1/2/3/7`) · rolling averages & std (`Rolling_3`, `Rolling_7`, `Rolling_Std_7`) · "
            "recent changes (`Change_1`, `Change_3`) · 7 pollutant concentrations · 5 meteorological variables · "
            "calendar features (`Month_Sin`, `Month_Cos`, `Day_of_Week`, `Is_Weekend`) · `Station`. "
            "Future target columns (`Target_Date`, `AQI_Next_Day`) are never passed as model inputs."
        )
        st.markdown(
            "**Model selection & evaluation disclosure:** LightGBM (Delta + MAE) was chosen over "
            "Persistence, Linear Regression, and Random Forest for its lowest MAE and highest category accuracy "
            "(Linear Regression slightly edges RMSE and R²). See **Model Performance** for full metrics. "
            "Because earlier 2026 results informed subsequent development, the 2026 evaluation period is "
            "**not** a completely untouched independent test set."
        )

    # 4. System architecture diagram (offline development vs. app-time inference)
    st.markdown(
        '<p class="aq-section-title" style="margin-top:24px;">System architecture</p>'
        '<p class="aq-section-sub">Clear separation between offline model training and cached application-time inference.</p>',
        unsafe_allow_html=True,
    )
    _render_architecture_diagram()

    # 5. Technology stack & project team
    tech_col, team_col = st.columns([1.2, 1.0], gap="large")
    with tech_col:
        st.markdown('<p class="aq-section-title">Technology stack</p>', unsafe_allow_html=True)
        st.markdown(
            _strip_html_indent(
                """
                <div class="aq-card" style="padding:18px 22px;">
                    <p class="aq-card-body" style="margin-bottom:8px;"><strong>Application &amp; Visualization:</strong> Python 3.11 &middot; Streamlit &middot; Plotly &middot; PyDeck</p>
                    <p class="aq-card-body" style="margin-bottom:8px;"><strong>Data &amp; Machine Learning:</strong> Pandas &middot; NumPy &middot; Scikit-learn (1.6.1) &middot; LightGBM &middot; Joblib</p>
                    <p class="aq-card-body"><strong>Offline Notebooks &amp; Workflow:</strong> OpenPyXL &middot; Matplotlib &middot; Seaborn &middot; Jupyter &middot; Git &amp; GitHub</p>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
    with team_col:
        st.markdown('<p class="aq-section-title">Project Team</p>', unsafe_allow_html=True)
        team_items = "".join(
            f'<div class="aq-team-row">'
            f'<p style="font-family:\'IBM Plex Sans\',-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif;font-size:14.5px;font-weight:500;color:var(--aq-text);margin:0;line-height:1.4;">{html.escape(name)}</p>'
            f"</div>"
            for name in PROJECT_TEAM
        )
        st.markdown(
            f'<div class="aq-card" style="padding:8px 22px;">{team_items}</div>',
            unsafe_allow_html=True,
        )

    # 6. Expandable Limitations, Future Scope & References
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
    with st.expander("Limitations & future scope"):
        l_col, f_col = st.columns(2, gap="large")
        with l_col:
            st.markdown("**Current limitations**")
            st.markdown(
                "- Historical dataset-based predictions (no live CPCB feed)\n"
                "- Next-day forecast horizon only\n"
                "- Individual station coverage (not city-wide)\n"
                "- Missing & uneven observation availability\n"
                "- Forecast errors, missed pollution events & false alerts\n"
                "- No validated prediction uncertainty intervals\n"
                "- No external notification delivery (in-app demo only)\n"
                "- Independent future evaluation still needed"
            )
        with f_col:
            st.markdown("**Proposed future scope (not yet implemented)**")
            st.markdown(
                "- Automated real-time data ingestion\n"
                "- Additional monitoring stations & regions\n"
                "- Independent prospective model evaluation\n"
                "- Validated longer-horizon forecasting\n"
                "- Prediction uncertainty interval estimation\n"
                "- External alert / notification infrastructure"
            )

    with st.expander("References & resources"):
        for title, url, desc in REFERENCE_LINKS:
            st.markdown(f"- **[{title}]({url})** — {desc}")
