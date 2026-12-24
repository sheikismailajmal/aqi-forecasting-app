import warnings
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", message="X does not have valid feature names")

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

POLLUTANT_COLS = [
    "PM2.5_24h",
    "PM10_24h",
    "NO2_24h",
    "SO2_24h",
    "NH3_24h",
    "CO_8h",
    "Ozone_8h",
]

CPCB_CATEGORIES = [
    {
        "max_aqi": 50,
        "category": "Good",
        "color": "#00B050",
        "health_impact": "Minimal impact.",
        "advisory": "Air quality is satisfactory. Ideal for outdoor activities."
    },
    {
        "max_aqi": 100,
        "category": "Satisfactory",
        "color": "#92D050",
        "health_impact": "Minor breathing discomfort to sensitive people.",
        "advisory": "Acceptable air quality. Sensitive individuals should monitor symptoms."
    },
    {
        "max_aqi": 200,
        "category": "Moderately Polluted",
        "color": "#FFC000",
        "health_impact": "Breathing discomfort to people with lung disease, asthma, and heart disease.",
        "advisory": "Children, elderly, and people with respiratory conditions should limit prolonged outdoor exertion."
    },
    {
        "max_aqi": 300,
        "category": "Poor",
        "color": "#FF6600",
        "health_impact": "Breathing discomfort to most people on prolonged exposure.",
        "advisory": "Avoid prolonged outdoor exercise. Consider wearing an N95 mask outdoors."
    },
    {
        "max_aqi": 400,
        "category": "Very Poor",
        "color": "#FF0000",
        "health_impact": "Respiratory illness on prolonged exposure; pronounced effect on people with lung and heart disease.",
        "advisory": "High-pollution alert. Stay indoors as much as possible, keep windows closed, and use air purifiers if available."
    },
    {
        "max_aqi": 500,
        "category": "Severe",
        "color": "#990000",
        "health_impact": "Affects healthy people and seriously impacts those with existing diseases.",
        "advisory": "Health emergency. Avoid all outdoor physical activity and wear an N95 mask if stepping outside."
    },
]


def get_aqi_category_info(aqi: float) -> dict:
    """Map a numeric AQI value (0-500) to official CPCB category, color, and health advisory."""
    val = float(np.clip(aqi, 0, 500))
    for band in CPCB_CATEGORIES:
        if val <= band["max_aqi"]:
            return {
                "category": band["category"],
                "color": band["color"],
                "health_impact": band["health_impact"],
                "advisory": band["advisory"],
            }
    return CPCB_CATEGORIES[-1]


def load_model_and_features():
    """Load the trained LightGBM Delta+MAE pipeline and required feature list."""
    model = joblib.load(MODELS_DIR / "Best_AQI_Model_LightGBM.pkl")
    features = joblib.load(MODELS_DIR / "Model_Features.pkl")
    return model, features


def load_dataset() -> pd.DataFrame:
    """Load and chronologically sort the ML-ready CPCB dataset."""
    df = pd.read_csv(DATA_DIR / "ML_Ready_Dataset.csv")
    df["Date"] = pd.to_datetime(df["Date"], format="mixed", errors="coerce")
    df = df.dropna(subset=["Date", "AQI", "Station"]).sort_values(["Station", "Date"]).reset_index(drop=True)
    return df


def get_cities_and_stations(df: pd.DataFrame) -> dict:
    """Return a dictionary mapping each City to its sorted list of Stations."""
    mapping = {}
    for city, grp in df.groupby("City"):
        mapping[city] = sorted(grp["Station"].dropna().unique().tolist())
    return dict(sorted(mapping.items()))


def get_station_history(station: str, df: pd.DataFrame, days: int | None = None) -> pd.DataFrame:
    """Return historical records for a specific station (optionally limited to the latest N days)."""
    station_df = df[df["Station"] == station].sort_values("Date").copy()
    if days is not None and len(station_df) > days:
        station_df = station_df.tail(days)
    return station_df


def predict_next_day_aqi(station: str, df: pd.DataFrame, model, features: list) -> dict:
    """
    Predict next-day AQI for a station using its latest recorded row.
    Uses the Delta + MAE formula: np.clip(today_aqi + predicted_delta, 0, 500).
    """
    station_df = df[df["Station"] == station].sort_values("Date")
    if station_df.empty:
        raise ValueError(f"No data found for station: {station}")

    latest_row = station_df.iloc[[-1]].copy()
    today_aqi = float(latest_row["AQI"].iloc[0])
    latest_date = latest_row["Date"].iloc[0]

    # Build feature vector in exact trained column order (pipeline handles missing values)
    X_input = latest_row.reindex(columns=features)
    predicted_delta = float(model.predict(X_input)[0])
    predicted_aqi = float(np.clip(today_aqi + predicted_delta, 0, 500))

    # Extract available pollutant readings from the latest row
    pollutants = {}
    for col in POLLUTANT_COLS:
        if col in latest_row.columns and pd.notna(latest_row[col].iloc[0]):
            pollutants[col] = round(float(latest_row[col].iloc[0]), 2)
        else:
            pollutants[col] = None

    return {
        "city": str(latest_row["City"].iloc[0]),
        "station": station,
        "latest_date": latest_date.strftime("%Y-%m-%d"),
        "forecast_date": (latest_date + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
        "latest_aqi": round(today_aqi, 1),
        "latest_info": get_aqi_category_info(today_aqi),
        "predicted_delta": round(predicted_delta, 1),
        "predicted_aqi": round(predicted_aqi, 1),
        "predicted_info": get_aqi_category_info(predicted_aqi),
        "high_pollution_alert": predicted_aqi > 200,
        "pollutants": pollutants,
    }


def load_evaluation_tables() -> dict:
    """Load the saved 2026 model evaluation CSV tables."""
    return {
        "final_metrics": pd.read_csv(DATA_DIR / "Final Model Metrics.csv"),
        "model_comparison": pd.read_csv(DATA_DIR / "Model_Comparison.csv"),
        "station_performance": pd.read_csv(DATA_DIR / "Station Wise Performance.csv"),
    }