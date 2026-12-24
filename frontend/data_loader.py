"""Cached wrapper layer around the unmodified predictor.py backend."""

from __future__ import annotations

import calendar
import pandas as pd
import streamlit as st

from frontend.config import (
    HISTORICAL_AQI_PATH,
    HISTORICAL_ONLY_STATIONS,
    INTEGRATED_DATASET_PATH,
    POLLUTANT_COLUMNS,
    STATION_COORDINATES,
    format_city_name,
    format_station_name,
)
from predictor import (
    CPCB_CATEGORIES,
    get_aqi_category_info,
    get_cities_and_stations,
    get_station_history,
    load_dataset,
    load_evaluation_tables,
    load_model_and_features,
    predict_next_day_aqi,
)


@st.cache_resource(show_spinner="Loading forecasting model...")
def get_model_bundle():
    """Load and cache the trained LightGBM pipeline and ordered feature list."""
    return load_model_and_features()


@st.cache_data(show_spinner="Loading historical CPCB dataset...")
def get_cached_dataset() -> pd.DataFrame:
    """Load and cache the sorted ML-ready CPCB dataset."""
    return load_dataset()


@st.cache_data(show_spinner=False)
def get_cached_evaluation_tables() -> dict[str, pd.DataFrame]:
    """Load and cache the saved model evaluation CSV tables."""
    return load_evaluation_tables()


def get_station_mapping(df: pd.DataFrame) -> dict[str, list[str]]:
    """Return {city_id: [station_id, ...]} from the loaded dataset."""
    return get_cities_and_stations(df)


def get_calendar_window_history(
    station: str,
    df: pd.DataFrame,
    calendar_days: int = 30,
) -> tuple[pd.DataFrame, int]:
    """
    Return daily calendar-indexed AQI history anchored to the station's latest
    available model-ready observation date (NOT the system clock).

    Missing calendar dates are preserved as explicit NaN rows so Plotly renders
    honest gaps with zero interpolation or fabrication. Future target columns
    (e.g., AQI_Next_Day, Target_Date) are intentionally excluded.
    """
    station_df = get_station_history(station, df, days=None)
    if station_df.empty:
        return pd.DataFrame(columns=["Date", "AQI"]), 0

    clean = (
        station_df[["Date", "AQI"]]
        .dropna(subset=["Date"])
        .assign(Date=lambda d: pd.to_datetime(d["Date"]).dt.normalize())
        .drop_duplicates(subset=["Date"], keep="last")
        .sort_values("Date")
    )
    latest_date = clean["Date"].max()
    start_date = latest_date - pd.Timedelta(days=max(1, int(calendar_days)) - 1)
    full_dates = pd.date_range(start=start_date, end=latest_date, freq="D")

    windowed = (
        clean[clean["Date"] >= start_date]
        .set_index("Date")
        .reindex(full_dates)
        .rename_axis("Date")
        .reset_index()
    )
    missing_days = int(windowed["AQI"].isna().sum())
    return windowed, missing_days


@st.cache_data(show_spinner="Computing station snapshots...")
def get_all_station_snapshots() -> pd.DataFrame:
    """
    Compute and cache latest recorded AQI, LightGBM next-day forecast, category
    info, alert status, and verified coordinates for all supported stations.
    """
    model, features = get_model_bundle()
    df = get_cached_dataset()
    mapping = get_cities_and_stations(df)

    rows: list[dict] = []
    for city_id, station_ids in mapping.items():
        for station_id in station_ids:
            pred = predict_next_day_aqi(station_id, df, model, features)
            coords = STATION_COORDINATES.get(station_id)
            rows.append(
                {
                    "city_id": city_id,
                    "city": format_city_name(city_id),
                    "station_id": station_id,
                    "station_name": format_station_name(station_id),
                    "lat": coords.lat if coords else None,
                    "lon": coords.lon if coords else None,
                    "coord_precision": coords.precision if coords else "missing",
                    "coord_source": coords.source if coords else "",
                    "latest_aqi": float(pred["latest_aqi"]),
                    "recorded_category": pred["latest_info"]["category"],
                    "recorded_color": pred["latest_info"]["color"],
                    "recorded_health_impact": pred["latest_info"]["health_impact"],
                    "recorded_advisory": pred["latest_info"]["advisory"],
                    "predicted_aqi": float(pred["predicted_aqi"]),
                    "predicted_category": pred["predicted_info"]["category"],
                    "predicted_color": pred["predicted_info"]["color"],
                    "predicted_health_impact": pred["predicted_info"]["health_impact"],
                    "predicted_advisory": pred["predicted_info"]["advisory"],
                    "latest_date": pred["latest_date"],
                    "forecast_date": pred["forecast_date"],
                    "predicted_delta": float(pred["predicted_delta"]),
                    "high_pollution_alert": bool(pred["high_pollution_alert"]),
                }
            )
    return pd.DataFrame(rows)


