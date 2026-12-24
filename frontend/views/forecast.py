"""Dedicated next-day AQI Forecast page powered by predictor.py."""

from __future__ import annotations

import html

import streamlit as st

from frontend.charts import PLOTLY_CHART_CONFIG, build_forecast_context_figure
from frontend.components import _strip_html_indent, render_page_header
from frontend.config import CPCB_SCALE
from frontend.data_loader import (
    get_all_station_snapshots,
    get_cached_dataset,
    get_calendar_window_history,
)

# Exact proportional numerical ranges (0–500) for CPCB scale segments
_CPCB_WIDTHS: list[tuple[str, str, str, float]] = [
    ("Good", "0–50", "#00B050", 10.0),
    ("Satisfactory", "51–100", "#92D050", 10.0),
    ("Moderately Polluted", "101–200", "#FFC000", 20.0),
    ("Poor", "201–300", "#FF6600", 20.0),
    ("Very Poor", "301–400", "#FF0000", 20.0),
    ("Severe", "401–500", "#990000", 20.0),
]

_WINDOW_OPTIONS: dict[str, int] = {
    "7 days": 7,
    "30 days": 30,
    "90 days": 90,
}


def _direction_label(delta: float) -> str:
    if delta > 0:
        return "Expected increase"
    if delta < 0:
        return "Expected decrease"
    return "Unchanged"


def _build_proportional_cpcb_scale_html(latest_aqi: float, predicted_aqi: float, pred_color: str) -> str:
    """Build HTML for a 0–500 horizontal CPCB scale with true numerical segment widths."""
    pred_pct = max(0.0, min(100.0, (predicted_aqi / 500.0) * 100.0))
    rec_pct = max(0.0, min(100.0, (latest_aqi / 500.0) * 100.0))

    segs = "".join(
        f'<div style="width:{width}%;background:{color};height:10px;" title="{html.escape(label)} ({rng})"></div>'
        for label, rng, color, width in _CPCB_WIDTHS
    )
    ticks = "".join(
        f'<span class="aq-cpcb-tick{" aq-cpcb-tick-minor" if val in (50, 400) else ""}" '
        f'style="left:{pct}%;">{val}</span>'
        for val, pct in [(0, 0), (50, 10), (100, 20), (200, 40), (300, 60), (400, 80), (500, 100)]
    )
    legend = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:5px;">'
        f'<span class="aq-cat-dot" style="width:7px;height:7px;margin-right:0;background:{color};"></span>'
        f"{html.escape(label)}</span>"
        for label, _, color in CPCB_SCALE
    )
    return (
        f'<div style="margin-top:24px;">'
        f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;font-size:12px;color:var(--aq-muted);">'
        f'<span>CPCB AQI Scale (0&ndash;500, proportional ranges)</span>'
        f'<span style="font-variant-numeric:tabular-nums;">'
        f'Recorded {latest_aqi:.1f} &middot; <strong style="color:var(--aq-text);">Forecast {predicted_aqi:.1f}</strong>'
        f'</span></div>'
        f'<div style="position:relative;padding:12px 0 20px 0;">'
        f'<div style="display:flex;width:100%;border-radius:999px;overflow:hidden;">{segs}</div>'
        f'<div title="Recorded AQI: {latest_aqi:.1f}" '
        f'style="position:absolute;top:11px;left:{rec_pct:.2f}%;transform:translateX(-50%);'
        f'width:2px;height:12px;background:var(--aq-text);opacity:0.75;"></div>'
        f'<div title="Predicted AQI: {predicted_aqi:.1f}" '
        f'style="position:absolute;top:4px;left:{pred_pct:.2f}%;transform:translateX(-50%);'
        f'width:12px;height:12px;border-radius:999px;background:{pred_color};'
        f'border:2px solid var(--aq-surface);box-shadow:0 0 0 1.5px var(--aq-text);"></div>'
        f'<div class="aq-cpcb-ticks">{ticks}</div>'
        f'</div>'
        f'<div style="display:flex;flex-wrap:wrap;gap:14px;font-size:11px;color:var(--aq-muted);margin-top:2px;">{legend}</div>'
        f'</div>'
    )


