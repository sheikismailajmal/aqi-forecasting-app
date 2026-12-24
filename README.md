# STRATA — Air quality observatory

**Air Quality Forecasting and Health Alerts**

STRATA is a Streamlit web application for historical CPCB air quality analysis, next-day AQI forecasting (LightGBM Delta + MAE), and category-based health advisories across 10 modeled Indian monitoring stations (with 4 additional historical-only stations available in trend views).

> **Disclaimer:** Historical CPCB dataset-based forecasting — not live air quality monitoring. For academic and informational purposes only. Consult official CPCB bulletins and healthcare professionals for medical or emergency decisions.

## Key Features

- **Overview:** Atmospheric hero with recorded vs. next-day forecast AQI, CPCB category band highlight, interactive PyDeck monitoring network map (Recorded / Forecast toggle), and health outlook.
- **Forecast:** Station-level next-day prediction (`np.clip(today_aqi + predicted_delta, 0, 500)`), proportional CPCB 0–500 scale, historical context chart, and calculation breakdown.
- **Historical Trends:** Daily/monthly AQI trends (missing dates preserved as gaps), 7-day calendar rolling average, seasonal profile, category distribution, multi-station comparison, and CSV export.
- **Pollutants:** Single-date snapshot, concentration trends for 7 pollutants (`PM2.5`, `PM10`, `NO₂`, `SO₂`, `NH₃` 24h avg; `CO`, `O₃` 8h avg), pairwise Pearson correlation heatmap, and CSV export.
- **Health Advisories:** Category-based health impacts, educational precautions, network alert list (`AQI > 200`), and CPCB 0–500 band reference.
- **Model Performance:** Saved 2026 evaluation metrics (`MAE 15.70`, `RMSE 29.67`, `R² 0.8338`, `Category Accuracy 77.74%`), baseline comparisons, station-wise breakdown, alert detection counts, diagnostic plots, and chronological split disclosure.
- **About:** Dataset stages, 10-stage methodology, system architecture, limitations, future scope, references, and project team.
- **Dual Theme:** Atmospheric Monochrome design with **Graphite** (dark) and **Porcelain** (light) modes using locally bundled **IBM Plex Sans** and **IBM Plex Mono**.

## Local Setup

**Requirements:** Python 3.11 (tested with Python 3.11.9)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Verify the backend and dataset:

```powershell
python test_backend.py
```

Run the web application:

```powershell
streamlit run app.py
```

Open **http://localhost:8501** in your browser. (`.streamlit/config.toml` sets `headless = true`.)

## Project Structure

```text
aqi_streamlit_app/
├── app.py                     # Streamlit entry point (st.navigation)
├── predictor.py               # LightGBM loading, next-day inference, CPCB advisories
├── test_backend.py            # Backend verification script
├── requirements.txt           # Pinned Python dependencies (includes pydeck)
├── packages.txt               # System library for LightGBM (libgomp1 on Linux)
├── .streamlit/config.toml     # Theme, server, and browser settings
├── models/                    # Trained LightGBM pipeline & ordered feature list
├── data/                      # ML_Ready_Dataset.csv & saved 2026 evaluation CSVs
├── assets/                    # Pre-rendered diagnostic plots (PNG)
├── data_preprocessing/        # Cleaning, integration, EDA notebooks, reports & docs
└── frontend/                  # STRATA UI theme, components, charts, map & 7 views
```

Additional documentation:
- [BACKEND_USAGE.md](BACKEND_USAGE.md)
- [data_preprocessing/README.md](data_preprocessing/README.md)
- [data_preprocessing/DATA_DICTIONARY.md](data_preprocessing/DATA_DICTIONARY.md)
- [data_preprocessing/DATA_SOURCES.md](data_preprocessing/DATA_SOURCES.md)

## Streamlit Community Cloud Deployment

1. Push the repository to GitHub (ensure `main` is selected).
2. On Streamlit Community Cloud, create a new app pointing to `app.py`.
3. `requirements.txt` installs pinned Python packages (including `pydeck`) and `packages.txt` installs `libgomp1` required by LightGBM on Linux.

> **Note:** Basemap tiles on the Overview map are loaded from CARTO (`basemaps.cartocdn.com`). If running offline, the basemap background may appear blank while station markers and the dropdown selector remain functional.

## Project Team

- Ijmamul Huk Ansari
- Meenakshy S Nair
- Sheik Ismail Ajmal