def get_latest_pollutants_from_row(station: str, df: pd.DataFrame) -> dict[str, float | None]:
    """Read latest recorded pollutant values directly from ML_Ready_Dataset.csv columns."""
    station_df = get_station_history(station, df, days=1)
    if station_df.empty:
        return {col: None for col in POLLUTANT_COLUMNS}
    row = station_df.iloc[-1]
    return {
        col: (round(float(row[col]), 2) if col in row.index and pd.notna(row[col]) else None)
        for col in POLLUTANT_COLUMNS
    }


# ---------------------------------------------------------------------------
# Phase 5: Cleaned Historical AQI Archive loaders & analytical helpers
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading historical AQI archive...")
def get_cached_historical_aqi() -> tuple[pd.DataFrame, str, bool]:
    """Load Cleaned AQI_Data.csv (14,797 valid AQI across 14 stations) for EDA."""
    if HISTORICAL_AQI_PATH.exists():
        raw = pd.read_csv(HISTORICAL_AQI_PATH)
        source_name = "data_preprocessing/processed/Cleaned AQI_Data.csv"
        is_full_archive = True
    else:
        raw = load_dataset()[["Date", "City", "Station", "AQI"]].copy()
        source_name = "data/ML_Ready_Dataset.csv (model-ready subset)"
        is_full_archive = False

    df = raw.copy()
    df["Date"] = pd.to_datetime(df["Date"], format="mixed", errors="coerce").dt.normalize()
    df["city_id"] = df["City"].astype(str).str.strip().str.lower()
    df["station_id"] = (
        df["Station"].astype(str).str.strip().str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    )
    df["city"] = df["city_id"].map(format_city_name)
    df["station_name"] = df["station_id"].map(format_station_name)
    df["is_modeled"] = ~df["station_id"].isin(HISTORICAL_ONLY_STATIONS)
    df["AQI"] = pd.to_numeric(df["AQI"], errors="coerce")
    df = (
        df.dropna(subset=["Date", "station_id"])
        .drop_duplicates(subset=["Date", "station_id"], keep="last")
        .sort_values(["station_id", "Date"])
        .reset_index(drop=True)
    )
    return df[["Date", "city_id", "city", "station_id", "station_name", "is_modeled", "AQI"]], source_name, is_full_archive


def get_station_valid_date_bounds(hist_df: pd.DataFrame, station_id: str):
    """Return (min_valid_date, max_valid_date) as python date objects, or (None, None)."""
    sub = hist_df[(hist_df["station_id"] == station_id) & hist_df["AQI"].notna()]
    if sub.empty:
        return None, None
    return sub["Date"].min().date(), sub["Date"].max().date()


def get_filtered_historical_series(
    hist_df: pd.DataFrame,
    station_id: str,
    start_date,
    end_date,
    rolling_min_periods: int = 5,
) -> tuple[pd.DataFrame, dict]:
    """Filter one station to [start_date, end_date], reindex daily, compute 7D rolling & stats."""
    start_ts = pd.Timestamp(start_date).normalize()
    end_ts = pd.Timestamp(end_date).normalize()
    if start_ts > end_ts:
        empty = pd.DataFrame(columns=["Date", "city", "station_name", "station_id", "AQI", "rolling_7d"])
        return empty, {
            "mean": None, "max": None, "min": None,
            "valid_count": 0, "calendar_days": 0, "coverage_pct": 0.0,
        }

    sub = hist_df[
        (hist_df["station_id"] == station_id)
        & (hist_df["Date"] >= start_ts)
        & (hist_df["Date"] <= end_ts)
    ].copy()
    meta_rows = hist_df[hist_df["station_id"] == station_id]
    city_label = str(meta_rows["city"].iloc[0]) if not meta_rows.empty else format_city_name(station_id)
    station_label = str(meta_rows["station_name"].iloc[0]) if not meta_rows.empty else format_station_name(station_id)

    full_idx = pd.date_range(start=start_ts, end=end_ts, freq="D")
    daily = sub[["Date", "AQI"]].set_index("Date").reindex(full_idx).rename_axis("Date")
    daily["rolling_7d"] = daily["AQI"].rolling("7D", min_periods=rolling_min_periods).mean()
    daily = daily.reset_index()
    daily["city"] = city_label
    daily["station_name"] = station_label
    daily["station_id"] = station_id

    valid = daily["AQI"].dropna()
    cal_days = len(full_idx)
    valid_count = int(len(valid))
    stats = {
        "mean": round(float(valid.mean()), 1) if valid_count > 0 else None,
        "max": round(float(valid.max()), 1) if valid_count > 0 else None,
        "min": round(float(valid.min()), 1) if valid_count > 0 else None,
        "valid_count": valid_count,
        "calendar_days": cal_days,
        "coverage_pct": round((valid_count / cal_days) * 100.0, 1) if cal_days > 0 else 0.0,
    }
    return daily, stats


