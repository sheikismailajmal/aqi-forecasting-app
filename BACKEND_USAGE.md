# Backend Usage Guide (`predictor.py`)

All ML model loading, LightGBM Delta+MAE prediction logic, dataset loading, and official CPCB health advisories are handled in `predictor.py`.

## Setup
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt