"""Overview page: real Phase 2 hero/health binding + Phase 3 interactive PyDeck map."""

from __future__ import annotations

import html
import pandas as pd
import streamlit as st

from frontend.components import (
    render_health_outlook,
    render_hero_section,
    render_map_legend_caption,
    render_page_header,
    render_themed_table,
)
from frontend.config import BASEMAP_ATTRIBUTION
from frontend.data_loader import get_all_station_snapshots
from frontend.map_view import build_monitoring_map


def render(theme_mode: str = "dark") -> None:
    try:
        snapshots = get_all_station_snapshots()
    except Exception as exc:
        render_page_header(title="Overview")
        st.error(f"Could not load station snapshot data from the backend: {exc}")
        return

    if snapshots.empty:
        render_page_header(title="Overview")
        st.warning("No station snapshot data could be loaded from the backend dataset.")
        return

    station_ids = snapshots["station_id"].tolist()
    label_by_id = {
        row["station_id"]: f"{row['station_name']}, {row['city']}"
        for _, row in snapshots.iterrows()
    }
    newest_date = str(snapshots["latest_date"].max())

    # Synchronize canonical station key & pending map clicks BEFORE selectbox
    pending_station = st.session_state.pop("_pending_map_station", None)
    if pending_station in station_ids:
        st.session_state["selected_station"] = pending_station

    if (
        "selected_station" not in st.session_state
        or st.session_state["selected_station"] not in station_ids
    ):
        st.session_state["selected_station"] = station_ids[0]

    st.session_state["overview_station_select"] = st.session_state["selected_station"]

    def _sync_from_overview() -> None:
        st.session_state["selected_station"] = st.session_state["overview_station_select"]

    # Single calm header row with inline station selector
    head_col, sel_col = st.columns([2.2, 1.0], vertical_alignment="center")
    with head_col:
        render_page_header(title="Overview")
    with sel_col:
        selected_station = st.selectbox(
            "Station",
            options=station_ids,
            format_func=lambda sid: label_by_id[sid],
            label_visibility="collapsed",
            key="overview_station_select",
            on_change=_sync_from_overview,
        )

    current_row = snapshots[snapshots["station_id"] == selected_station].iloc[0].to_dict()

    # Dominant atmospheric hero section bound to real backend data
    render_hero_section(current_row)

    # Spacious two-column lower row: interactive PyDeck map + real health outlook
    map_col, health_col = st.columns([1.4, 1.0], gap="large")

    with map_col:
        title_col, toggle_col = st.columns([1.2, 1.0], vertical_alignment="center")
        with title_col:
            st.markdown(
                '<p class="aq-section-title">Monitoring network</p>'
                '<p class="aq-section-sub" style="margin-bottom:8px;">10 monitoring stations</p>',
                unsafe_allow_html=True,
            )
        with toggle_col:
            map_mode = st.segmented_control(
                "Map layer",
                options=["Recorded", "Forecast"],
                default="Recorded",
                label_visibility="collapsed",
                key="overview_map_mode",
                width="stretch",
            )
        active_mode = map_mode or "Recorded"

        try:
            deck = build_monitoring_map(
                snapshots=snapshots,
                selected_station=selected_station,
                mode=active_mode,
                theme_mode=theme_mode,
            )
            chart_event = st.pydeck_chart(
                deck,
                width="stretch",
                height=340,
                selection_mode="single-object",
                on_select="rerun",
                key="overview_network_map",
            )
            # Safely sync native marker click to station selector without ping-pong loops
            selection = getattr(chart_event, "selection", None)
            if selection is not None:
                objects = getattr(selection, "objects", None) or {}
                clicked_list = objects.get("stations_layer") if isinstance(objects, dict) else None
                if clicked_list:
                    clicked_id = clicked_list[0].get("station_id")
                    prev_click = st.session_state.get("_last_map_click_id")
                    if (
                        clicked_id in station_ids
                        and clicked_id != prev_click
                    ):
                        st.session_state["_last_map_click_id"] = clicked_id
                        if clicked_id != selected_station:
                            st.session_state["_pending_map_station"] = clicked_id
                            st.rerun()
                else:
                    st.session_state.pop("_last_map_click_id", None)
        except Exception as exc:  # pragma: no cover - defensive fallback
            st.warning(
                "Interactive map could not be rendered in this environment. "
                f"You can still select any station using the dropdown above. ({exc})"
            )

        render_map_legend_caption(BASEMAP_ATTRIBUTION)

    with health_col:
        render_health_outlook(current_row, newest_dataset_date=newest_date)

    # Compact all-station snapshot leaderboard (sorted highest forecast AQI first)
    st.markdown(
        '<p class="aq-section-title" style="margin-top:28px;">All stations at a glance</p>'
        '<p class="aq-section-sub" style="margin-bottom:10px;">'
        "Latest recorded and next-day forecast snapshots across all 10 modeled stations.</p>",
        unsafe_allow_html=True,
    )
    newest_ts = pd.Timestamp(newest_date)
    ranked = snapshots.sort_values("predicted_aqi", ascending=False).reset_index(drop=True)
    active_idx = None
    strip_rows = []
    for idx, r in ranked.iterrows():
        if r["station_id"] == selected_station:
            active_idx = idx
        d = float(r["predicted_delta"])
        if abs(d) < 0.05:
            d = 0.0
        sign = "+" if d > 0 else ""
        glyph = "&uarr;" if d > 0.05 else ("&darr;" if d < -0.05 else "&rarr;")
        age_days = (newest_ts - pd.Timestamp(r["latest_date"])).days
        badges = []
        if bool(r["high_pollution_alert"]):
            badges.append('<span class="aq-badge-alert">Alert &gt; 200</span>')
        if age_days > 30:
            lbl_dt = pd.Timestamp(r["latest_date"]).strftime("%b %Y")
            badges.append(f'<span class="aq-badge-muted">Lagging &middot; {html.escape(lbl_dt)}</span>')
        status_html = " ".join(badges) if badges else '<span style="color:var(--aq-muted);font-size:12px;">Normal</span>'
        strip_rows.append(
            [
                f"{r['station_name']}, {r['city']}",
                f"{float(r['latest_aqi']):.1f}",
                f"{float(r['predicted_aqi']):.1f}",
                f"{glyph} {sign}{d:.1f}",
                status_html,
                str(r["latest_date"]),
            ]
        )
    render_themed_table(
        headers=["Station", "Recorded", "Forecast", "Change", "Status", "Latest Date"],
        rows=strip_rows,
        align=["left", "right", "right", "right", "left", "left"],
        highlight_row_index=active_idx,
        raw_html_cols={3, 4},
    )