def aggregate_monthly_aqi(daily_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate valid daily AQI observations to monthly means with observation counts."""
    if daily_df.empty:
        return pd.DataFrame(columns=["Month", "mean_aqi", "valid_count", "calendar_days", "coverage_pct"])
    tmp = daily_df.copy()
    tmp["Month"] = tmp["Date"].dt.to_period("M").dt.to_timestamp()
    grp = tmp.groupby("Month").agg(
        mean_aqi=("AQI", "mean"),
        valid_count=("AQI", "count"),
        calendar_days=("Date", "size"),
    ).reset_index()
    grp["coverage_pct"] = (grp["valid_count"] / grp["calendar_days"] * 100.0).round(1)
    grp["mean_aqi"] = grp["mean_aqi"].round(1)
    return grp


def compute_seasonal_monthly_pattern(daily_df: pd.DataFrame) -> pd.DataFrame:
    """Compute average recorded AQI per calendar month (Jan–Dec) with counts."""
    months = list(range(1, 13))
    valid = daily_df.dropna(subset=["AQI"]).copy()
    if valid.empty:
        return pd.DataFrame({
            "month_num": months,
            "month_name": [calendar.month_abbr[m] for m in months],
            "mean_aqi": [None] * 12,
            "valid_count": [0] * 12,
            "years_covered": [0] * 12,
        })
    valid["month_num"] = valid["Date"].dt.month
    valid["year"] = valid["Date"].dt.year
    grp = valid.groupby("month_num").agg(
        mean_aqi=("AQI", "mean"),
        valid_count=("AQI", "count"),
        years_covered=("year", "nunique"),
    )
    out = pd.DataFrame({"month_num": months, "month_name": [calendar.month_abbr[m] for m in months]})
    out = out.merge(grp, on="month_num", how="left")
    out["valid_count"] = out["valid_count"].fillna(0).astype(int)
    out["years_covered"] = out["years_covered"].fillna(0).astype(int)
    out["mean_aqi"] = out["mean_aqi"].round(1)
    return out


def compute_category_distribution(daily_df: pd.DataFrame) -> pd.DataFrame:
    """Classify valid daily AQI observations into official CPCB categories."""
    ordered = [
        ("Good", "#00B050"),
        ("Satisfactory", "#92D050"),
        ("Moderately Polluted", "#FFC000"),
        ("Poor", "#FF6600"),
        ("Very Poor", "#FF0000"),
        ("Severe", "#990000"),
    ]
    valid = daily_df["AQI"].dropna()
    total = len(valid)
    counts = {name: 0 for name, _ in ordered}
    for val in valid:
        cat = get_aqi_category_info(float(val))["category"]
        counts[cat] = counts.get(cat, 0) + 1
    return pd.DataFrame([
        {
            "category": name,
            "color": color,
            "count": counts[name],
            "percent": round((counts[name] / total * 100.0) if total > 0 else 0.0, 2),
        }
        for name, color in ordered
    ])


def compute_station_comparison(
    hist_df: pd.DataFrame,
    station_ids: list[str],
    start_date,
    end_date,
) -> pd.DataFrame:
    """Compare mean AQI, valid counts, and coverage across stations over a shared range."""
    start_ts = pd.Timestamp(start_date).normalize()
    end_ts = pd.Timestamp(end_date).normalize()
    cal_days = max(0, (end_ts - start_ts).days + 1)
    rows = []
    for sid in station_ids:
        sub = hist_df[
            (hist_df["station_id"] == sid)
            & (hist_df["Date"] >= start_ts)
            & (hist_df["Date"] <= end_ts)
        ]
        meta = hist_df[hist_df["station_id"] == sid]
        if meta.empty:
            continue
        valid = sub["AQI"].dropna()
        valid_count = int(len(valid))
        rows.append({
            "station_id": sid,
            "station_name": str(meta["station_name"].iloc[0]),
            "city": str(meta["city"].iloc[0]),
            "type": "Modeled" if bool(meta["is_modeled"].iloc[0]) else "Historical only",
            "mean_aqi": round(float(valid.mean()), 1) if valid_count > 0 else None,
            "valid_observations": valid_count,
            "calendar_days": cal_days,
            "coverage_pct": round((valid_count / cal_days) * 100.0, 1) if cal_days > 0 else 0.0,
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Phase 6: Integrated Historical Pollutant loaders & statistical helpers
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading historical pollutant dataset...")
def get_cached_integrated_pollutants() -> tuple[pd.DataFrame, str, bool]:
    """Load Merged Air Quality_Dataset.csv (16,628 rows w/ pollutants across 14 stations)."""
    if INTEGRATED_DATASET_PATH.exists():
        raw = pd.read_csv(INTEGRATED_DATASET_PATH)
        source_name = "data_preprocessing/processed/Merged Air Quality_Dataset.csv"
        is_full = True
    else:
        raw = load_dataset()
        source_name = "data/ML_Ready_Dataset.csv (model-ready subset)"
        is_full = False

    keep_cols = ["Date", "City", "Station", "AQI"] + [c for c in POLLUTANT_COLUMNS if c in raw.columns]
    df = raw[keep_cols].copy()
    df["Date"] = pd.to_datetime(df["Date"], format="mixed", errors="coerce").dt.normalize()
    df["city_id"] = df["City"].astype(str).str.strip().str.lower()
    df["station_id"] = (
        df["Station"].astype(str).str.strip().str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    )
    df["city"] = df["city_id"].map(format_city_name)
    df["station_name"] = df["station_id"].map(format_station_name)
    df["is_modeled"] = ~df["station_id"].isin(HISTORICAL_ONLY_STATIONS)
    df["AQI"] = pd.to_numeric(df["AQI"], errors="coerce")
    for col in POLLUTANT_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce") if col in df.columns else float("nan")

    df = (
        df.dropna(subset=["Date", "station_id"])
        .drop_duplicates(subset=["Date", "station_id"], keep="last")
        .sort_values(["station_id", "Date"])
        .reset_index(drop=True)
    )
    out_cols = ["Date", "city_id", "city", "station_id", "station_name", "is_modeled", "AQI"] + POLLUTANT_COLUMNS
    return df[out_cols], source_name, is_full


def get_station_pollutant_date_bounds(pol_df: pd.DataFrame, station_id: str):
    """Return (min_date, max_date) across rows with >= 1 valid pollutant value."""
    sub = pol_df[(pol_df["station_id"] == station_id) & pol_df[POLLUTANT_COLUMNS].notna().any(axis=1)]
    if sub.empty:
        return None, None
    return sub["Date"].min().date(), sub["Date"].max().date()


def get_pollutant_snapshot_for_date(
    pol_df: pd.DataFrame,
    station_id: str,
    obs_date,
) -> tuple[str, dict[str, float | None]]:
    """Return exact pollutant readings on ONE date (missing -> None, never backfilled)."""
    ts = pd.Timestamp(obs_date).normalize()
    date_str = ts.strftime("%Y-%m-%d")
    match = pol_df[(pol_df["station_id"] == station_id) & (pol_df["Date"] == ts)]
    if match.empty:
        return date_str, {col: None for col in POLLUTANT_COLUMNS}
    row = match.iloc[0]
    readings = {
        col: (round(float(row[col]), 2) if pd.notna(row[col]) else None)
        for col in POLLUTANT_COLUMNS
    }
    return date_str, readings


def get_filtered_pollutant_series(
    pol_df: pd.DataFrame,
    station_id: str,
    pollutant_col: str,
    start_date,
    end_date,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Filter one station to [start_date, end_date], reindex daily, compute stats & monthly means."""
    start_ts = pd.Timestamp(start_date).normalize()
    end_ts = pd.Timestamp(end_date).normalize()
    if start_ts > end_ts:
        empty = pd.DataFrame(columns=["Date", "city", "station_name", "station_id", "AQI"] + POLLUTANT_COLUMNS)
        empty_m = pd.DataFrame(columns=["Month", "mean_val", "valid_count", "calendar_days", "coverage_pct"])
        return empty, empty_m, {
            "mean": None, "min": None, "max": None,
            "valid_count": 0, "calendar_days": 0, "missing_pct": 100.0,
        }

    meta_rows = pol_df[pol_df["station_id"] == station_id]
    city_label = str(meta_rows["city"].iloc[0]) if not meta_rows.empty else format_city_name(station_id)
    station_label = str(meta_rows["station_name"].iloc[0]) if not meta_rows.empty else format_station_name(station_id)

    sub = pol_df[
        (pol_df["station_id"] == station_id)
        & (pol_df["Date"] >= start_ts)
        & (pol_df["Date"] <= end_ts)
    ].copy()

    full_idx = pd.date_range(start=start_ts, end=end_ts, freq="D")
    daily = (
        sub[["Date", "AQI"] + POLLUTANT_COLUMNS]
        .set_index("Date")
        .reindex(full_idx)
        .rename_axis("Date")
        .reset_index()
    )
    daily["city"] = city_label
    daily["station_name"] = station_label
    daily["station_id"] = station_id

    valid = daily[pollutant_col].dropna()
    cal_days = len(full_idx)
    valid_count = int(len(valid))
    missing_pct = round(((cal_days - valid_count) / cal_days) * 100.0, 1) if cal_days > 0 else 100.0
    stats = {
        "mean": round(float(valid.mean()), 2) if valid_count > 0 else None,
        "min": round(float(valid.min()), 2) if valid_count > 0 else None,
        "max": round(float(valid.max()), 2) if valid_count > 0 else None,
        "valid_count": valid_count,
        "calendar_days": cal_days,
        "missing_pct": missing_pct,
    }

    tmp = daily.copy()
    tmp["Month"] = tmp["Date"].dt.to_period("M").dt.to_timestamp()
    monthly = tmp.groupby("Month").agg(
        mean_val=(pollutant_col, "mean"),
        valid_count=(pollutant_col, "count"),
        calendar_days=("Date", "size"),
    ).reset_index()
    monthly["coverage_pct"] = (monthly["valid_count"] / monthly["calendar_days"] * 100.0).round(1)
    monthly["mean_val"] = monthly["mean_val"].round(2)

    return daily, monthly, stats


def compute_safe_pearson(x: pd.Series, y: pd.Series, min_pairs: int = 3) -> tuple[float | None, int, str]:
    """Compute Pearson correlation on paired non-null rows; handles constant/insufficient data."""
    paired = pd.concat([x, y], axis=1).dropna()
    n = len(paired)
    if n < min_pairs:
        return None, n, f"Insufficient paired observations (n={n}, need >= {min_pairs})."
    s1, s2 = paired.iloc[:, 0], paired.iloc[:, 1]
    if s1.nunique() <= 1 or s2.nunique() <= 1:
        return None, n, "Undefined (one or both variables are constant over this range)."
    r_val = float(s1.corr(s2, method="pearson"))
    if pd.isna(r_val):
        return None, n, "Undefined correlation."
    return round(r_val, 3), n, ""


def compute_pairwise_correlation_matrices(
    daily_df: pd.DataFrame,
    cols: list[str],
    min_pairs: int = 3,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute pairwise Pearson correlation matrix (NaN for undefined) and count matrix."""
    k = len(cols)
    corr_mat = pd.DataFrame(index=cols, columns=cols, dtype=float)
    cnt_mat = pd.DataFrame(index=cols, columns=cols, dtype=int)
    for i in range(k):
        for j in range(k):
            c1, c2 = cols[i], cols[j]
            if i == j:
                n_self = int(daily_df[c1].notna().sum())
                cnt_mat.iloc[i, j] = n_self
                corr_mat.iloc[i, j] = (
                    1.0 if (n_self >= min_pairs and daily_df[c1].dropna().nunique() > 1) else float("nan")
                )
            else:
                r_val, n_pairs, _ = compute_safe_pearson(daily_df[c1], daily_df[c2], min_pairs=min_pairs)
                cnt_mat.iloc[i, j] = n_pairs
                corr_mat.iloc[i, j] = r_val if r_val is not None else float("nan")
    return corr_mat, cnt_mat


__all__ = [
    "CPCB_CATEGORIES",
    "aggregate_monthly_aqi",
    "compute_category_distribution",
    "compute_pairwise_correlation_matrices",
    "compute_safe_pearson",
    "compute_seasonal_monthly_pattern",
    "compute_station_comparison",
    "get_all_station_snapshots",
    "get_aqi_category_info",
    "get_cached_dataset",
    "get_cached_evaluation_tables",
    "get_cached_historical_aqi",
    "get_cached_integrated_pollutants",
    "get_calendar_window_history",
    "get_filtered_historical_series",
    "get_filtered_pollutant_series",
    "get_latest_pollutants_from_row",
    "get_model_bundle",
    "get_pollutant_snapshot_for_date",
    "get_station_history",
    "get_station_mapping",
    "get_station_pollutant_date_bounds",
    "get_station_valid_date_bounds",
    "predict_next_day_aqi",
]
