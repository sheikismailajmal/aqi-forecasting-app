"""Interactive PyDeck geospatial monitoring network map builder."""

from __future__ import annotations

import pandas as pd
import pydeck as pdk

from frontend.config import BASEMAP_STYLES, get_theme_tokens

INDIA_VIEW_LAT = 18.8
INDIA_VIEW_LON = 79.8
INDIA_VIEW_ZOOM = 3.25

PRECISION_LABELS = {
    "station": "Station-level coordinates",
    "station_approx": "Approximate station coordinates",
    "locality_approx": "Approximate locality coordinates",
}


def hex_to_rgb(hex_color: str) -> list[int]:
    """Convert a #RRGGBB hex string into an [R, G, B] integer list."""
    h = hex_color.lstrip("#")
    return [int(h[i : i + 2], 16) for i in (0, 2, 4)]


def build_monitoring_map(
    snapshots: pd.DataFrame,
    selected_station: str,
    mode: str = "recorded",
    theme_mode: str = "dark",
) -> pdk.Deck:
    """
    Build a theme-aware PyDeck point map of the 10 individual monitoring stations.

    No interpolation, heatmaps, or implied nationwide coverage — strictly discrete
    station markers colored by official CPCB categories.
    """
    is_forecast = mode.lower().startswith("forecast")
    t = get_theme_tokens(theme_mode)

    plot_df = snapshots.dropna(subset=["lat", "lon"]).copy()
    aqi_col = "predicted_aqi" if is_forecast else "latest_aqi"
    cat_col = "predicted_category" if is_forecast else "recorded_category"
    color_col = "predicted_color" if is_forecast else "recorded_color"
    date_col = "forecast_date" if is_forecast else "latest_date"
    mode_label = "Forecast AQI" if is_forecast else "Recorded AQI"
    date_label = "Forecast date" if is_forecast else "Observation date"

    plot_df["display_aqi"] = plot_df[aqi_col].map(lambda v: f"{v:.1f}")
    plot_df["display_category"] = plot_df[cat_col]
    plot_df["display_date"] = plot_df[date_col]
    plot_df["mode_label"] = mode_label
    plot_df["date_label"] = date_label
    plot_df["is_selected"] = plot_df["station_id"] == selected_station
    plot_df["alert_line"] = plot_df.apply(
        lambda r: (
            " · High-pollution alert (> 200)"
            if (is_forecast and r["high_pollution_alert"])
            else (" · > 200" if (not is_forecast and r["latest_aqi"] > 200) else "")
        ),
        axis=1,
    )
    plot_df["precision_note"] = plot_df["coord_precision"].map(
        lambda p: PRECISION_LABELS.get(p, "Unverified")
    )

    stroke_rgb = hex_to_rgb(t["text"])
    accent_rgb = hex_to_rgb(t["accent"])

    plot_df["fill_color"] = plot_df[color_col].map(lambda c: hex_to_rgb(c) + [235])
    plot_df["line_color"] = plot_df["is_selected"].map(
        lambda sel: (stroke_rgb + [255]) if sel else (stroke_rgb + [150])
    )
    plot_df["radius_px"] = plot_df["is_selected"].map(lambda sel: 9 if sel else 6.5)
    plot_df["line_width"] = plot_df["is_selected"].map(lambda sel: 2.0 if sel else 1.2)

    # Subtle outer ring exclusively for the currently selected monitoring station
    selected_df = plot_df[plot_df["is_selected"]].copy()
    selected_ring = pdk.Layer(
        "ScatterplotLayer",
        data=selected_df,
        id="selected_ring_layer",
        get_position=["lon", "lat"],
        get_radius=13,
        radius_units="pixels",
        radius_min_pixels=12,
        radius_max_pixels=16,
        filled=True,
        get_fill_color=accent_rgb + [20],
        stroked=True,
        get_line_color=accent_rgb + [185],
        line_width_units="pixels",
        get_line_width=1.5,
        pickable=False,
    )

    stations_layer = pdk.Layer(
        "ScatterplotLayer",
        data=plot_df,
        id="stations_layer",
        get_position=["lon", "lat"],
        get_radius="radius_px",
        radius_units="pixels",
        radius_min_pixels=5,
        radius_max_pixels=12,
        filled=True,
        get_fill_color="fill_color",
        stroked=True,
        get_line_color="line_color",
        line_width_units="pixels",
        get_line_width="line_width",
        pickable=True,
        auto_highlight=True,
        highlight_color=accent_rgb + [120],
    )

    tooltip_bg = t["chart_tooltip_bg"]
    tooltip_fg = t["chart_tooltip_text"]
    tooltip_sub = t["text_secondary"]
    tooltip_border = t["chart_tooltip_border"]

    tooltip = {
        "html": (
            f"<div style='font-family:IBM Plex Sans,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;padding:2px 0;'>"
            f"<div style='font-weight:600;font-size:13px;color:{tooltip_fg};margin-bottom:3px;'>"
            "{station_name}</div>"
            f"<div style='font-size:11.5px;color:{tooltip_sub};margin-bottom:6px;'>"
            "{city}</div>"
            f"<div style='font-size:12.5px;color:{tooltip_fg};font-variant-numeric:tabular-nums;'>"
            "{mode_label}: <b>{display_aqi}</b> · {display_category}{alert_line}</div>"
            f"<div style='font-size:11px;color:{tooltip_sub};margin-top:4px;font-variant-numeric:tabular-nums;'>"
            "{date_label}: {display_date}</div>"
            f"<div style='font-size:10.5px;color:{tooltip_sub};margin-top:2px;'>"
            "{precision_note}</div>"
            "</div>"
        ),
        "style": {
            "backgroundColor": tooltip_bg,
            "color": tooltip_fg,
            "border": f"1px solid {tooltip_border}",
            "borderRadius": "8px",
            "padding": "10px 12px",
            "boxShadow": "0 4px 12px rgba(0,0,0,0.12)",
        },
    }

    map_style = BASEMAP_STYLES.get(theme_mode, BASEMAP_STYLES["dark"])

    return pdk.Deck(
        map_style=map_style,
        initial_view_state=pdk.ViewState(
            latitude=INDIA_VIEW_LAT,
            longitude=INDIA_VIEW_LON,
            zoom=INDIA_VIEW_ZOOM,
            min_zoom=2.8,
            max_zoom=14.0,
            pitch=0,
            bearing=0,
        ),
        layers=[selected_ring, stations_layer],
        tooltip=tooltip,
    )
