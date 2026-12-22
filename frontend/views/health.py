"""Health Advisories and Pollution Alerts page (Phase 7)."""

from __future__ import annotations

import html
import streamlit as st

from frontend.components import _strip_html_indent, render_page_header
from frontend.data_loader import (
    CPCB_CATEGORIES,
    get_all_station_snapshots,
    get_aqi_category_info,
)

# Verified official reference links (no fabricated URLs)
CPCB_PORTAL_URL = (
    "https://airquality.cpcb.gov.in/ccr/#/caaqm-dashboard-all/caaqm-landing/caaqm-data-repository"
)
WHO_AIR_QUALITY_URL = (
    "https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health"
)

# Display ranges aligned with backend max_aqi thresholds (<= 50, <= 100, <= 200, ...)
_CATEGORY_RANGES = ["0–50", "> 50–100", "> 100–200", "> 200–300", "> 300–400", "> 400–500"]


def _render_primary_health_outlook(snapshot: dict, newest_date: str) -> None:
    """Render the selected station's recorded vs. predicted health outlook."""
    latest_aqi = float(snapshot["latest_aqi"])
    predicted_aqi = float(snapshot["predicted_aqi"])
    rec_cat = str(snapshot["recorded_category"])
    rec_color = str(snapshot["recorded_color"])
    pred_cat = str(snapshot["predicted_category"])
    pred_color = str(snapshot["predicted_color"])
    latest_date = str(snapshot["latest_date"])
    forecast_date = str(snapshot["forecast_date"])
    alert_active = bool(snapshot["high_pollution_alert"])
    delta = float(snapshot["predicted_delta"])

    if alert_active:
        status_banner = (
            f'<div class="aq-status-banner aq-status-banner-danger">'
            f'<p class="aq-status-banner-title">'
            f'High-pollution forecast alert — {html.escape(str(snapshot["station_name"]))} ({html.escape(str(snapshot["city"]))})</p>'
            f'<p class="aq-status-banner-body">'
            f'Predicted AQI <strong>{predicted_aqi:.1f}</strong> ({html.escape(pred_cat)}) for '
            f'{html.escape(forecast_date)} exceeds the alert threshold (&gt; 200).'
            + (
                f' Although expected to decrease slightly ({delta:.1f}), the forecast remains unhealthy.'
                if delta < 0
                else ""
            )
            + ' This is a historical forecast, not a live health warning.</p></div>'
        )
    else:
        status_banner = (
            f'<div class="aq-status-banner" style="border-left:3px solid {pred_color};">'
            f'<p class="aq-status-banner-title">'
            f'No high-pollution alert triggered — {html.escape(pred_cat)}</p>'
            f'<p class="aq-status-banner-body">'
            f'Predicted AQI <strong>{predicted_aqi:.1f}</strong> for {html.escape(forecast_date)} is at or below 200. '
            f'Note: being below the alert threshold does not guarantee zero health risk for sensitive individuals.</p></div>'
        )

    stale_note = (
        f'<p class="aq-disclaimer-quiet" style="margin-top:10px;">'
        f'Snapshot note: latest model-ready observation for this station is {html.escape(latest_date)} '
        f'(earlier than newest station date {html.escape(newest_date)}).</p>'
        if latest_date < newest_date
        else ""
    )

    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="padding:24px 28px;margin-bottom:20px;">
                <div class="aq-card-header-row" style="margin-bottom:16px;">
                    <p style="font-family:Manrope,sans-serif;font-size:20px;font-weight:600;color:var(--aq-text);margin:0;">
                        {html.escape(str(snapshot["station_name"]))}, {html.escape(str(snapshot["city"]))}
                    </p>
                    <p class="aq-disclaimer-quiet" style="margin:0;">Single monitoring station &middot; Not city-wide</p>
                </div>
                {status_banner}
                <div class="aq-grid-2" style="padding-bottom:18px;border-bottom:1px solid var(--aq-border-subtle);margin-bottom:16px;">
                    <div>
                        <p class="aq-stat-label" style="text-transform:uppercase;letter-spacing:0.05em;">
                            Recorded &middot; {html.escape(latest_date)}
                        </p>
                        <p style="font-family:Manrope,sans-serif;font-size:38px;font-weight:600;line-height:1.05;color:var(--aq-text);margin:0;font-variant-numeric:tabular-nums;">
                            {latest_aqi:.1f}
                        </p>
                        <p style="font-size:13px;color:var(--aq-text-2);margin:6px 0 0 0;">
                            <span class="aq-cat-dot" style="background:{rec_color};"></span>
                            {html.escape(rec_cat)}
                        </p>
                    </div>
                    <div>
                        <p class="aq-stat-label" style="text-transform:uppercase;letter-spacing:0.05em;">
                            Next-day forecast &middot; {html.escape(forecast_date)}
                        </p>
                        <p style="font-family:Manrope,sans-serif;font-size:38px;font-weight:600;line-height:1.05;color:var(--aq-text);margin:0;font-variant-numeric:tabular-nums;">
                            {predicted_aqi:.1f}
                        </p>
                        <p style="font-size:13px;color:var(--aq-text-2);margin:6px 0 0 0;">
                            <span class="aq-cat-dot" style="background:{pred_color};"></span>
                            {html.escape(pred_cat)}
                        </p>
                    </div>
                </div>
                <p class="aq-card-body" style="margin-bottom:8px;">
                    <strong>Predicted health impact:</strong> {html.escape(str(snapshot["predicted_health_impact"]))}
                </p>
                <p class="aq-card-body">
                    <strong>Category-specific advisory:</strong> {html.escape(str(snapshot["predicted_advisory"]))}
                </p>
                {stale_note}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def _render_precautions(snapshot: dict) -> None:
    """Render concise, evidence-based educational precautions (no medical advice)."""
    alert_active = bool(snapshot["high_pollution_alert"])
    cat = str(snapshot["predicted_category"])

    outdoor_note = (
        "Avoid prolonged or strenuous outdoor exercise; shift physical activity indoors where feasible."
        if alert_active
        else (
            "Sensitive individuals should consider moderating prolonged outdoor exertion when AQI approaches or exceeds 100."
            if cat != "Good"
            else "Conditions are generally favorable for outdoor activity; continue monitoring if personally sensitive."
        )
    )
    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="padding:20px 24px;margin-bottom:20px;">
                <p class="aq-card-title" style="margin-bottom:10px;">Recommended precautions (educational guidance)</p>
                <ul class="aq-card-list">
                    <li><strong>Outdoor activity &amp; prolonged exposure:</strong> {html.escape(outdoor_note)}</li>
                    <li><strong>Children &amp; older adults:</strong> Pay closer attention to coughing, fatigue, or shortness of breath during elevated pollution periods.</li>
                    <li><strong>Respiratory or cardiovascular conditions:</strong> Keep prescribed medications accessible and follow your clinician's action plan.</li>
                    <li><strong>General exposure reduction:</strong> Limit time near heavy traffic corridors; during high-pollution episodes, close windows when outdoor air is visibly poorer and consider indoor filtration if available.</li>
                    <li><strong>Official verification:</strong> Always check current real-time bulletins before making real-world health or travel decisions.</li>
                </ul>
                <p style="font-size:12px;color:var(--aq-muted);margin:12px 0 0 0;">
                    Sources:
                    <a href="{CPCB_PORTAL_URL}" target="_blank" style="color:var(--aq-accent);">CPCB National Air Quality Repository</a>
                    &middot;
                    <a href="{WHO_AIR_QUALITY_URL}" target="_blank" style="color:var(--aq-accent);">WHO Ambient Air Quality &amp; Health Fact Sheet</a>.
                    General educational guidance only — not personalized medical diagnosis or treatment advice.
                </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def _render_network_alerts(snapshots) -> None:
    """Render dynamic list of all stations with active historical forecast alert flags (> 200)."""
    alerts = (
        snapshots[snapshots["high_pollution_alert"]]
        .sort_values("predicted_aqi", ascending=False)
        .reset_index(drop=True)
    )
    st.markdown(
        '<p class="aq-section-title">Monitoring network alerts (historical forecasts)</p>'
        '<p class="aq-section-sub" style="margin-bottom:10px;">'
        "Modeled stations whose latest next-day historical forecast exceeds AQI 200. "
        "Forecast dates may differ by station; this is not a live nationwide alert system.</p>",
        unsafe_allow_html=True,
    )

    if alerts.empty:
        st.info(
            "No monitored stations currently exceed the high-pollution forecast threshold (AQI > 200) "
            "in the latest historical dataset snapshots."
        )
        return

    rows_html = []
    for _, r in alerts.iterrows():
        rows_html.append(
            f"""
            <tr>
                <td class="aq-cell-strong">
                    {html.escape(str(r["station_name"]))}<br>
                    <span style="font-size:12px;font-weight:400;color:var(--aq-muted);">{html.escape(str(r["city"]))}</span>
                </td>
                <td class="aq-num aq-cell-strong">{float(r["predicted_aqi"]):.1f}</td>
                <td style="white-space:nowrap;">
                    <span class="aq-cat-dot" style="background:{html.escape(str(r["predicted_color"]))};"></span>
                    {html.escape(str(r["predicted_category"]))}
                </td>
                <td style="white-space:nowrap;color:var(--aq-muted);">{html.escape(str(r["forecast_date"]))}</td>
                <td>{html.escape(str(r["predicted_advisory"]))}</td>
            </tr>
            """
        )

    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-table-wrap">
                <table class="aq-table">
                    <thead>
                        <tr>
                            <th>Station</th>
                            <th class="aq-num">Forecast AQI</th>
                            <th>Category</th>
                            <th>Forecast Date</th>
                            <th>Advisory</th>
                        </tr>
                    </thead>
                    <tbody>{''.join(rows_html)}</tbody>
                </table>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def _render_category_reference() -> None:
    """Render compact expandable reference for all six official CPCB AQI categories."""
    with st.expander("CPCB AQI category reference (0–500)"):
        rows_html = []
        for idx, band in enumerate(CPCB_CATEGORIES):
            info = get_aqi_category_info(float(band["max_aqi"]))
            rng = _CATEGORY_RANGES[idx] if idx < len(_CATEGORY_RANGES) else f"≤ {band['max_aqi']}"
            rows_html.append(
                f"""
                <tr>
                    <td style="white-space:nowrap;color:var(--aq-muted);">{html.escape(rng)}</td>
                    <td class="aq-cell-strong" style="white-space:nowrap;">
                        <span class="aq-cat-dot" style="background:{html.escape(info['color'])};"></span>
                        {html.escape(info["category"])}
                    </td>
                    <td>{html.escape(info["health_impact"])}</td>
                    <td>{html.escape(info["advisory"])}</td>
                </tr>
                """
            )
        st.markdown(
            _strip_html_indent(
                f"""
                <div class="aq-table-wrap" style="border:none;padding:0;margin-bottom:8px;">
                    <table class="aq-table">
                        <thead>
                            <tr>
                                <th>Range</th>
                                <th>Category</th>
                                <th>Health Impact</th>
                                <th>Precaution / Advisory</th>
                            </tr>
                        </thead>
                        <tbody>{''.join(rows_html)}</tbody>
                    </table>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
        st.caption(
            "Classification and alert rules come directly from predictor.py: "
            "bands use inclusive upper bounds (≤ 50, ≤ 100, ≤ 200, ≤ 300, ≤ 400, ≤ 500) "
            "on the unrounded clipped forecast, and the high-pollution alert triggers when predicted AQI > 200."
        )


def render(theme_mode: str = "dark") -> None:
    try:
        snapshots = get_all_station_snapshots()
    except Exception as exc:
        render_page_header(title="Health Advisories")
        st.error(f"Could not load forecast snapshots from the backend: {exc}")
        return

    if snapshots.empty:
        render_page_header(title="Health Advisories")
        st.warning("No station snapshot data is available.")
        return

    station_ids = snapshots["station_id"].tolist()
    label_by_id = {
        r["station_id"]: f"{r['station_name']}, {r['city']}"
        for _, r in snapshots.iterrows()
    }
    newest_date = str(snapshots["latest_date"].max())

    if (
        "selected_station" not in st.session_state
        or st.session_state["selected_station"] not in station_ids
    ):
        st.session_state["selected_station"] = station_ids[0]
    st.session_state["health_station_select"] = st.session_state["selected_station"]

    def _sync_from_health() -> None:
        st.session_state["selected_station"] = st.session_state["health_station_select"]

    head_col, sel_col = st.columns([2.2, 1.0], vertical_alignment="bottom")
    with head_col:
        render_page_header(
            title="Health Advisories",
            description="CPCB category-based health impacts, precautions, and high-pollution forecast alerts.",
        )
    with sel_col:
        selected_station = st.selectbox(
            "Station",
            options=station_ids,
            format_func=lambda sid: label_by_id[sid],
            label_visibility="collapsed",
            key="health_station_select",
            on_change=_sync_from_health,
        )
        st.markdown('<div style="height: 16px;"></div>', unsafe_allow_html=True)

    snapshot = snapshots[snapshots["station_id"] == selected_station].iloc[0].to_dict()

    # 1. Primary selected-station health outlook
    _render_primary_health_outlook(snapshot, newest_date=newest_date)

    # 2. Concise educational precautions
    _render_precautions(snapshot)

    # 3. Dynamic monitoring network alerts (> 200)
    _render_network_alerts(snapshots)

    # 4. Expandable official CPCB category reference
    _render_category_reference()

    # Scientific limitations footer note
    st.caption(
        "Limitations: Forecasts are derived from historical CPCB observations for the next calendar day "
        "following each station's latest model-ready record — not live warnings. Model predictions may contain "
        "errors, individual health sensitivity varies, and a single monitoring station does not represent an entire city."
    )
