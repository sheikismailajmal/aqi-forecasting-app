"""Centralized theme-aware Plotly chart styling and figure builders."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from frontend.config import get_theme_tokens

PLOTLY_CHART_CONFIG: dict = {
    "displayModeBar": "hover",
    "displaylogo": False,
    "modeBarButtonsToRemove": [
        "pan2d",
        "select2d",
        "lasso2d",
        "autoScale2d",
        "hoverClosestCartesian",
        "hoverCompareCartesian",
        "toggleSpikelines",
    ],
}


def apply_base_chart_layout(
    fig: go.Figure,
    title: str = "",
    height: int = 340,
    theme_mode: str = "dark",
) -> go.Figure:
    """Apply centralized dark/light typography, tooltip, and surface tokens."""
    t = get_theme_tokens(theme_mode)
    fig.update_layout(
        template=t["plotly_template"],
        autosize=True,
        title={
            "text": title,
            "font": {"color": t["text"], "size": 15, "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"},
            "x": 0.0,
            "xanchor": "left",
        }
        if title
        else None,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": t["text_secondary"], "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif", "size": 12},
        margin={"l": 48, "r": 20, "t": 44 if title else 24, "b": 42},
        hovermode="x unified",
        hoverlabel={
            "bgcolor": t["chart_tooltip_bg"],
            "bordercolor": t["chart_tooltip_border"],
            "font": {
                "color": t["chart_tooltip_text"],
                "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
                "size": 12,
            },
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "x": 0.0,
            "bgcolor": "rgba(0,0,0,0)",
            "font": {"color": t["text_secondary"], "size": 12, "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"},
        },
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=t["border"],
        tickfont={"color": t["text_secondary"], "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif", "size": 11.5},
        title_font={"color": t["text_muted"], "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif", "size": 11.5},
        zeroline=False,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=t["chart_grid"],
        linecolor="rgba(0,0,0,0)",
        tickfont={"color": t["text_secondary"], "family": "IBM Plex Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace", "size": 11},
        title_font={"color": t["text_muted"], "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif", "size": 11.5},
        zeroline=False,
    )
    return fig


def build_forecast_context_figure(
    history_df: pd.DataFrame,
    snapshot: dict,
    theme_mode: str = "dark",
    height: int = 330,
) -> go.Figure:
    """
    Build a theme-aware historical AQI context chart with next-day forecast point.

    - Solid line for actual historical observations (connectgaps=False keeps
      missing calendar dates visibly empty — zero interpolation).
    - Subtle dashed connector from latest observation to forecast point.
    - Distinct diamond marker for the predicted next-day AQI colored by its
      CPCB category.
    """
    t = get_theme_tokens(theme_mode)
    fig = go.Figure()

    latest_date = pd.to_datetime(snapshot["latest_date"])
    forecast_date = pd.to_datetime(snapshot["forecast_date"])
    latest_aqi = float(snapshot["latest_aqi"])
    predicted_aqi = float(snapshot["predicted_aqi"])
    pred_color = str(snapshot["predicted_color"])
    pred_cat = str(snapshot["predicted_category"])

    # Alert threshold reference line (AQI > 200)
    fig.add_hline(
        y=200,
        line_dash="dot",
        line_width=1.2,
        line_color="#FF6600",
        opacity=0.65,
        annotation_text="Alert threshold (200)",
        annotation_position="top left",
        annotation_font={"size": 10.5, "color": t["text_muted"], "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"},
    )

    # Solid line for recorded historical AQI (missing dates stay blank gaps!)
    fig.add_trace(
        go.Scatter(
            x=history_df["Date"],
            y=history_df["AQI"],
            mode="lines+markers",
            name="Recorded AQI",
            connectgaps=False,
            line={"color": t["accent"], "width": 2.2},
            marker={"color": t["accent"], "size": 5},
            hovertemplate=(
                "<b>%{x|%Y-%m-%d}</b><br>"
                "Recorded AQI: <b>%{y:.1f}</b>"
                "<extra></extra>"
            ),
        )
    )

    # Dashed connector line between latest recorded point and forecast point
    fig.add_trace(
        go.Scatter(
            x=[latest_date, forecast_date],
            y=[latest_aqi, predicted_aqi],
            mode="lines",
            name="Forecast link",
            showlegend=False,
            line={"color": pred_color, "width": 2.0, "dash": "dash"},
            hoverinfo="skip",
        )
    )

    # Visually distinct next-day forecast marker
    delta = float(snapshot["predicted_delta"])
    delta_sign = "+" if delta > 0 else ""
    stroke_color = t["text"]
    fig.add_trace(
        go.Scatter(
            x=[forecast_date],
            y=[predicted_aqi],
            mode="markers",
            name="Next-day forecast",
            marker={
                "color": pred_color,
                "size": 13,
                "symbol": "diamond",
                "line": {"color": stroke_color, "width": 2},
            },
            hovertemplate=(
                f"<b>{forecast_date.strftime('%Y-%m-%d')} (Forecast)</b><br>"
                f"Predicted AQI: <b>{predicted_aqi:.1f}</b> ({pred_cat})<br>"
                f"Change vs {latest_date.strftime('%Y-%m-%d')}: {delta_sign}{delta:.1f}"
                "<extra></extra>"
            ),
        )
    )

    # Dynamic y-axis headroom including 200 threshold when helpful
    valid_vals = history_df["AQI"].dropna().tolist() + [latest_aqi, predicted_aqi]
    y_min = max(0, int(min(valid_vals) - 20) // 10 * 10)
    y_max = min(520, max(230, int(max(valid_vals) + 35)))

    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(
        title={"text": "Date (anchored to latest model-ready record)", "font": {"size": 11, "color": t["text_muted"]}},
        tickformat="%b %d",
    )
    fig.update_yaxes(
        range=[y_min, y_max],
        title={"text": "AQI (CPCB 0–500)", "font": {"size": 11, "color": t["text_muted"]}},
    )
    return fig


def build_historical_trend_figure(
    daily_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
    aggregation: str = "Daily",
    show_rolling: bool = True,
    theme_mode: str = "dark",
    height: int = 340,
) -> go.Figure:
    """Build theme-aware daily or monthly historical AQI trend chart."""
    t = get_theme_tokens(theme_mode)
    fig = go.Figure()

    for y_val, lbl, col in [(50, "Good", "#00B050"), (100, "Satisfactory", "#92D050"), (200, "Alert > 200", "#FF6600"), (300, "Poor", "#FF0000")]:
        fig.add_hline(
            y=y_val,
            line_dash="dot",
            line_width=1,
            line_color=col,
            opacity=0.42,
            annotation_text=lbl,
            annotation_position="top right",
            annotation_font={"size": 10, "color": t["text_muted"]},
        )

    if aggregation == "Monthly":
        fig.add_trace(
            go.Bar(
                x=monthly_df["Month"],
                y=monthly_df["mean_aqi"],
                name="Monthly mean AQI",
                marker_color=t["accent"],
                opacity=0.82,
                customdata=monthly_df[["valid_count", "calendar_days", "coverage_pct"]].to_numpy(),
                hovertemplate=(
                    "<b>%{x|%b %Y}</b><br>"
                    "Mean AQI: <b>%{y:.1f}</b><br>"
                    "Valid days: %{customdata[0]} / %{customdata[1]} (%{customdata[2]:.1f}%)"
                    "<extra></extra>"
                ),
            )
        )
        max_val = monthly_df["mean_aqi"].dropna().max() if not monthly_df["mean_aqi"].dropna().empty else 220
    else:
        fig.add_trace(
            go.Scatter(
                x=daily_df["Date"],
                y=daily_df["AQI"],
                mode="lines",
                name="Daily AQI",
                connectgaps=False,
                line={"color": t["accent"], "width": 1.6},
                hovertemplate="<b>%{x|%Y-%m-%d}</b><br>Recorded AQI: <b>%{y:.1f}</b><extra></extra>",
            )
        )
        if show_rolling:
            fig.add_trace(
                go.Scatter(
                    x=daily_df["Date"],
                    y=daily_df["rolling_7d"],
                    mode="lines",
                    name="7-day calendar avg (min 5 days)",
                    connectgaps=False,
                    line={"color": "#C79248" if theme_mode == "dark" else "#9E6A21", "width": 2.1},
                    hovertemplate="<b>%{x|%Y-%m-%d}</b><br>7-day avg: <b>%{y:.1f}</b><extra></extra>",
                )
            )
        max_val = daily_df["AQI"].dropna().max() if not daily_df["AQI"].dropna().empty else 220

    y_max = min(520, max(230, int(max_val + 40)))
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest")
    fig.update_yaxes(range=[0, y_max], title={"text": "AQI", "font": {"size": 11, "color": t["text_muted"]}})
    fig.update_xaxes(title={"text": "Month" if aggregation == "Monthly" else "Date", "font": {"size": 11, "color": t["text_muted"]}})
    return fig


def build_seasonal_pattern_figure(seasonal_df: pd.DataFrame, theme_mode: str = "dark", height: int = 300) -> go.Figure:
    """Build Jan–Dec average AQI bar chart with observation count tooltips."""
    t = get_theme_tokens(theme_mode)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=seasonal_df["month_name"],
            y=seasonal_df["mean_aqi"],
            marker_color=t["accent"],
            opacity=0.85,
            customdata=seasonal_df[["valid_count", "years_covered"]].to_numpy(),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Mean AQI: <b>%{y:.1f}</b><br>"
                "Observations: %{customdata[0]} across %{customdata[1]} year(s)"
                "<extra></extra>"
            ),
        )
    )
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(categoryorder="array", categoryarray=seasonal_df["month_name"].tolist())
    fig.update_yaxes(title={"text": "Mean recorded AQI", "font": {"size": 11, "color": t["text_muted"]}})
    return fig


def build_category_distribution_figure(dist_df: pd.DataFrame, theme_mode: str = "dark", height: int = 290) -> go.Figure:
    """Build official CPCB category distribution horizontal bar chart."""
    t = get_theme_tokens(theme_mode)
    ordered = dist_df.iloc[::-1].copy()
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=ordered["category"],
            x=ordered["percent"],
            orientation="h",
            marker_color=ordered["color"],
            text=[f"{r['percent']:.1f}% ({int(r['count'])})" for _, r in ordered.iterrows()],
            textposition="outside",
            cliponaxis=False,
            textfont={"size": 11.5, "color": t["text_secondary"]},
            customdata=ordered[["count"]].to_numpy(),
            hovertemplate="<b>%{y}</b><br>%{x:.2f}% (%{customdata[0]} valid days)<extra></extra>",
        )
    )
    max_pct = float(ordered["percent"].max()) if not ordered.empty else 100.0
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest", margin={"l": 135, "r": 76, "t": 16, "b": 34})
    fig.update_xaxes(
        range=[0, max(20, min(115, max_pct * 1.28))],
        showgrid=True,
        gridcolor=t["chart_grid"],
        title={"text": "% of valid recorded observations", "font": {"size": 11, "color": t["text_muted"]}},
    )
    fig.update_yaxes(showgrid=False)
    return fig


def build_station_comparison_figure(
    hist_df: pd.DataFrame,
    station_ids: list[str],
    start_date,
    end_date,
    aggregation: str = "Monthly",
    theme_mode: str = "dark",
    height: int = 320,
) -> go.Figure:
    """Build a readable multi-station comparison line chart (caller limits selection count)."""
    palette = ["#9BB1C1", "#C4A484", "#8EA89B", "#B0A1B5"] if theme_mode == "dark" else ["#526D80", "#9A6B4A", "#567567", "#7A6382"]
    t = get_theme_tokens(theme_mode)
    start_ts = pd.Timestamp(start_date).normalize()
    end_ts = pd.Timestamp(end_date).normalize()
    fig = go.Figure()

    for idx, sid in enumerate(station_ids):
        sub = hist_df[
            (hist_df["station_id"] == sid)
            & (hist_df["Date"] >= start_ts)
            & (hist_df["Date"] <= end_ts)
        ].copy()
        if sub.empty:
            continue
        label = f"{sub['station_name'].iloc[0]}, {sub['city'].iloc[0]}"
        color = palette[idx % len(palette)]
        if aggregation == "Monthly":
            sub["Month"] = sub["Date"].dt.to_period("M").dt.to_timestamp()
            m = sub.groupby("Month").agg(mean_aqi=("AQI", "mean"), valid_count=("AQI", "count")).reset_index()
            m = m[m["valid_count"] > 0]
            fig.add_trace(
                go.Scatter(
                    x=m["Month"],
                    y=m["mean_aqi"].round(1),
                    mode="lines+markers",
                    name=label,
                    line={"color": color, "width": 2},
                    marker={"size": 5},
                    customdata=m[["valid_count"]].to_numpy(),
                    hovertemplate=f"<b>{label}</b><br>%{{x|%b %Y}}: <b>%{{y:.1f}}</b> (%{{customdata[0]}} days)<extra></extra>",
                )
            )
        else:
            full_idx = pd.date_range(start=start_ts, end=end_ts, freq="D")
            d = sub[["Date", "AQI"]].set_index("Date").reindex(full_idx).rename_axis("Date").reset_index()
            fig.add_trace(
                go.Scatter(
                    x=d["Date"],
                    y=d["AQI"],
                    mode="lines",
                    name=label,
                    connectgaps=False,
                    line={"color": color, "width": 1.6},
                    hovertemplate=f"<b>{label}</b><br>%{{x|%Y-%m-%d}}: <b>%{{y:.1f}}</b><extra></extra>",
                )
            )

    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest")
    fig.update_yaxes(title={"text": "AQI", "font": {"size": 11, "color": t["text_muted"]}})
    return fig


def build_pollutant_trend_figure(
    daily_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
    pollutant_col: str,
    label: str,
    unit: str,
    aggregation: str = "Daily",
    theme_mode: str = "dark",
    height: int = 330,
) -> go.Figure:
    """Build theme-aware daily or monthly pollutant concentration chart (gaps preserved)."""
    t = get_theme_tokens(theme_mode)
    fig = go.Figure()

    if aggregation == "Monthly":
        fig.add_trace(
            go.Bar(
                x=monthly_df["Month"],
                y=monthly_df["mean_val"],
                name=f"Monthly mean {label}",
                marker_color=t["accent"],
                opacity=0.84,
                customdata=monthly_df[["valid_count", "calendar_days", "coverage_pct"]].to_numpy(),
                hovertemplate=(
                    "<b>%{x|%b %Y}</b><br>"
                    f"Mean {label}: <b>%{{y:.2f}} {unit}</b><br>"
                    "Valid days: %{customdata[0]} / %{customdata[1]} (%{customdata[2]:.1f}%)"
                    "<extra></extra>"
                ),
            )
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=daily_df["Date"],
                y=daily_df[pollutant_col],
                mode="lines",
                name=label,
                connectgaps=False,
                line={"color": t["accent"], "width": 1.8},
                hovertemplate=(
                    "<b>%{x|%Y-%m-%d}</b><br>"
                    f"{label}: <b>%{{y:.2f}} {unit}</b>"
                    "<extra></extra>"
                ),
            )
        )

    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(title={"text": "Month" if aggregation == "Monthly" else "Date", "font": {"size": 11, "color": t["text_muted"]}})
    fig.update_yaxes(title={"text": f"{label} ({unit})", "font": {"size": 11, "color": t["text_muted"]}})
    return fig


def build_pollutant_aqi_scatter(
    daily_df: pd.DataFrame,
    pollutant_col: str,
    label: str,
    unit: str,
    theme_mode: str = "dark",
    height: int = 330,
) -> go.Figure:
    """Build paired pollutant vs. recorded AQI scatter plot (excludes NaN pairs)."""
    t = get_theme_tokens(theme_mode)
    paired = daily_df[["Date", pollutant_col, "AQI"]].dropna().copy()
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=paired[pollutant_col],
            y=paired["AQI"],
            mode="markers",
            name="Matched daily pairs",
            marker={
                "color": t["accent"],
                "size": 6.5,
                "opacity": 0.65,
                "line": {"width": 0.5, "color": t["surface"]},
            },
            customdata=paired["Date"].dt.strftime("%Y-%m-%d"),
            hovertemplate=(
                "<b>%{customdata}</b><br>"
                f"{label}: <b>%{{x:.2f}} {unit}</b><br>"
                "Recorded AQI: <b>%{y:.1f}</b>"
                "<extra></extra>"
            ),
        )
    )
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest")
    fig.update_xaxes(
        showgrid=True,
        gridcolor=t["chart_grid"],
        title={"text": f"{label} ({unit})", "font": {"size": 11, "color": t["text_muted"]}},
    )
    fig.update_yaxes(
        title={"text": "Recorded AQI (CPCB)", "font": {"size": 11, "color": t["text_muted"]}},
    )
    return fig


def build_correlation_heatmap(
    corr_mat: pd.DataFrame,
    cnt_mat: pd.DataFrame,
    labels: list[str],
    theme_mode: str = "dark",
    height: int = 440,
) -> go.Figure:
    """Build a diverging (-1 to +1) pairwise correlation heatmap showing N/A for undefined cells."""
    t = get_theme_tokens(theme_mode)
    z_vals = corr_mat.to_numpy(dtype=float)
    n_vals = cnt_mat.to_numpy(dtype=int)

    text_vals = []
    hover_vals = []
    for i in range(z_vals.shape[0]):
        row_t = []
        row_h = []
        for j in range(z_vals.shape[1]):
            v = z_vals[i, j]
            n = n_vals[i, j]
            if pd.isna(v):
                row_t.append("N/A")
                row_h.append(f"{labels[i]} vs {labels[j]}<br>r: N/A (undefined)<br>Paired days: {n}")
            else:
                row_t.append(f"{v:.2f}")
                row_h.append(f"{labels[i]} vs {labels[j]}<br>Pearson r: <b>{v:.3f}</b><br>Paired days: {n}")
        text_vals.append(row_t)
        hover_vals.append(row_h)

    colorscale = (
        [[0.0, "#9E6D61"], [0.5, "#222528"], [1.0, "#8DA8BA"]]
        if theme_mode == "dark"
        else [[0.0, "#A06253"], [0.5, "#F3F3F0"], [1.0, "#526D80"]]
    )

    fig = go.Figure(
        go.Heatmap(
            z=z_vals,
            x=labels,
            y=labels,
            zmin=-1.0,
            zmax=1.0,
            zmid=0.0,
            colorscale=colorscale,
            text=text_vals,
            texttemplate="%{text}",
            textfont={"size": 11, "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"},
            customdata=hover_vals,
            hovertemplate="%{customdata}<extra></extra>",
            colorbar={
                "title": {"text": "r", "font": {"color": t["text_secondary"], "family": "IBM Plex Sans, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"}},
                "tickfont": {"color": t["text_secondary"], "family": "IBM Plex Mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace", "size": 10.5},
                "outlinecolor": t["border"],
                "outlinewidth": 1,
            },
            xgap=2,
            ygap=2,
        )
    )
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(
        hovermode="closest",
        margin={"l": 72, "r": 24, "t": 24, "b": 64},
    )
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(showgrid=False)
    return fig


def build_model_comparison_figure(
    comp_df: pd.DataFrame,
    metric_col: str,
    metric_label: str,
    lower_is_better: bool = True,
    theme_mode: str = "dark",
    height: int = 270,
) -> go.Figure:
    """Build horizontal bar chart comparing models, highlighting LightGBM."""
    t = get_theme_tokens(theme_mode)
    df = comp_df.copy().sort_values(metric_col, ascending=not lower_is_better)
    muted_bar = t["muted_bar"]
    colors = [
        t["accent"] if "lightgbm" in str(m).lower() else muted_bar
        for m in df["Model"]
    ]
    fmt = ".4f" if metric_col == "R2" else ".2f"
    suffix = "%" if "Acc" in metric_col else ""

    fig = go.Figure(
        go.Bar(
            y=df["Model"],
            x=df[metric_col],
            orientation="h",
            marker_color=colors,
            text=[f"{v:{fmt}}{suffix}" for v in df[metric_col]],
            textposition="outside",
            cliponaxis=False,
            textfont={"size": 12, "color": t["text"]},
            hovertemplate=f"<b>%{{y}}</b><br>{metric_label}: <b>%{{x:{fmt}}}{suffix}</b><extra></extra>",
        )
    )
    max_x = float(df[metric_col].max()) if not df.empty else 1.0
    direction_txt = "lower is better" if lower_is_better else "higher is better"
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest", margin={"l": 165, "r": 76, "t": 18, "b": 38})
    fig.update_xaxes(
        range=[0, max_x * 1.24],
        showgrid=True,
        gridcolor=t["chart_grid"],
        title={"text": f"{metric_label} ({direction_txt})", "font": {"size": 11, "color": t["text_muted"]}},
    )
    fig.update_yaxes(showgrid=False)
    return fig


def build_station_performance_figure(
    st_df: pd.DataFrame,
    metric_col: str,
    metric_label: str,
    lower_is_better: bool = True,
    selected_station_id: str | None = None,
    theme_mode: str = "dark",
    height: int = 360,
) -> go.Figure:
    """Build interactive station-wise performance horizontal bar chart."""
    t = get_theme_tokens(theme_mode)
    df = st_df.copy().sort_values(metric_col, ascending=not lower_is_better)
    muted_bar = t["muted_bar"]
    colors = [
        t["accent"] if (selected_station_id and str(sid) == selected_station_id) else muted_bar
        for sid in df["Station"]
    ]
    fmt = ".4f" if metric_col == "R2" else ".2f"
    suffix = "%" if "Acc" in metric_col else ""

    fig = go.Figure(
        go.Bar(
            y=df["display_name"],
            x=df[metric_col],
            orientation="h",
            marker_color=colors,
            text=[f"{v:{fmt}}{suffix}" for v in df[metric_col]],
            textposition="outside",
            cliponaxis=False,
            textfont={"size": 11.5, "color": t["text_secondary"]},
            customdata=df[["Days"]].to_numpy(),
            hovertemplate=(
                f"<b>%{{y}}</b><br>"
                f"{metric_label}: <b>%{{x:{fmt}}}{suffix}</b><br>"
                f"Evaluation days: %{{customdata[0]}}"
                f"<extra></extra>"
            ),
        )
    )
    max_x = float(df[metric_col].max()) if not df.empty else 1.0
    direction_txt = "lower is better" if lower_is_better else "higher is better"
    apply_base_chart_layout(fig, height=height, theme_mode=theme_mode)
    fig.update_layout(hovermode="closest", margin={"l": 195, "r": 76, "t": 18, "b": 38})
    fig.update_xaxes(
        range=[0, max_x * 1.24],
        showgrid=True,
        gridcolor=t["chart_grid"],
        title={"text": f"{metric_label} ({direction_txt})", "font": {"size": 11, "color": t["text_muted"]}},
    )
    fig.update_yaxes(showgrid=False)
    return fig
