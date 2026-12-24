"""Historical Trends and Exploratory Data Analysis page (Phase 5)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from frontend.charts import (
    PLOTLY_CHART_CONFIG,
    build_category_distribution_figure,
    build_historical_trend_figure,
    build_seasonal_pattern_figure,
    build_station_comparison_figure,
)
from frontend.components import (
    render_page_header,
    render_stat_card,
    render_themed_table,
)
from frontend.data_loader import (
    aggregate_monthly_aqi,
    compute_category_distribution,
    compute_seasonal_monthly_pattern,
    compute_station_comparison,
    get_cached_historical_aqi,
    get_filtered_historical_series,
    get_station_valid_date_bounds,
)

_PRESETS: dict[str, int | None] = {
    "30d": 30,
    "90d": 90,
    "1y": 365,
    "All": None,
}
_MAX_COMPARE_STATIONS = 4
_ROLLING_MIN_PERIODS = 5


def render(theme_mode: str = "dark") -> None:
    try:
        hist_df, source_name, is_full_archive = get_cached_historical_aqi()
    except Exception as exc:
        render_page_header(title="Historical Trends")
        st.error(f"Could not load historical AQI data: {exc}")
        return

    if hist_df.empty:
        render_page_header(title="Historical Trends")
        st.warning("No historical AQI records are available.")
        return

    # Build ordered station list (10 modeled first, then 4 historical-only)
    meta = (
        hist_df[["station_id", "station_name", "city", "is_modeled"]]
        .drop_duplicates(subset=["station_id"])
        .sort_values(["is_modeled", "city", "station_name"], ascending=[False, True, True])
    )
    station_ids = meta["station_id"].tolist()
    modeled_ids = meta[meta["is_modeled"]]["station_id"].tolist()
    label_by_id = {
        r["station_id"]: (
            f"{r['station_name']}, {r['city']}"
            if r["is_modeled"]
            else f"{r['station_name']}, {r['city']} (Historical only)"
        )
        for _, r in meta.iterrows()
    }

    render_page_header(
        title="Historical Trends",
        description="Explore recorded daily AQI patterns, seasonal profiles, and station coverage.",
    )

    # Sync canonical station key safely (preserve Overview/Forecast selection if modeled)
    default_sid = st.session_state.get("selected_station", station_ids[0])
    if "trends_station_id" not in st.session_state or st.session_state["trends_station_id"] not in station_ids:
        st.session_state["trends_station_id"] = default_sid if default_sid in station_ids else station_ids[0]
    elif default_sid in modeled_ids and st.session_state.get("_trends_last_shared") != default_sid:
        st.session_state["trends_station_id"] = default_sid
    st.session_state["_trends_last_shared"] = st.session_state.get("selected_station")

    st.session_state["trends_station_select"] = st.session_state["trends_station_id"]

    def _on_trends_station_change() -> None:
        chosen = st.session_state["trends_station_select"]
        st.session_state["trends_station_id"] = chosen
        if chosen in modeled_ids:
            st.session_state["selected_station"] = chosen
            st.session_state["_trends_last_shared"] = chosen

    # Single-row primary toolbar (secondary date/rolling controls inside popover)
    f1, f2, f3, f4 = st.columns([1.45, 1.15, 0.95, 0.6], vertical_alignment="bottom")
    with f1:
        selected_station = st.selectbox(
            "Monitoring station",
            options=station_ids,
            format_func=lambda sid: label_by_id[sid],
            key="trends_station_select",
            on_change=_on_trends_station_change,
        )
    with f2:
        preset_label = st.segmented_control(
            "Quick range",
            options=list(_PRESETS.keys()),
            default="1y",
            key="trends_preset",
            width="stretch",
        )
    with f3:
        aggregation = st.segmented_control(
            "Aggregation",
            options=["Daily", "Monthly"],
            default="Daily",
            key="trends_aggregation",
            width="stretch",
        )
    active_agg = aggregation or "Daily"
    active_preset = preset_label or "1y"

    min_valid, max_valid = get_station_valid_date_bounds(hist_df, selected_station)
    if min_valid is None or max_valid is None:
        st.warning("This station has no valid recorded AQI observations.")
        return

    # Anchor relative presets to the station's latest valid observation date
    preset_days = _PRESETS[active_preset]
    if preset_days is None:
        preset_start = min_valid
    else:
        preset_start = max(min_valid, (pd.Timestamp(max_valid) - pd.Timedelta(days=preset_days - 1)).date())

    # Reset manual date inputs when station/preset changes OR widget keys were cleared on page navigation
    sig = f"{selected_station}|{active_preset}"
    if (
        st.session_state.get("_trends_date_sig") != sig
        or "trends_start_date" not in st.session_state
        or "trends_end_date" not in st.session_state
    ):
        st.session_state["trends_start_date"] = preset_start
        st.session_state["trends_end_date"] = max_valid
        st.session_state["_trends_date_sig"] = sig

    with f4:
        with st.popover("Filters", width="stretch"):
            start_date = st.date_input(
                "Start date",
                min_value=min_valid,
                max_value=max_valid,
                key="trends_start_date",
            )
            end_date = st.date_input(
                "End date",
                min_value=min_valid,
                max_value=max_valid,
                key="trends_end_date",
            )
            show_rolling = st.toggle(
                "Show 7-day calendar average",
                value=True,
                disabled=(active_agg == "Monthly"),
                key="trends_show_rolling",
            )

    st.markdown(
        f'<p class="aq-popover-hint">Showing {start_date} &rarr; {end_date} ({active_preset})</p>',
        unsafe_allow_html=True,
    )

    if start_date > end_date:
        st.warning("Start date must be on or before end date. Adjust the date controls above.")
        return

    daily_df, stats = get_filtered_historical_series(
        hist_df, selected_station, start_date, end_date, rolling_min_periods=_ROLLING_MIN_PERIODS
    )

    # Small statistics row
    s1, s2, s3, s4 = st.columns(4, gap="medium")
    with s1:
        render_stat_card("Mean AQI", f"{stats['mean']:.1f}" if stats["mean"] is not None else "—")
    with s2:
        render_stat_card("Maximum AQI", f"{stats['max']:.1f}" if stats["max"] is not None else "—")
    with s3:
        render_stat_card("Minimum AQI", f"{stats['min']:.1f}" if stats["min"] is not None else "—")
    with s4:
        render_stat_card(
            "Valid observations",
            f"{stats['valid_count']:,}",
            sub=f"{stats['coverage_pct']:.1f}% of {stats['calendar_days']:,} days",
        )

    if stats["valid_count"] == 0:
        st.info("No valid recorded AQI observations fall inside the selected date range.")
        return

    # Primary historical AQI trend chart
    monthly_df = aggregate_monthly_aqi(daily_df)
    fig = build_historical_trend_figure(
        daily_df=daily_df,
        monthly_df=monthly_df,
        aggregation=active_agg,
        show_rolling=show_rolling,
        theme_mode=theme_mode,
        height=350,
    )
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CHART_CONFIG)

    if active_agg == "Daily":
        missing = stats["calendar_days"] - stats["valid_count"]
        roll_note = (
            f"7-day moving average uses a true 7-calendar-day window requiring at least {_ROLLING_MIN_PERIODS} valid days."
            if show_rolling
            else "7-day moving average hidden."
        )
        st.caption(
            f"Missing dates ({missing:,} day(s)) remain blank gaps (never treated as zero or interpolated). {roll_note}"
        )
    else:
        st.caption(
            "Monthly bars show the arithmetic mean of valid daily AQI observations only "
            "and do not represent official monthly CPCB AQI categories. Hover for valid day counts."
        )

    # Secondary analytical sections inside calm tabs
    tab_season, tab_cat, tab_cmp = st.tabs(
        ["Seasonal Pattern", "Category Distribution", "Station Comparison"]
    )

    with tab_season:
        seasonal_df = compute_seasonal_monthly_pattern(daily_df)
        st.plotly_chart(
            build_seasonal_pattern_figure(seasonal_df, theme_mode=theme_mode, height=290),
            width="stretch",
            config=PLOTLY_CHART_CONFIG,
        )
        st.caption(
            "Average recorded AQI by calendar month across the selected period. "
            "Uneven coverage and incomplete years can affect seasonal comparisons; no causal claims are implied."
        )

    with tab_cat:
        dist_df = compute_category_distribution(daily_df)
        st.plotly_chart(
            build_category_distribution_figure(dist_df, theme_mode=theme_mode, height=290),
            width="stretch",
            config=PLOTLY_CHART_CONFIG,
        )
        st.caption(
            f"Percentages use valid recorded observations ({stats['valid_count']:,} days) as the denominator; "
            "missing dates are excluded from classification."
        )

    with tab_cmp:
        default_cmp = [selected_station]
        if "anandvihar" in station_ids and "anandvihar" != selected_station:
            default_cmp.append("anandvihar")
        cmp_ids = st.multiselect(
            f"Select up to {_MAX_COMPARE_STATIONS} stations to compare ({start_date} to {end_date})",
            options=station_ids,
            default=default_cmp,
            max_selections=_MAX_COMPARE_STATIONS,
            format_func=lambda sid: label_by_id[sid],
            key="trends_compare_stations",
        )
        if cmp_ids:
            cmp_df = compute_station_comparison(hist_df, cmp_ids, start_date, end_date)
            cmp_rows = [
                [
                    str(r["station_name"]),
                    str(r["city"]),
                    str(r["type"]),
                    f"{float(r['mean_aqi']):.1f}" if pd.notna(r["mean_aqi"]) else "N/A",
                    f"{int(r['valid_observations']):,}",
                    f"{int(r['calendar_days']):,}",
                    f"{float(r['coverage_pct']):.1f}%",
                ]
                for _, r in cmp_df.iterrows()
            ]
            render_themed_table(
                headers=["Station", "City", "Dataset", "Mean AQI", "Valid Days", "Calendar Days", "Coverage"],
                rows=cmp_rows,
                align=["left", "left", "left", "right", "right", "right", "right"],
            )

            if st.checkbox("Show comparison line chart", value=True, key="trends_show_cmp_chart"):
                st.plotly_chart(
                    build_station_comparison_figure(
                        hist_df=hist_df,
                        station_ids=cmp_ids,
                        start_date=start_date,
                        end_date=end_date,
                        aggregation=active_agg,
                        theme_mode=theme_mode,
                        height=310,
                    ),
                    width="stretch",
                    config=PLOTLY_CHART_CONFIG,
                )
            st.caption(
                "Stations have different observation coverage over the same interval. "
                "Individual monitoring stations do not represent entire cities."
            )
        else:
            st.info("Select at least one monitoring station to compare.")

    # CSV download of filtered historical observations (read-only export)
    st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)
    export_df = daily_df[["Date", "city", "station_name", "AQI"]].rename(
        columns={"city": "City", "station_name": "Station"}
    )
    export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered AQI CSV",
        data=csv_bytes,
        file_name=f"aqi_history_{selected_station}_{start_date}_{end_date}.csv",
        mime="text/csv",
        icon=":material/download:",
    )
