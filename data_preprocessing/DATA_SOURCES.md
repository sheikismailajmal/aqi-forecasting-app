# Data Sources & Provenance

Documents the raw datasets, station-year availability matrix, external Google Drive storage links, and fields requiring confirmation before public release.

## Primary Data Source

- **Authority / Program:** Central Pollution Control Board (CPCB), Government of India
- **Source Portal URL:** https://airquality.cpcb.gov.in/ccr/#/caaqm-dashboard-all/caaqm-landing/caaqm-data-repository
- **Collection / Download Date:** `<TO CONFIRM>`
- **License / Terms of Use:** `<TO CONFIRM>`
- **Geographic Scope:** 13 Indian cities, 14 monitoring stations (8 cities in Kerala; 5 major metros: Bengaluru, Chennai, Delhi, Kolkata, Mumbai)
- **Temporal Scope:** `2022-01-01` to `2026-12-31` (AQI bulletins) / `2022-01-01 00:00:00` to `2026-12-16 23:00:00` (hourly pollutants)

## Raw Input Archive (`Air Quality Forecasting_dataset.zip`)

| Folder in ZIP | File Count | Format | Raw Structure |
| --- | ---: | --- | --- |
| `AQI/` | 54 | `.xlsx` | Wide day × month calendar grid (`Day`, `January`–`December`) containing daily AQI values |
| `CPCB_PollutantData/` | 54 | `.csv` | Hourly timestamped pollutant & meteorological readings with units in column headers |

Total archive size: **14.29 MB** compressed (**57.09 MB** uncompressed; 110 ZIP entries including the 2 directories).

## External Storage (Google Drive)

| File | Size | Download Link |
| --- | ---: | --- |
| `Air Quality Forecasting_dataset.zip` | 14.29 MB | [Google Drive](https://drive.google.com/file/d/1yDV3pNT6nKHO3Gjo_akCpt1eYgCTHnHU/view?usp=drivesdk) |
| `Cleaned Hourly Pollutant_Data.csv` | 61.55 MB | [Google Drive](https://drive.google.com/file/d/1uDvb0OdqklTlpCvJS77Xs8oEIYKca4Bk/view?usp=drivesdk) |

**Shared Drive folder:** [Air Quality Forecasting](https://drive.google.com/drive/folders/1bYy99CftcGRQz0bCJS5adJxm81VQOXqE)

Verified Drive directory structure inside `Air Quality Forecasting/`:
- `Air Quality Forecasting_dataset.zip` (at folder root)
- `02_Processed Data/` (contains cleaned/merged CSVs, quality reports, plus `EDA Air Quality_Dataset.csv`, `ML_Ready_Dataset.csv`, splits, and `THSR_Cleaned AQI_2025.csv` — only the 3 approved processed CSVs and 5 reports are copied into `data_preprocessing/`)
- `04_Trained Models/` (teammates' modeling outputs — outside this folder's scope)
- `05_Visualizations/` (5 model evaluation PNGs; EDA plots are not yet saved here)

## Station-Year Availability Matrix (Valid AQI Days)

Out of 70 possible station-years (14 stations × 5 years, 2022–2026), **54** are present in the raw archive and **16** are missing:

| City | Station | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Bengaluru | BTMLayout | 327 | 297 | 245 | 263 | 257 |
| Chennai | AlandurBusDepot | 323 | — | — | 252 | **0** |
| Chennai | VelacheryResArea | 303 | — | 339 | 316 | 269 |
| Delhi | AnandVihar | 343 | 317 | 310 | 342 | 321 |
| Eloor | Udyogamandal | 316 | 214 | 268 | 266 | 150 |
| Ernakulam | Kacheripady | 275 | — | — | — | — |
| Kannur | Thavakkara | 346 | 270 | 201 | 284 | 250 |
| Kochi | Vytilla | 305 | 297 | 52 | — | — |
| Kolkata | RabindraBharatiUniversity | — | — | 357 | 356 | 330 |
| Kollam | Polayathode | 328 | 303 | 275 | 228 | 119 |
| Kozhikode | Palayam | 301 | 62 | — | — | — |
| Mumbai | Worli | 295 | — | 321 | 281 | 264 |
| Thiruvananthapuram | Kariavattom | 273 | — | 358 | 323 | 278 |
| Thrissur | CorporationGround | 206 | 314 | 302 | 315 | 290 |

*(Note: `—` = file absent from raw ZIP; `0` = file present, all days missing. `AlandurBusDepot` 2026 hourly CSV also has 0 non-null readings across all 24 measurement columns.)*

## Raw Filename Normalization Mapping

`01_Data_Cleaning.ipynb` maps raw pollutant CSV filename prefixes to canonical `(City, Station)` pairs:
- `Alandur` → (`Chennai`, `AlandurBusDepot`)
- `AnandVihar` → (`Delhi`, `AnandVihar`)
- `BTMLayout` → (`Bengaluru`, `BTMLayout`)
- `CorporationGround` → (`Thrissur`, `CorporationGround`)
- `Kacheripady` → (`Ernakulam`, `Kacheripady`)
- `Kariavattom` → (`Thiruvananthapuram`, `Kariavattom`)
- `Kollam` → (`Kollam`, `Polayathode`)
- `Palayam` → (`Kozhikode`, `Palayam`)
- `RabindraBharatiUniversity` → (`Kolkata`, `RabindraBharatiUniversity`)
- `Thavakkara` → (`Kannur`, `Thavakkara`)
- `Udyogamandal` → (`Eloor`, `Udyogamandal`)
- `Velachery` → (`Chennai`, `VelacheryResArea`)
- `Vytilla` → (`Kochi`, `Vytilla`)
- `Worli` → (`Mumbai`, `Worli`)

Raw AQI `.xlsx` prefix mapping: `THSR→Thrissur`, `EKM→Ernakulam`, `KKD→Kozhikode`, `KNR→Kannur`, `TVM→Thiruvananthapuram`; remaining prefixes uppercase-matched (`Delhi_AnandVihar_AQI_*.xlsx` normalized via `.upper()`).

## Verified Reference Checksums (SHA-256, first 16 hex)

- `Cleaned AQI_Data.csv`: `43fe9158577ed050`
- `Cleaned Hourly Pollutant_Data.csv` *(external)*: `779838cc8f2bafbd`
- `Daily Pollutant_Data.csv`: `a9cb8248ddd68b22`
- `Merged Air Quality_Dataset.csv`: `e47b36a32953469d`

## Lineage to Existing Repository Dataset

`data/ML_Ready_Dataset.csv` (already on `main`, 11,750 rows × 31 columns, `2022-01-01` to `2026-11-29`) matches `Merged Air Quality_Dataset.csv` across all 11,750 rows (float precision only; max diff `0.0` for `AQI`/`BP_24h` and `≤ 5.7e-14` for pollutants). It retains 10 stations (excluding `alandurbusdepot`, `kacheripady`, `palayam`, and `vytilla`), drops 1,180 additional rows, and adds lag/rolling/cyclical/target features. The feature-engineering script generating it is not included in `data_preprocessing/`.