def _render_forecast_comparison(snapshot: dict) -> None:
    latest_aqi = float(snapshot["latest_aqi"])
    predicted_aqi = float(snapshot["predicted_aqi"])
    delta = float(snapshot["predicted_delta"])
    if abs(delta) < 0.05:
        delta = 0.0
    delta_sign = "+" if delta > 0 else ""
    direction = _direction_label(delta)
    delta_glyph = "&uarr;" if delta > 0.05 else ("&darr;" if delta < -0.05 else "&rarr;")
    direction_html = f"{delta_glyph} {html.escape(direction)}"
    rec_cat = str(snapshot["recorded_category"])
    rec_color = str(snapshot["recorded_color"])
    pred_cat = str(snapshot["predicted_category"])
    pred_color = str(snapshot["predicted_color"])
    alert_active = bool(snapshot["high_pollution_alert"])

    alert_pill = (
        '<span class="aq-alert-pill">High-pollution forecast alert (&gt; 200)</span>'
        if alert_active
        else '<span class="aq-alert-pill-neutral">No high-pollution alert (&le; 200)</span>'
    )

    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="padding:28px 32px;margin-bottom:24px;">
                <div class="aq-card-header-row">
                    <div>
                        <p style="font-family:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-size:20px;font-weight:600;color:var(--aq-text);margin:0;">
                            {html.escape(str(snapshot["station_name"]))}, {html.escape(str(snapshot["city"]))}
                        </p>
                        <p class="aq-disclaimer-quiet" style="margin-top:4px;font-variant-numeric:tabular-nums;">
                            Single station record (not city-wide) &middot; Latest model-ready date: {html.escape(str(snapshot["latest_date"]))}
                        </p>
                    </div>
                    {alert_pill}
                </div>
                <div class="aq-grid-3">
                    <div>
                        <p class="aq-stat-label" style="text-transform:uppercase;letter-spacing:0.05em;white-space:nowrap;">
                            Recorded &middot; {html.escape(str(snapshot["latest_date"]))}
                        </p>
                        <p style="font-family:'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:56px;font-weight:500;line-height:1;color:var(--aq-text);margin:0;font-variant-numeric:tabular-nums;">
                            {latest_aqi:.1f}
                        </p>
                        <p style="font-size:13px;color:var(--aq-text-2);margin:8px 0 0 0;">
                            <span class="aq-cat-dot" style="background:{rec_color};"></span>
                            {html.escape(rec_cat)}
                        </p>
                    </div>
                    <div>
                        <p class="aq-stat-label" style="text-transform:uppercase;letter-spacing:0.05em;white-space:nowrap;">
                            Forecast &middot; {html.escape(str(snapshot["forecast_date"]))}
                        </p>
                        <p style="font-family:'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:56px;font-weight:500;line-height:1;color:var(--aq-text);margin:0;font-variant-numeric:tabular-nums;">
                            {predicted_aqi:.1f}
                        </p>
                        <p style="font-size:13px;color:var(--aq-text-2);margin:8px 0 0 0;">
                            <span class="aq-cat-dot" style="background:{pred_color};"></span>
                            {html.escape(pred_cat)}
                        </p>
                    </div>
                    <div>
                        <p class="aq-stat-label" style="text-transform:uppercase;letter-spacing:0.05em;">
                            Predicted change (delta)
                        </p>
                        <p style="font-family:'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:36px;font-weight:500;line-height:1.1;color:var(--aq-text);margin:0;font-variant-numeric:tabular-nums;">
                            {delta_sign}{delta:.1f}
                        </p>
                        <p style="font-size:13px;color:var(--aq-text-2);margin:8px 0 0 0;">
                            {direction_html}
                        </p>
                    </div>
                </div>
                {_build_proportional_cpcb_scale_html(latest_aqi, predicted_aqi, pred_color)}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def _render_health_advisory(snapshot: dict, newest_date: str) -> None:
    alert_active = bool(snapshot["high_pollution_alert"])
    delta = float(snapshot["predicted_delta"])
    pred_cat = str(snapshot["predicted_category"])
    pred_color = str(snapshot["predicted_color"])
    latest_date = str(snapshot["latest_date"])
    forecast_date = str(snapshot["forecast_date"])

    nuance_html = ""
    if alert_active and delta < 0:
        nuance_html = (
            f'<p style="font-size:13px;color:var(--aq-text);margin:10px 0 0 0;font-weight:500;">'
            f'Although AQI is expected to decrease slightly ({delta:.1f}), the forecast remains '
            f'in the {html.escape(pred_cat)} (&gt; 200) range, so the high-pollution alert still applies.</p>'
        )
    stale_html = (
        f'<p style="font-size:12px;color:var(--aq-muted);margin:8px 0 0 0;">'
        f'Snapshot note: latest model-ready observation for this station is {html.escape(latest_date)} '
        f'(earlier than newest station date {html.escape(newest_date)}).</p>'
        if latest_date < newest_date
        else ""
    )
    border_style = (
        "border-left:3px solid #DC2626;"
        if alert_active
        else f"border-left:3px solid {pred_color};"
    )
    heading = (
        f"High-pollution forecast alert — {html.escape(pred_cat)}"
        if alert_active
        else f"Health outlook — {html.escape(pred_cat)}"
    )

    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="{border_style}margin-top:24px;">
                <p class="aq-card-title" style="margin-bottom:6px;">{heading}</p>
                <p class="aq-card-body" style="margin:0 0 6px 0;">
                    <strong>Impact:</strong> {html.escape(str(snapshot["predicted_health_impact"]))}
                </p>
                <p class="aq-card-body" style="margin:0;">
                    <strong>Advisory:</strong> {html.escape(str(snapshot["predicted_advisory"]))}
                </p>
                {nuance_html}
                <p style="font-size:12px;color:var(--aq-muted);margin:10px 0 0 0;">
                    Historical forecast for {html.escape(forecast_date)} (based on {html.escape(latest_date)}).
                    Not a current live health warning.
                </p>
                {stale_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render(theme_mode: str = "dark") -> None:
    try:
        snapshots = get_all_station_snapshots()
        df = get_cached_dataset()
    except Exception as exc:
        render_page_header(title="Forecast")
        st.error(f"Could not load forecast data or model from the backend: {exc}")
        return

    if snapshots.empty:
        render_page_header(title="Forecast")
        st.warning("No monitoring station snapshots are available.")
        return

    station_ids = snapshots["station_id"].tolist()
    label_by_id = {
        row["station_id"]: f"{row['station_name']}, {row['city']}"
        for _, row in snapshots.iterrows()
    }
    newest_date = str(snapshots["latest_date"].max())

    if (
        "selected_station" not in st.session_state
        or st.session_state["selected_station"] not in station_ids
    ):
        st.session_state["selected_station"] = station_ids[0]

    st.session_state["forecast_station_select"] = st.session_state["selected_station"]

    def _sync_from_forecast() -> None:
        st.session_state["selected_station"] = st.session_state["forecast_station_select"]

    # Header + shared station selector
    head_col, sel_col = st.columns([2.2, 1.0], vertical_alignment="center")
    with head_col:
        render_page_header(
            title="Forecast",
            description="Next-day AQI prediction from the station's latest recorded snapshot.",
        )
    with sel_col:
        selected_station = st.selectbox(
            "Station",
            options=station_ids,
            format_func=lambda sid: label_by_id[sid],
            label_visibility="collapsed",
            key="forecast_station_select",
            on_change=_sync_from_forecast,
        )

    snapshot = snapshots[snapshots["station_id"] == selected_station].iloc[0].to_dict()

    # 1. Primary forecast comparison section + proportional CPCB scale
    _render_forecast_comparison(snapshot)

    # 2. Historical context chart with calendar-day range selector
    chart_head, range_col = st.columns([2.0, 1.0], vertical_alignment="center")
    with chart_head:
        st.markdown(
            '<p class="aq-section-title" style="margin:0;">Historical context</p>'
            f'<p class="aq-section-sub" style="margin:2px 0 8px 0;">Anchored to {html.escape(str(snapshot["latest_date"]))}</p>',
            unsafe_allow_html=True,
        )
    with range_col:
        window_label = st.segmented_control(
            "Range",
            options=list(_WINDOW_OPTIONS.keys()),
            default="30 days",
            label_visibility="collapsed",
            key="forecast_history_window",
            width="stretch",
        )
    cal_days = _WINDOW_OPTIONS.get(window_label or "30 days", 30)
    history_df, missing_days = get_calendar_window_history(
        selected_station, df, calendar_days=cal_days
    )
    fig = build_forecast_context_figure(
        history_df=history_df,
        snapshot=snapshot,
        theme_mode=theme_mode,
        height=320,
    )
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CHART_CONFIG)
    if missing_days > 0:
        st.caption(
            f"{missing_days} missing calendar day(s) in this {cal_days}-day window are left "
            "as blank gaps (no interpolation or fabricated readings)."
        )
    else:
        st.caption(f"All {cal_days} calendar days in this window have recorded AQI values.")

    # 3. Compact health advisory
    _render_health_advisory(snapshot, newest_date=newest_date)

    # 4. Expandable prediction explanation
    latest_aqi = float(snapshot["latest_aqi"])
    delta = float(snapshot["predicted_delta"])
    predicted_aqi = float(snapshot["predicted_aqi"])
    raw_forecast = latest_aqi + delta
    was_clipped = raw_forecast < 0.0 or raw_forecast > 500.0
    delta_sign = "+" if delta > 0 else ""

    with st.expander("How this forecast is calculated"):
        st.markdown(
            "This project uses a **delta-based LightGBM model**. Rather than predicting "
            "tomorrow's AQI directly, it predicts the **expected change (delta)** from the "
            "station's latest recorded AQI, then adds that change back and clips the result "
            "to the valid CPCB `0–500` range."
        )
        st.markdown(
            f"- **Recorded AQI ({snapshot['latest_date']}):** `{latest_aqi:.1f}`\n"
            f"- **Model predicted delta:** `{delta_sign}{delta:.1f}`\n"
            f"- **Calculation:** `{latest_aqi:.1f} + ({delta_sign}{delta:.1f}) = {raw_forecast:.1f}` *(raw forecast)*\n"
            f"- **Final clipped forecast ({snapshot['forecast_date']}):** `{predicted_aqi:.1f}`"
        )
        if was_clipped:
            st.info(
                f"The raw forecast (`{raw_forecast:.1f}`) fell outside the valid CPCB range "
                f"and was clipped to **`{predicted_aqi:.1f}`**."
            )
        elif abs(raw_forecast - predicted_aqi) > 0.05:
            st.caption(
                "Note: Minor 0.1 difference between raw sum and displayed forecast reflects "
                "independent rounding inside predictor.py."
            )
        else:
            st.caption("No clipping occurred because the raw forecast is within 0–500.")

        st.markdown("**Model input feature groups (27 features):**")
        st.markdown(
            "- **Recent AQI values:** `AQI`, `AQI_Lag_1`, `AQI_Lag_2`, `AQI_Lag_3`, `AQI_Lag_7`\n"
            "- **Historical AQI trends:** `AQI_Rolling_3`, `AQI_Rolling_7`, `AQI_Rolling_Std_7`, `AQI_Change_1`, `AQI_Change_3`\n"
            "- **Pollutant measurements:** `PM2.5_24h`, `PM10_24h`, `NO2_24h`, `SO2_24h`, `NH3_24h`, `CO_8h`, `Ozone_8h`\n"
            "- **Meteorological measurements:** `AT_24h`, `RH_24h`, `WS_24h`, `SR_24h`, `BP_24h`\n"
            "- **Calendar features:** `Month_Sin`, `Month_Cos`, `Day_of_Week`, `Is_Weekend`\n"
            "- **Station identity:** `Station`"
        )
        st.caption(
            "Scope & limitations: Forecasts cover the next single calendar day only (no 48h/72h "
            "predictions or unvalidated confidence intervals). Overall model category accuracy is "
            "not per-prediction confidence. Individual pollutant causality is not claimed without "
            "dedicated per-prediction attribution analysis. Future target values are never used as inputs."
        )
