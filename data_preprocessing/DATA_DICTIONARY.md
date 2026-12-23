# Data Dictionary

Verified schemas, units, missingness, and quality notes for the outputs of `data_preprocessing/`. All counts were computed directly from the inspected CSV files.

> **Warning:** Raw unit suffixes were stripped in `01_Data_Cleaning.ipynb` without unit conversion. `BP` / `BP_24h` mixes `mmHg` and `hPa/mbar` across stations and years.

## 1. `Cleaned AQI_Data.csv` (19,721 rows × 5 columns)
Range: `2022-01-01` to `2026-12-31` | 13 cities, 14 stations (`Title/CamelCase`).

| Column | Type | Non-Null | Missing | Unit / Format | Description |
| --- | --- | ---: | ---: | --- | --- |
| `Date` | date | 19,721 | 0 | `YYYY-MM-DD` | Calendar date |
| `City` | string | 19,721 | 0 | TitleCase | Standardized city name |
| `Station` | string | 19,721 | 0 | CamelCase | Monitoring station name |
| `Year` | int64 | 19,721 | 0 | `2022–2026` | Calendar year |
| `AQI` | float64 | 14,797 | 4,924 | index (`0–500`) | Daily CPCB AQI (observed range `15.0–498.0`) |

## 2. `Cleaned Hourly Pollutant_Data.csv` *(External — Google Drive)* (469,344 rows × 28 columns)
Range: `2022-01-01 00:00:00` to `2026-12-16 23:00:00` | 13 cities, 14 stations (`Title/CamelCase`). Raw units reflect headers observed in `CorporationGround_2025.csv` before stripping.

| Column | Type | Missing | Raw Unit | Notes |
| --- | --- | ---: | --- | --- |
| `Timestamp` | datetime | 0 | `YYYY-MM-DD HH:MM:SS` | Hourly timestamp |
| `PM2.5` | float64 | 97,260 | µg/m³ | `< 0` set to `NaN` |
| `PM10` | float64 | 98,676 | µg/m³ | `< 0` set to `NaN`; 270 rows `PM2.5 > PM10` |
| `NO` | float64 | 100,016 | µg/m³ | `< 0` set to `NaN` |
| `NO2` | float64 | 95,583 | µg/m³ | `< 0` set to `NaN` |
| `NOx` | float64 | 90,366 | ppb | `< 0` set to `NaN` |
| `NH3` | float64 | 100,740 | µg/m³ | `< 0` set to `NaN` |
| `SO2` | float64 | 104,195 | µg/m³ | `< 0` set to `NaN` |
| `CO` | float64 | 92,270 | mg/m³ | `< 0` set to `NaN` |
| `Ozone` | float64 | 104,430 | µg/m³ | `< 0` set to `NaN` |
| `Benzene` | float64 | 134,976 | µg/m³ | `< 0` set to `NaN` |
| `Toluene` | float64 | 161,116 | µg/m³ | `< 0` set to `NaN` |
| `Xylene` | float64 | 328,464 | µg/m³ | `< 0` set to `NaN` |
| `O Xylene` | float64 | 443,750 | µg/m³ | `< 0` set to `NaN` |
| `Eth-Benzene` | float64 | 286,898 | µg/m³ | `< 0` set to `NaN` |
| `MP-Xylene` | float64 | 295,441 | µg/m³ | `< 0` set to `NaN` |
| `AT` | float64 | 198,184 | °C | 27 rows `> 50 °C` (max `59.30 °C`) |
| `RH` | float64 | 132,077 | % | Masked outside `[0, 100]` |
| `WS` | float64 | 118,023 | m/s | `< 0` set to `NaN`; 157 rows `> 30 m/s` |
| `WD` | float64 | 119,493 | deg | Masked outside `[0, 360]` |
| `RF` | float64 | 257,214 | mm | `< 0` set to `NaN` |
| `TOT-RF` | float64 | 134,336 | mm | `< 0` set to `NaN` |
| `SR` | float64 | 176,154 | W/m² (`W/mt2`) | `< 0` set to `NaN`; 526 rows `> 1,361 W/m²` |
| `BP` | float64 | 315,167 | **mixed mmHg / hPa** | Unit switch across stations & years |
| `VWS` | float64 | 355,769 | m/s | Vertical wind speed |
| `City` | string | 0 | TitleCase | Standardized city name |
| `Station` | string | 0 | CamelCase | Monitoring station name |
| `Year` | int64 | 0 | `2022–2026` | Calendar year |

## 3. `Daily Pollutant_Data.csv` (19,556 rows × 15 columns)
Range: `2022-01-01` to `2026-12-16`. Rolling averages evaluated at **16:00** (`closed="right"`):
- `*_24h`: 24-hour rolling mean (`min_periods=16`)
- `*_8h`: 8-hour rolling mean (`min_periods=6`)

Columns: `PM2.5_24h`, `PM10_24h`, `NO2_24h`, `SO2_24h`, `NH3_24h`, `AT_24h`, `RH_24h`, `WS_24h`, `SR_24h`, `BP_24h`, `CO_8h`, `Ozone_8h`, `Date`, `City` (`TitleCase`), `Station` (`CamelCase`).

## 4. `Merged Air Quality_Dataset.csv` (19,721 rows × 17 columns)
Left join of `Cleaned AQI_Data.csv` with `Daily Pollutant_Data.csv` on standardized lowercase `(Date, City, Station)`. Match rate: `19,556 / 19,721` (**99.16%**; 165 `left_only` rows cover `2026-12-17` to `2026-12-31`, all `NaN` AQI).

| Column | Type | Valid | Missing | Missing % | Min | Median | Max | Unit / Notes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Date` | date | 19,721 | 0 | 0.00% | `2022-01-01` | — | `2026-12-31` | `YYYY-MM-DD` |
| `City` | string | 19,721 | 0 | 0.00% | — | — | — | lowercase (13 unique) |
| `Station` | string | 19,721 | 0 | 0.00% | — | — | — | lowercase alphanumeric (14 unique) |
| `Year` | int64 | 19,721 | 0 | 0.00% | 2022 | 2024 | 2026 | Matches `Date.year` |
| `AQI` | float64 | 14,797 | 4,924 | 24.97% | 15.0 | 70.0 | 498.0 | CPCB AQI |
| `PM2.5_24h` | float64 | 15,310 | 4,411 | 22.37% | 0.00 | 31.26 | 647.46 | µg/m³ (24h avg) |
| `PM10_24h` | float64 | 15,241 | 4,480 | 22.72% | 1.56 | 65.04 | 788.20 | µg/m³ (24h avg) |
| `NO2_24h` | float64 | 15,280 | 4,441 | 22.52% | 0.30 | 13.16 | 320.17 | µg/m³ (24h avg) |
| `SO2_24h` | float64 | 15,046 | 4,675 | 23.71% | 0.00 | 6.10 | 157.51 | µg/m³ (24h avg) |
| `NH3_24h` | float64 | 15,067 | 4,654 | 23.60% | 0.00 | 8.72 | 415.33 | µg/m³ (24h avg) |
| `AT_24h` | float64 | 11,094 | 8,627 | 43.75% | 10.22 | 28.43 | 41.07 | °C (24h avg) |
| `RH_24h` | float64 | 13,660 | 6,061 | 30.73% | 20.93 | 74.81 | 100.00 | % (24h avg) |
| `WS_24h` | float64 | 14,416 | 5,305 | 26.90% | 0.00 | 1.06 | 39.85 | m/s (24h avg) |
| `SR_24h` | float64 | 11,348 | 8,373 | 42.46% | 1.00 | 132.67 | 1453.30 | W/m² (24h avg) |
| `BP_24h` | float64 | 6,389 | 13,332 | 67.60% | 711.15 | 972.77 | 1088.55 | **mixed mmHg / hPa** |
| `CO_8h` | float64 | 15,617 | 4,104 | 20.81% | 0.00 | 0.66 | 33.63 | mg/m³ (8h avg) |
| `Ozone_8h` | float64 | 15,118 | 4,603 | 23.34% | 0.10 | 26.81 | 206.84 | µg/m³ (8h avg) |

### CPCB AQI Category Distribution (`Merged Air Quality_Dataset.csv`)
- **Good (0–50):** 2,366 | **Satisfactory (51–100):** 8,887 | **Moderately Polluted (101–200):** 2,253
- **Poor (201–300):** 679 | **Very Poor (301–400):** 427 | **Severe (401–500):** 185 | **Missing:** 4,924

### Verified `BP` / `BP_24h` Header & Unit Investigation
All **54 raw CSV files** in `CPCB_PollutantData/` share the exact header label **`BP (mmHg)`** (33 files are 100% empty; 21 files contain values). However, inspecting the numeric distributions reveals **mislabeled / mixed units and mid-year shifts**:

| Station | Raw `BP (mmHg)` Values | Apparent True Unit / Behavior |
| --- | --- | --- |
| `alandurbusdepot` (Chennai) | 2022 med `752.8`; 2025 med `757.8` | Genuine **mmHg** (sea level ≈ 760 mmHg) |
| `velacheryresarea` (Chennai) | 2022–2026 med `998.0–999.7` | **hPa/mbar** (mislabeled `mmHg`) |
| `worli` (Mumbai) | 2022–2024 med `1,008.8–1,009.0` | **hPa/mbar** (mislabeled `mmHg`) |
| `rabindrabharatiuniversity` (Kolkata) | 2024–2026 med `1,008.5–1,028.8` *(1 outlier `759.18` on `2025-05-15 16:00`)* | **hPa/mbar** (mislabeled `mmHg`) |
| `anandvihar` (Delhi) | 2022–Aug 2023 med `972–974`; gap Sep–Nov 2023; Dec 2023–2026 med `734–742` | **Switched** from hPa/mbar → mmHg after late-2023 gap |
| `btmlayout` (Bengaluru) | 2022 (`7,129` `<850` / `1,043` `≥850`), 2023 (`6,821` / `1,356`), 2024 (`242` / `6,493`), 2025–2026 `852–1,009` | **Bimodal / drifting** across `700.1–1,100.0` (ambiguous `800–860` band) |
| All 8 Kerala stations | 0 non-null rows | **100% missing** |

*(Recommendation: Do **not** blindly convert rows `< 850` by `× 1.33322`. With 67.60% overall missingness and drifting calibration at `BTMLayout`, exclude `BP` / `BP_24h` from modeling unless verified per station against CPCB metadata.)*

### Empty & Unmatched Records Breakdown (`Merged Air Quality_Dataset.csv`)
- **2,992 completely empty rows** (all 13 value columns `NaN`):
  - `365` rows: `alandurbusdepot` 2026 (entire dead station-year; 0 valid hourly/daily readings).
  - `150` rows: non-Alandur unmatched end-of-year tail (`2026-12-17` to `2026-12-31`).
  - `2,477` rows: genuine historical sensor outages across `642` runs (`535` runs of 1–3 days = 789 days; `90` runs of 4–14 days = 572 days; `10` runs of 15–30 days = 191 days; `7` runs > 30 days = 925 days).
- **165 unmatched `left_only` rows** (`2026-12-17` to `2026-12-31`, 11 active 2026 stations): **0** valid readings in any pollutant, weather, or AQI column.

## 5. Quality Report Files (`reports/`)
- `AQI Data Quality_Report.csv` — 54 station-year rows (`Total_Days`, `Valid_AQI`, `Missing_AQI`, `Coverage_Percent`).
- `Pollutant Data Quality_Report.csv` — 7 major pollutant rows from hourly data.
- `Daily Pollutant Quality_Report.csv` — 15 rows from `Daily Pollutant_Data.csv`.
- `Merged Data Quality_Report.csv` — 17 rows (stale `_merge` row removed after verifying `Valid_Values`, `Missing_Values`, and `Missing_Percent` match `processed/Merged Air Quality_Dataset.csv` identically).
- `Station Wise Quality_Report.csv` — 14 station rows (`Total_Days`, `Valid_AQI`, `Valid_PM25`, `Valid_PM10`, date range, `AQI_Coverage`).

## 6. Remaining Known Limitations
- `BP` / `BP_24h` unit ambiguity & 67.60% missingness (details above).
- Unfiltered hourly sensor glitches (`SR > 1,361 W/m²`: 526 rows; `WS > 30 m/s`: 157 rows; `AT > 50 °C`: 27 rows; `PM2.5 > PM10`: 270 hourly / 27 daily rows).
- Extreme pollution episodes (`PM2.5_24h > 500` in Delhi Nov 2024 / Dec 2025 / Jan 2026, Eloor `CO_8h = 33.63` on `2022-10-05`, and Chennai/Kolkata `Ozone_8h > 180`) align with high CPCB AQI (`225–498`) and are preserved intentionally.
- Casing mismatch (`Title/CamelCase` in `Cleaned AQI_Data.csv` and `Daily Pollutant_Data.csv` vs `lowercase` in `Merged Air Quality_Dataset.csv`).
- Original Colab `Data_Type` strings in `Merged Data Quality_Report.csv` reflect pandas 2.x (`datetime64[ns]`, `object`) rather than pandas 3.x (`datetime64[us]`, `str`).
