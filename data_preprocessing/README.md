# Data Preprocessing, Integration & EDA

This folder contains the data collection, cleaning, integration, and exploratory data analysis (EDA) contribution for the **Air Quality Forecasting and Health Alerts** project (2022–2026 CPCB data across 13 Indian cities / 14 monitoring stations).

> **Scope note:** Existing backend files (`predictor.py`, `test_backend.py`), trained models (`models/`), evaluation assets (`assets/`), root `requirements.txt`, and `data/ML_Ready_Dataset.csv` are maintained separately and are untouched by this folder.

## Folder Structure

```text
data_preprocessing/
├── README.md
├── DATA_DICTIONARY.md
├── DATA_SOURCES.md
├── requirements.txt
├── notebooks/
│   ├── 01_Data_Cleaning.ipynb
│   ├── 02_Data_Integration.ipynb
│   └── 03_EDA.ipynb
├── processed/
│   ├── Cleaned AQI_Data.csv             # 0.78 MB (19,721 rows × 5 cols)
│   ├── Daily Pollutant_Data.csv         # 3.15 MB (19,556 rows × 15 cols)
│   └── Merged Air Quality_Dataset.csv   # 3.23 MB (19,721 rows × 17 cols)
└── reports/
    ├── AQI Data Quality_Report.csv
    ├── Pollutant Data Quality_Report.csv
    ├── Daily Pollutant Quality_Report.csv
    ├── Merged Data Quality_Report.csv
    └── Station Wise Quality_Report.csv
```

## Pipeline Overview

| Step | Notebook | Output(s) |
| --- | --- | --- |
| 1. Cleaning | `notebooks/01_Data_Cleaning.ipynb` | `Cleaned AQI_Data.csv`, `Cleaned Hourly Pollutant_Data.csv` *(Google Drive)*, `AQI Data Quality_Report.csv`, `Pollutant Data Quality_Report.csv` |
| 2. Integration | `notebooks/02_Data_Integration.ipynb` | `Daily Pollutant_Data.csv`, `Merged Air Quality_Dataset.csv`, `Daily Pollutant Quality_Report.csv`, `Merged Data Quality_Report.csv`, `Station Wise Quality_Report.csv` |
| 3. EDA | `notebooks/03_EDA.ipynb` | Embedded distribution, trend, regional, correlation & CPCB category plots |

## External Large Files (Google Drive)

To keep the Git repository lightweight, two large files are stored externally on Google Drive and excluded via `.gitignore`:

