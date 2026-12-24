from predictor import (
    ASSETS_DIR,
    POLLUTANT_COLS,
    get_cities_and_stations,
    load_dataset,
    load_evaluation_tables,
    load_model_and_features,
    predict_next_day_aqi,
)

print("1. Loading model, features, and dataset...")
model, features = load_model_and_features()
df = load_dataset()
cities_map = get_cities_and_stations(df)
print(f"   Loaded {len(df)} rows | {len(features)} features | {len(cities_map)} cities\n")

print("2. Running next-day AQI predictions for all stations:")
station_count = 0
missing_pol_cols = [c for c in POLLUTANT_COLS if c not in df.columns]
if missing_pol_cols:
    raise AssertionError(f"POLLUTANT_COLS missing from dataset: {missing_pol_cols}")
non_null_pollutant_stations = 0
for city, stations in cities_map.items():
    for station in stations:
        res = predict_next_day_aqi(station, df, model, features)
        station_count += 1
        if any(v is not None for v in res["pollutants"].values()):
            non_null_pollutant_stations += 1
        alert_flag = " [ALERT > 200]" if res["high_pollution_alert"] else ""
        print(
            f"   {city:18} | {station:25} | Latest ({res['latest_date']}): {res['latest_aqi']:5.1f} "
            f"-> Forecast ({res['forecast_date']}): {res['predicted_aqi']:5.1f} "
            f"({res['predicted_info']['category']}){alert_flag}"
        )

print(
    f"\n   Verified {station_count} stations successfully "
    f"({non_null_pollutant_stations}/{station_count} with pollutant readings).\n"
)

print("3. Checking evaluation CSV tables...")
tables = load_evaluation_tables()
for name, tbl in tables.items():
    print(f"   {name}: {len(tbl)} rows")

print("\n4. Checking chart images in assets/...")
expected_charts = [
    "Actual_vs_Predicted.png",
    "Confusion_Matrix.png",
    "Error_Distribution.png",
    "Prediction_Scatter.png",
    "Station_Wise_MAE.png",
]
missing = [c for c in expected_charts if not (ASSETS_DIR / c).exists()]
if missing:
    print("   MISSING charts:", missing)
else:
    print("   All 5 PNG charts found in assets/!")

print("\nBackend verification complete!")