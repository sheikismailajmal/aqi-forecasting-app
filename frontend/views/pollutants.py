"""Pollutant Analysis page (Phase 6): verified units, snapshot, trends & correlations."""

from __future__ import annotations

import html
import pandas as pd
import streamlit as st

from frontend.charts import (
    PLOTLY_CHART_CONFIG,
    build_correlation_heatmap,
    build_pollutant_aqi_scatter,
    build_pollutant_trend_figure,
)
from frontend.components import (
    _strip_html_indent,
    render_page_header,
    render_stat_card,
    render_themed_table,
)
from frontend.config import POLLUTANT_COLUMNS, POLLUTANT_METADATA
from frontend.data_loader import (
    compute_pairwise_correlation_matrices,
    compute_safe_pearson,
    get_cached_integrated_pollutants,
    get_filtered_pollutant_series,
    get_pollutant_snapshot_for_date,
    get_station_pollutant_date_bounds,
)

_PRESETS: dict[str, int | None] = {
    "30d": 30,
    "90d": 90,
    "1y": 365,
    "All": None,
}
_MIN_CORR_PAIRS = 3


def _render_snapshot_table(obs_date_str: str, readings: dict[str, float | None]) -> None:
    """Render a compact, single-date snapshot table for the 7 available pollutants."""
    rows = []
    for col in POLLUTANT_COLUMNS:
        meta = POLLUTANT_METADATA[col]
        val = readings.get(col)
        val_text = f"{val:.2f}" if val is not None else "N/A"
        unit_text = meta.unit or "Unverified"
        rows.append([meta.short_label, val_text, unit_text, meta.averaging_window, obs_date_str])
    render_themed_table(
        headers=["Pollutant", "Concentration", "Unit", "Window", "Date"],
        rows=rows,
        align=["left", "right", "left", "left", "left"],
        wrap_title="Latest pollutant snapshot",
        wrap_sub=f"Observation date: {obs_date_str} · Missing shown as N/A",
    )