| File | Size | Download Link |
| --- | ---: | --- |
| `Air Quality Forecasting_dataset.zip` (raw archive) | 14.29 MB (57.09 MB unzipped) | [Google Drive](https://drive.google.com/file/d/1yDV3pNT6nKHO3Gjo_akCpt1eYgCTHnHU/view?usp=drivesdk) |
| `Cleaned Hourly Pollutant_Data.csv` (469,344 rows × 28 cols) | 61.55 MB | [Google Drive](https://drive.google.com/file/d/1uDvb0OdqklTlpCvJS77Xs8oEIYKca4Bk/view?usp=drivesdk) |

**Shared Drive folder:** [Air Quality Forecasting](https://drive.google.com/drive/folders/1bYy99CftcGRQz0bCJS5adJxm81VQOXqE)

### How to Access
- **Google Colab:** Open the shared folder link, click **Add shortcut to Drive** → **My Drive** (keeping the folder name `Air Quality Forecasting`), then mount Drive with `drive.mount('/content/drive')`. All hardcoded notebook paths match the actual Drive folder layout (`Air Quality Forecasting_dataset.zip` at root, `02_Processed Data/`, and `05_Visualizations/`).
- **Local Download:** Download the ZIP / hourly CSV into `data_preprocessing/raw/` or `data_preprocessing/processed/` (both large-file paths are ignored by `.gitignore`).
- **CLI (`gdown`):**
  ```bash
  pip install gdown
  gdown 1yDV3pNT6nKHO3Gjo_akCpt1eYgCTHnHU -O "data_preprocessing/raw/Air Quality Forecasting_dataset.zip"
  gdown 1uDvb0OdqklTlpCvJS77Xs8oEIYKca4Bk -O "data_preprocessing/processed/Cleaned Hourly Pollutant_Data.csv"
  ```

### Reproducibility Checklist
1. **Option 1 — Google Colab (Matches Notebook Paths Directly):**
   - Add a shortcut to [Air Quality Forecasting](https://drive.google.com/drive/folders/1bYy99CftcGRQz0bCJS5adJxm81VQOXqE) in **My Drive**.
   - Run notebooks in order: `01_Data_Cleaning.ipynb` → `02_Data_Integration.ipynb` → `03_EDA.ipynb`.
   - `01_Data_Cleaning.ipynb` extracts the ZIP into ephemeral `/content/Air_Quality_Dataset` and writes cleaned outputs to `/content/drive/MyDrive/Air Quality Forecasting/02_Processed Data`.
2. **Option 2 — Local Machine:**
   - Install dependencies: `pip install -r data_preprocessing/requirements.txt`.
   - Download the two large files above into `data_preprocessing/raw/` and `data_preprocessing/processed/`.
   - Skip `drive.mount('/content/drive')` and replace `/content/...` paths in each notebook with local relative paths.

## Local Environment Setup

```bash
python -m venv venv-data
# Windows PowerShell:
.\venv-data\Scripts\Activate.ps1
# macOS/Linux:
source venv-data/bin/activate

pip install -r data_preprocessing/requirements.txt
```

> **Note:** The notebooks currently use `google.colab.drive` and hardcoded `/content/drive/MyDrive/Air Quality Forecasting/...` paths from their original Colab execution. To run locally, remove/guard the Drive mount cell and update `zip_path`, `extract_path`, `output_folder`, and `visualization_folder` to local paths.

## Targeted Notebook Modifications Applied on This Branch

The original cleaning methodology was preserved. Only three minor targeted edits were applied:

1. **`notebooks/01_Data_Cleaning.ipynb` (Cell 16):** Updated `"Air_Quality_Forecasting/02_Processed_Data"` → `"Air Quality Forecasting/02_Processed Data"` to match Cells 27 & 42 and notebooks `02` and `03`.
2. **`notebooks/02_Data_Integration.ipynb` (Cells 18 & 21):** Moved `merged_df = merged_df.drop(columns=["_merge"], errors="ignore")` from Cell 21 to the top of Cell 18 so `merged_quality` (and Cell 20's column listing) exclude the temporary `_merge` indicator. Cell 16's merge diagnostic remains unchanged.
3. **`notebooks/03_EDA.ipynb` (Cell 6):** Renamed the filtered DataFrame variable `thrissur` → `delhi` to match the station filter (`"delhi"`) and plot title (`"Delhi Historical AQI Trend"`).

> **Important:** Stored cell outputs inside these notebooks reflect the **original pre-edit Google Colab execution** and were not re-executed or fabricated locally. The stale `_merge` row was removed from `reports/Merged Data Quality_Report.csv` after verifying all 17 remaining rows match `processed/Merged Air Quality_Dataset.csv` (`Valid_Values`, `Missing_Values`, `Missing_Percent` identical).

## Known Limitations & Quality Notes

- **Missing station-years:** 54 of 70 station-years exist in the raw ZIP; `AlandurBusDepot` 2026 contains 0 valid readings across all columns.
- **`BP` / `BP_24h` unit mismatch:** All 54 raw CSV headers are labeled `BP (mmHg)`, yet numeric values mix `mmHg` and `hPa/mbar` (and drift bimodally in `BTMLayout` 2022–2024; 100% missing for Kerala stations). Do **not** blindly convert `< 850` values — see `DATA_DICTIONARY.md`.
- **Remaining physical outliers:** Hourly data contains sensor anomalies (`SR > 1,361 W/m²`: 526 rows, 514 at `VelacheryResArea`; `WS > 30 m/s`: 157 rows; `AT > 50 °C`: 27 rows; `PM2.5 > PM10`: 270 hourly / 27 daily rows). Extreme Delhi `PM2.5_24h > 500`, Eloor `CO_8h`, and Chennai/Kolkata `Ozone_8h` spikes correspond to high CPCB AQI values and should **not** be arbitrarily deleted.
- **Empty & unmatched end-of-year rows:** `Merged Air Quality_Dataset.csv` contains 2,992 completely empty rows (`365` `AlandurBusDepot` 2026 + `150` non-Alandur Dec 17–31 tail + `2,477` outage days) and 165 `left_only` dates (`2026-12-17` to `2026-12-31`, 0 valid readings in any column).
- **Casing inconsistency:** `Cleaned AQI_Data.csv` and `Daily Pollutant_Data.csv` use `Title/CamelCase`; `Merged Air Quality_Dataset.csv` and `Station Wise Quality_Report.csv` use `lowercase`.
- **Not included in Git:** `EDA Air Quality_Dataset.csv` (present in Drive `02_Processed Data/`, uninspected locally), EDA PNG plots (`03_EDA.ipynb` does not call `plt.savefig`), and the feature-engineering script producing `data/ML_Ready_Dataset.csv`.