def render(theme_mode: str = "dark") -> None:
    try:
        pol_df, source_name, is_full = get_cached_integrated_pollutants()
    except Exception as exc:
        render_page_header(title="Pollutants")
        st.error(f"Could not load pollutant dataset: {exc}")
        return

    if pol_df.empty:
        render_page_header(title="Pollutants")
        st.warning("No pollutant observations are available.")
        return

    meta_df = (
        pol_df[["station_id", "station_name", "city", "is_modeled"]]
        .drop_duplicates(subset=["station_id"])
        .sort_values(["is_modeled", "city", "station_name"], ascending=[False, True, True])
    )
    station_ids = meta_df["station_id"].tolist()
    modeled_ids = meta_df[meta_df["is_modeled"]]["station_id"].tolist()
    label_by_id = {
        r["station_id"]: (
            f"{r['station_name']}, {r['city']}"
            if r["is_modeled"]
            else f"{r['station_name']}, {r['city']} (Historical only)"
        )
        for _, r in meta_df.iterrows()
    }

    render_page_header(
        title="Pollutants",
        description="Explore historical concentrations, averaging windows, and pollutant–AQI relationships.",
    )

    # Shared station synchronization (keeps Overview/Forecast on modeled stations)
    shared = st.session_state.get("selected_station", station_ids[0])
    if "pol_station_id" not in st.session_state or st.session_state["pol_station_id"] not in station_ids:
        st.session_state["pol_station_id"] = shared if shared in station_ids else station_ids[0]
    elif shared in modeled_ids and st.session_state.get("_pol_last_shared") != shared:
        st.session_state["pol_station_id"] = shared
    st.session_state["_pol_last_shared"] = st.session_state.get("selected_station")
    st.session_state["pol_station_select"] = st.session_state["pol_station_id"]

    def _on_station_change() -> None:
        chosen = st.session_state["pol_station_select"]
        st.session_state["pol_station_id"] = chosen
        if chosen in modeled_ids:
            st.session_state["selected_station"] = chosen
            st.session_state["_pol_last_shared"] = chosen

    # Single-row primary toolbar (date range inside popover; snapshot picker next to snapshot table)
    c1, c2, c3, c4 = st.columns([1.35, 1.25, 0.85, 0.65], vertical_alignment="bottom")
    with c1:
        selected_station = st.selectbox(
            "Monitoring station",
            options=station_ids,
            format_func=lambda sid: label_by_id[sid],
            key="pol_station_select",
            on_change=_on_station_change,
        )
    with c2:
        selected_pollutant = st.selectbox(
            "Pollutant",
            options=POLLUTANT_COLUMNS,
            format_func=lambda c: f"{POLLUTANT_METADATA[c].short_label} ({POLLUTANT_METADATA[c].averaging_window}, {POLLUTANT_METADATA[c].unit})",
            key="pol_selected_pollutant",
        )
    with c3:
        aggregation = st.segmented_control(
            "Aggregation",
            options=["Daily", "Monthly"],
            default="Daily",
            key="pol_aggregation",
            width="stretch",
        )
    active_agg = aggregation or "Daily"
    p_meta = POLLUTANT_METADATA[selected_pollutant]
    p_unit = p_meta.unit or "Unverified"

    min_date, max_date = get_station_pollutant_date_bounds(pol_df, selected_station)
    if min_date is None or max_date is None:
        st.warning("This station has no valid recorded pollutant observations.")
        return

    # Snapshot date picker (reset if station changed OR widget key was cleared on page navigation)
    snap_sig = f"snap|{selected_station}"
    if st.session_state.get("_pol_snap_sig") != snap_sig or "pol_snapshot_date" not in st.session_state:
        st.session_state["pol_snapshot_date"] = max_date
        st.session_state["_pol_snap_sig"] = snap_sig

    with c4:
        with st.popover("Dates", width="stretch"):
            preset_label = st.segmented_control(
                "Quick range",
                options=list(_PRESETS.keys()),
                default="1y",
                key="pol_preset",
                width="stretch",
            )
            active_preset = preset_label or "1y"
            preset_days = _PRESETS[active_preset]
            preset_start = (
                min_date
                if preset_days is None
                else max(min_date, (pd.Timestamp(max_date) - pd.Timedelta(days=preset_days - 1)).date())
            )
            range_sig = f"{selected_station}|{active_preset}"
            if (
                st.session_state.get("_pol_range_sig") != range_sig
                or "pol_start_date" not in st.session_state
                or "pol_end_date" not in st.session_state
            ):
                st.session_state["pol_start_date"] = preset_start
                st.session_state["pol_end_date"] = max_date
                st.session_state["_pol_range_sig"] = range_sig
            start_date = st.date_input("Start date", min_value=min_date, max_value=max_date, key="pol_start_date")
            end_date = st.date_input("End date", min_value=min_date, max_value=max_date, key="pol_end_date")

    st.markdown(
        f'<p class="aq-popover-hint">Range: {start_date} &rarr; {end_date} ({active_preset})</p>',
        unsafe_allow_html=True,
    )

    # 1. Single-date pollutant snapshot (picker sits right beside the snapshot section it controls!)
    snap_head, snap_pick = st.columns([2.2, 0.9], vertical_alignment="bottom")
    with snap_head:
        st.markdown(
            '<p class="aq-section-title" style="margin:0;">Single-date snapshot</p>',
            unsafe_allow_html=True,
        )
    with snap_pick:
        snap_date = st.date_input("Snapshot date", min_value=min_date, max_value=max_date, key="pol_snapshot_date")
    obs_date_str, snap_readings = get_pollutant_snapshot_for_date(pol_df, selected_station, snap_date)
    _render_snapshot_table(obs_date_str, snap_readings)
    st.caption(
        "Lead (Pb) is not measured in this dataset. Raw pollutant concentrations have different units "
        "(CO is in mg/m³, others in µg/m³) and are NOT added together, converted to AQI categories, "
        "or ranked as 'dominant' by raw value."
    )

    if start_date > end_date:
        st.warning("Start date must be on or before end date. Adjust the date controls above.")
        return

    daily_df, monthly_df, stats = get_filtered_pollutant_series(
        pol_df, selected_station, selected_pollutant, start_date, end_date
    )

    # 2. Balanced 4-card pollutant summary statistics row
    m1, m2, m3, m4 = st.columns(4, gap="medium")
    with m1:
        render_stat_card("Mean", f"{stats['mean']:.2f}" if stats["mean"] is not None else "N/A", p_unit, compact=True)
    with m2:
        render_stat_card("Minimum", f"{stats['min']:.2f}" if stats["min"] is not None else "N/A", p_unit, compact=True)
    with m3:
        render_stat_card("Maximum", f"{stats['max']:.2f}" if stats["max"] is not None else "N/A", p_unit, compact=True)
    with m4:
        render_stat_card(
            "Valid days",
            f"{stats['valid_count']:,}",
            f"{stats['missing_pct']:.1f}% missing · {stats['calendar_days']:,} total",
            compact=True,
        )

    # 3. Primary pollutant concentration chart
    if stats["valid_count"] == 0:
        st.info(f"No valid {p_meta.short_label} observations fall in {start_date} to {end_date}.")
    else:
        fig = build_pollutant_trend_figure(
            daily_df=daily_df,
            monthly_df=monthly_df,
            pollutant_col=selected_pollutant,
            label=p_meta.short_label,
            unit=p_unit,
            aggregation=active_agg,
            theme_mode=theme_mode,
            height=330,
        )
        st.plotly_chart(fig, width="stretch", config=PLOTLY_CHART_CONFIG)
        st.caption(
            f"{p_meta.short_label} ({p_meta.averaging_window}, {p_unit}). "
            + (
                "Missing dates are left as blank gaps (never replaced with zero)."
                if active_agg == "Daily"
                else "Monthly bars reflect the mean of valid available daily observations; hover for day counts."
            )
            + " Pollutant safety threshold lines are omitted to avoid mixing averaging periods or unverified limits."
        )

    # 4. Concise educational description for selected pollutant
    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="padding:18px 22px;margin:16px 0;">
                <p class="aq-card-title" style="margin-bottom:6px;">About {html.escape(p_meta.label)}</p>
                <p class="aq-card-body" style="margin:0 0 6px 0;">{html.escape(p_meta.description)}</p>
                <p class="aq-card-body" style="margin:0 0 6px 0;"><strong>Common sources:</strong> {html.escape(p_meta.sources)}</p>
                <p class="aq-card-body" style="margin:0 0 6px 0;"><strong>General health implications:</strong> {html.escape(p_meta.health_implications)}</p>
                <p style="font-size:12px;color:var(--aq-muted);margin:8px 0 0 0;">
                    Project unit &amp; window: {html.escape(p_unit)} &middot; {html.escape(p_meta.averaging_window)}.
                    General educational information only — does not infer station-specific sources or provide medical advice.
                </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    # 5. Expandable correlation analysis (Scatter + Heatmap)
    with st.expander("Pollutant–AQI relationship & correlation heatmap", expanded=False):
        r_val, n_pairs, reason = compute_safe_pearson(
            daily_df[selected_pollutant], daily_df["AQI"], min_pairs=_MIN_CORR_PAIRS
        )
        r_display = f"r = {r_val:.3f}" if r_val is not None else "r = N/A"
        st.markdown(
            f"**{p_meta.short_label} vs. Recorded AQI** — `{r_display}` · Paired valid days: `{n_pairs:,}`"
        )
        if r_val is None:
            st.caption(reason)
        else:
            st.plotly_chart(
                build_pollutant_aqi_scatter(
                    daily_df=daily_df,
                    pollutant_col=selected_pollutant,
                    label=p_meta.short_label,
                    unit=p_unit,
                    theme_mode=theme_mode,
                    height=320,
                ),
                width="stretch",
                config=PLOTLY_CHART_CONFIG,
            )
        st.caption(
            "Uses matching station-date observations only (rows missing either variable are excluded). "
            "Correlation measures linear association only — it does NOT establish causation or represent "
            "LightGBM model feature importance."
        )

        st.markdown('<div style="height: 12px;"></div>', unsafe_allow_html=True)
        st.markdown("**Pairwise correlation heatmap (AQI & 7 pollutants)**")
        corr_cols = ["AQI"] + POLLUTANT_COLUMNS
        corr_labels = ["AQI"] + [POLLUTANT_METADATA[c].short_label for c in POLLUTANT_COLUMNS]
        corr_mat, cnt_mat = compute_pairwise_correlation_matrices(
            daily_df, corr_cols, min_pairs=_MIN_CORR_PAIRS
        )
        st.plotly_chart(
            build_correlation_heatmap(
                corr_mat=corr_mat,
                cnt_mat=cnt_mat,
                labels=corr_labels,
                theme_mode=theme_mode,
                height=420,
            ),
            width="stretch",
            config=PLOTLY_CHART_CONFIG,
        )
        st.caption(
            f"Computed using pairwise valid observations (minimum {_MIN_CORR_PAIRS} paired days; "
            "constant-value or insufficient pairs are shown as N/A rather than zero). "
            "Hover any cell to inspect the exact paired day count."
        )

    # 6. CSV export (preserves missing values as empty/NaN)
    st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)
    export_df = daily_df[["Date", "city", "station_name", "AQI"] + POLLUTANT_COLUMNS].rename(
        columns={"city": "City", "station_name": "Station"}
    )
    export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
    st.download_button(
        label="Download filtered pollutant CSV",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name=f"pollutants_{selected_station}_{start_date}_{end_date}.csv",
        mime="text/csv",
        icon=":material/download:",
    )
