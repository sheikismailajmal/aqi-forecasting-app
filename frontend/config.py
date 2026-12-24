"""Centralized theme tokens, typography, display-name mappings, and verified metadata."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths to local frontend assets
# ---------------------------------------------------------------------------
FRONTEND_DIR = Path(__file__).resolve().parent
ASSETS_DIR = FRONTEND_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
HERO_IMAGE_PATH = ASSETS_DIR / "hero_atmosphere.jpg"
IBM_PLEX_SANS_400_PATH = FONTS_DIR / "ibm-plex-sans-400.woff2"
IBM_PLEX_SANS_500_PATH = FONTS_DIR / "ibm-plex-sans-500.woff2"
IBM_PLEX_SANS_600_PATH = FONTS_DIR / "ibm-plex-sans-600.woff2"
IBM_PLEX_MONO_400_PATH = FONTS_DIR / "ibm-plex-mono-400.woff2"
IBM_PLEX_MONO_500_PATH = FONTS_DIR / "ibm-plex-mono-500.woff2"
BRAND_LOGO_DARK = ASSETS_DIR / "brand_dark.svg"
BRAND_LOGO_LIGHT = ASSETS_DIR / "brand_light.svg"
BRAND_ICON_DARK = ASSETS_DIR / "brand_icon_dark.svg"
BRAND_ICON_LIGHT = ASSETS_DIR / "brand_icon_light.svg"

# ---------------------------------------------------------------------------
# Application branding & required disclaimers
# ---------------------------------------------------------------------------
APP_TITLE = "STRATA — Air quality observatory"
APP_SHORT_TITLE = "STRATA"
APP_SUBTITLE = "Air quality observatory"
APP_ICON = ":material/air:"

HISTORICAL_DISCLAIMER = (
    "Historical CPCB dataset-based forecasting — not live air quality monitoring."
)
EDUCATIONAL_DISCLAIMER = (
    "For academic and informational purposes only. Consult official CPCB bulletins "
    "and healthcare professionals for medical or emergency decisions."
)

# ---------------------------------------------------------------------------
# Dual theme design tokens (centralized for CSS, Plotly charts & future maps)
# ---------------------------------------------------------------------------
DEFAULT_THEME = "dark"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "name": "Dark",
        "bg": "#17191B",
        "surface": "#222528",
        "surface_alt": "#2A2E32",
        "sidebar_bg": "#1C1F22",
        "text": "#E8E9E6",
        "text_secondary": "#A1A7AD",
        "text_muted": "#888F96",
        "border": "#35393D",
        "border_subtle": "#2B2F33",
        "accent": "#9BB1C1",
        "accent_hover": "#B5C7D4",
        "accent_soft": "rgba(155, 177, 193, 0.12)",
        "accent_border": "rgba(155, 177, 193, 0.30)",
        "accent_on": "#17191B",
        "danger_bg": "rgba(220, 38, 38, 0.13)",
        "danger_border": "rgba(248, 113, 113, 0.36)",
        "danger_text": "#FCA5A5",
        "warning_bg": "rgba(245, 158, 11, 0.10)",
        "warning_border": "rgba(251, 191, 36, 0.32)",
        "warning_text": "#FDE68A",
        "info_bg": "rgba(155, 177, 193, 0.12)",
        "info_border": "rgba(155, 177, 193, 0.28)",
        "info_text": "#CBD8E2",
        "pill_bg": "rgba(155, 177, 193, 0.12)",
        "pill_text": "#9BB1C1",
        "nav_active_bg": "rgba(155, 177, 193, 0.14)",
        "nav_hover_bg": "rgba(232, 233, 230, 0.06)",
        "row_hover_bg": "rgba(232, 233, 230, 0.04)",
        "hero_scrim": (
            "linear-gradient(108deg, rgba(23,25,27,0.88) 0%, "
            "rgba(23,25,27,0.70) 54%, rgba(23,25,27,0.44) 100%)"
        ),
        "hero_text": "#E8E9E6",
        "hero_sub": "#C5CACF",
        "hero_muted": "#A1A7AD",
        "chart_grid": "rgba(161, 167, 173, 0.14)",
        "chart_ref": "rgba(161, 167, 173, 0.32)",
        "chart_tooltip_bg": "#222528",
        "chart_tooltip_border": "#35393D",
        "chart_tooltip_text": "#E8E9E6",
        "muted_bar": "#43484E",
        "plotly_template": "plotly_dark",
    },
    "light": {
        "name": "Light",
        "bg": "#F3F3F0",
        "surface": "#FFFFFF",
        "surface_alt": "#EAEAE6",
        "sidebar_bg": "#F8F8F6",
        "text": "#252729",
        "text_secondary": "#62696E",
        "text_muted": "#62696E",
        "border": "#DADCD9",
        "border_subtle": "#E6E7E4",
        "accent": "#526D80",
        "accent_hover": "#425969",
        "accent_soft": "rgba(82, 109, 128, 0.09)",
        "accent_border": "rgba(82, 109, 128, 0.28)",
        "accent_on": "#FFFFFF",
        "danger_bg": "rgba(220, 38, 38, 0.07)",
        "danger_border": "rgba(220, 38, 38, 0.28)",
        "danger_text": "#B91C1C",
        "warning_bg": "rgba(217, 119, 6, 0.08)",
        "warning_border": "rgba(217, 119, 6, 0.30)",
        "warning_text": "#92400E",
        "info_bg": "rgba(82, 109, 128, 0.08)",
        "info_border": "rgba(82, 109, 128, 0.26)",
        "info_text": "#3B5262",
        "pill_bg": "rgba(82, 109, 128, 0.09)",
        "pill_text": "#526D80",
        "nav_active_bg": "rgba(82, 109, 128, 0.10)",
        "nav_hover_bg": "rgba(37, 39, 41, 0.04)",
        "row_hover_bg": "rgba(37, 39, 41, 0.03)",
        "hero_scrim": (
            "linear-gradient(108deg, rgba(243,243,240,0.92) 0%, "
            "rgba(243,243,240,0.78) 54%, rgba(243,243,240,0.52) 100%)"
        ),
        "hero_text": "#252729",
        "hero_sub": "#4A5054",
        "hero_muted": "#62696E",
        "chart_grid": "rgba(37, 39, 41, 0.09)",
        "chart_ref": "rgba(37, 39, 41, 0.24)",
        "chart_tooltip_bg": "#FFFFFF",
        "chart_tooltip_border": "#DADCD9",
        "chart_tooltip_text": "#252729",
        "muted_bar": "#C8CCC8",
        "plotly_template": "plotly_white",
    },
}


def get_theme_tokens(mode: str | None = None) -> dict[str, str]:
    """Return the centralized design tokens dictionary for the active theme."""
    key = (mode or DEFAULT_THEME).lower()
    return THEMES.get(key, THEMES[DEFAULT_THEME])


# Official CPCB scale definition (standard reference bands, not measured data)
CPCB_SCALE: list[tuple[str, str, str]] = [
    ("Good", "0–50", "#00B050"),
    ("Satisfactory", "51–100", "#92D050"),
    ("Moderate", "101–200", "#FFC000"),
    ("Poor", "201–300", "#FF6600"),
    ("Very Poor", "301–400", "#FF0000"),
    ("Severe", "401–500", "#990000"),
]

# ---------------------------------------------------------------------------
# Sidebar navigation definitions (ordered; Material Symbols — zero emojis)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class NavItem:
    key: str
    label: str
    icon: str
    url_path: str


NAV_ITEMS: list[NavItem] = [
    NavItem("overview", "Overview", ":material/space_dashboard:", "overview"),
    NavItem("forecast", "Forecast", ":material/air:", "forecast"),
    NavItem("trends", "Historical Trends", ":material/show_chart:", "historical-trends"),
    NavItem("pollutants", "Pollutants", ":material/science:", "pollutants"),
    NavItem("health", "Health Advisories", ":material/health_and_safety:", "health-advisories"),
    NavItem("model_performance", "Model Performance", ":material/analytics:", "model-performance"),
    NavItem("about", "About", ":material/info:", "about"),
]

# ---------------------------------------------------------------------------
# Friendly display-name mappings (original backend identifiers preserved)
# ---------------------------------------------------------------------------
CITY_DISPLAY_NAMES: dict[str, str] = {
    "bengaluru": "Bengaluru",
    "chennai": "Chennai",
    "delhi": "Delhi",
    "eloor": "Eloor",
    "kannur": "Kannur",
    "kolkata": "Kolkata",
    "kollam": "Kollam",
    "mumbai": "Mumbai",
    "thiruvananthapuram": "Thiruvananthapuram",
    "thrissur": "Thrissur",
}

STATION_DISPLAY_NAMES: dict[str, str] = {
    "btmlayout": "BTM Layout",
    "velacheryresarea": "Velachery Residential Area",
    "anandvihar": "Anand Vihar",
    "udyogamandal": "Udyogamandal",
    "thavakkara": "Thavakkara",
    "rabindrabharatiuniversity": "Rabindra Bharati University",
    "polayathode": "Polayathode",
    "worli": "Worli",
    "kariavattom": "Kariavattom",
    "corporationground": "Corporation Ground",
}

# Verified 1:1 station -> city lookup for UI shell display (mirrors ML dataset)
STATION_TO_CITY: dict[str, str] = dict(
    zip(STATION_DISPLAY_NAMES.keys(), CITY_DISPLAY_NAMES.keys())
)

# Historical-only stations present in data_preprocessing/ but NOT in the ML model
HISTORICAL_ONLY_STATIONS: tuple[str, ...] = (
    "alandurbusdepot",
    "kacheripady",
    "palayam",
    "vytilla",
)

# Extended display names for historical archive analysis (14 stations / 13 cities)
# Keeps CITY_DISPLAY_NAMES / STATION_DISPLAY_NAMES strictly at the 10 modeled stations.
HISTORICAL_CITY_EXTRAS: dict[str, str] = {
    "ernakulam": "Ernakulam",
    "kochi": "Kochi",
    "kozhikode": "Kozhikode",
}
HISTORICAL_STATION_EXTRAS: dict[str, str] = {
    "alandurbusdepot": "Alandur Bus Depot",
    "kacheripady": "Kacheripady",
    "palayam": "Palayam",
    "vytilla": "Vytilla",
}
ALL_CITY_DISPLAY_NAMES: dict[str, str] = {**CITY_DISPLAY_NAMES, **HISTORICAL_CITY_EXTRAS}
ALL_STATION_DISPLAY_NAMES: dict[str, str] = {**STATION_DISPLAY_NAMES, **HISTORICAL_STATION_EXTRAS}

# Path to cleaned historical AQI archive (preferred over ML_Ready_Dataset.csv for EDA)
PROJECT_ROOT = FRONTEND_DIR.parent
HISTORICAL_AQI_PATH = PROJECT_ROOT / "data_preprocessing" / "processed" / "Cleaned AQI_Data.csv"
INTEGRATED_DATASET_PATH = PROJECT_ROOT / "data_preprocessing" / "processed" / "Merged Air Quality_Dataset.csv"

# ---------------------------------------------------------------------------
# Project team
# ---------------------------------------------------------------------------
PROJECT_TEAM: list[str] = [
    "Ijmamul Huk Ansari",
    "Meenakshy S Nair",
    "Sheik Ismail Ajmal",
]

# Verified external & project links (no fabricated URLs)
REFERENCE_LINKS: list[tuple[str, str, str]] = [
    (
        "CPCB National Air Quality Data Repository",
        "https://airquality.cpcb.gov.in/ccr/#/caaqm-dashboard-all/caaqm-landing/caaqm-data-repository",
        "Official Central Pollution Control Board portal (Government of India).",
    ),
    (
        "CPCB — About National AQI (PDF)",
        "http://cpcb.nic.in/About_AQI.pdf",
        "Official overview of CPCB National Air Quality Index categories and methodology.",
    ),
    (
        "WHO — Ambient Air Quality & Health",
        "https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health",
        "Authoritative public health context on outdoor air pollution exposure.",
    ),
    (
        "LightGBM Official Documentation",
        "https://lightgbm.readthedocs.io/",
        "Documentation for the gradient-boosted tree library used by the trained model.",
    ),
    (
        "Project GitHub Repository",
        "https://github.com/sheikismailajmal/aqi-forecasting-app",
        "Source code, preprocessing pipeline, notebooks, and backend modules.",
    ),
    (
        "Project Google Drive Archive",
        "https://drive.google.com/drive/folders/1bYy99CftcGRQz0bCJS5adJxm81VQOXqE",
        "External storage for the raw CPCB ZIP archive and 61.55 MB hourly CSV.",
    ),
]


# ---------------------------------------------------------------------------
# Verified monitoring station coordinates (exact internal dataset IDs)
# Sources & precision levels are explicitly documented; locality-level
# approximations are labeled clearly and never presented as rooftop GPS.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class StationCoords:
    station_id: str
    lat: float
    lon: float
    precision: str  # "station" | "station_approx" | "locality_approx"
    source: str


STATION_COORDINATES: dict[str, StationCoords] = {
    "anandvihar": StationCoords(
        station_id="anandvihar",
        lat=28.6468,
        lon=77.3160,
        precision="station",
        source="CPCB/DPCC CAAQMS metadata (cited via NIH/PMC & OpenAQ)",
    ),
    "btmlayout": StationCoords(
        station_id="btmlayout",
        lat=12.9166,
        lon=77.6101,
        precision="station",
        source="CPCB/KSPCB CAAQMS registry reference (smartoneblr.com)",
    ),
    "velacheryresarea": StationCoords(
        station_id="velacheryresarea",
        lat=13.0052,
        lon=80.2398,
        precision="station",
        source="CPCB/TNPCB CAAQMS record (Sardar Patel Rd, opp. CLRI)",
    ),
    "worli": StationCoords(
        station_id="worli",
        lat=18.9936,
        lon=72.8128,
        precision="station_approx",
        source="MPCB/CPCB CAAQMS published study coordinates",
    ),
    "rabindrabharatiuniversity": StationCoords(
        station_id="rabindrabharatiuniversity",
        lat=22.6278,
        lon=88.3806,
        precision="station",
        source="WBPCB/CPCB WB011 Emerald Bower Campus (Copernicus/ChemRxiv)",
    ),
    "corporationground": StationCoords(
        station_id="corporationground",
        lat=10.5276,
        lon=76.2144,
        precision="locality_approx",
        source="Approximate Thrissur Corporation Ground locality (Wikipedia)",
    ),
    "thavakkara": StationCoords(
        station_id="thavakkara",
        lat=11.8680,
        lon=75.3708,
        precision="locality_approx",
        source="Approximate Thavakkara, Kannur locality (Mapcarta)",
    ),
    "polayathode": StationCoords(
        station_id="polayathode",
        lat=8.8787,
        lon=76.6073,
        precision="station_approx",
        source="KSPCB/CPCB dataset reference (listendata/OpenAQ)",
    ),
    "kariavattom": StationCoords(
        station_id="kariavattom",
        lat=8.5648,
        lon=76.8850,
        precision="station",
        source="Official KLCAAQMS02 station metadata (kerala.gov.in)",
    ),
    "udyogamandal": StationCoords(
        station_id="udyogamandal",
        lat=10.0743,
        lon=76.2980,
        precision="locality_approx",
        source="Approximate Udyogamandal industrial township (Mapcarta / kerala.gov.in FACT-TCC band)",
    ),
}

# Free, no-API-key CARTO GL basemap styles (requires attribution)
BASEMAP_STYLES: dict[str, str] = {
    "dark": "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
    "light": "https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
}
BASEMAP_ATTRIBUTION = "Basemap © OpenStreetMap contributors, © CARTO"


def format_city_name(city_id: str) -> str:
    """Return a user-friendly city label while keeping unknown IDs readable."""
    key = str(city_id).strip().lower()
    return ALL_CITY_DISPLAY_NAMES.get(key, str(city_id).replace("_", " ").title())


def format_station_name(station_id: str) -> str:
    """Return a user-friendly station label while preserving unknown IDs."""
    key = str(station_id).strip().lower()
    return ALL_STATION_DISPLAY_NAMES.get(key, str(station_id).replace("_", " ").title())


# ---------------------------------------------------------------------------
# Verified pollutant & weather metadata (checked against DATA_DICTIONARY.md)
# Column names match data/ML_Ready_Dataset.csv exactly.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class FeatureMeta:
    column: str
    label: str
    short_label: str
    averaging_window: str
    unit: str | None
    description: str
    sources: str = ""
    health_implications: str = ""
    unit_note: str | None = None


POLLUTANT_METADATA: dict[str, FeatureMeta] = {
    "PM2.5_24h": FeatureMeta(
        column="PM2.5_24h",
        label="Fine Particulate Matter (PM2.5)",
        short_label="PM2.5",
        averaging_window="24-hour avg",
        unit="µg/m³",
        description="Fine inhalable airborne particles with diameters of 2.5 micrometres or smaller.",
        sources="Common sources include combustion engines, power generation, biomass burning, industrial processes, and secondary chemical reactions in the atmosphere.",
        health_implications="Small size allows particles to reach deep into the lungs and enter the bloodstream, potentially aggravating respiratory and cardiovascular conditions.",
    ),
    "PM10_24h": FeatureMeta(
        column="PM10_24h",
        label="Coarse Particulate Matter (PM10)",
        short_label="PM10",
        averaging_window="24-hour avg",
        unit="µg/m³",
        description="Inhalable airborne particles with diameters of 10 micrometres or smaller (includes PM2.5).",
        sources="Common sources include road and construction dust, windblown soil, industrial emissions, and combustion.",
        health_implications="Can irritate the eyes, nose, throat, and upper airways, and worsen asthma or chronic lung disease on prolonged exposure.",
    ),
    "NO2_24h": FeatureMeta(
        column="NO2_24h",
        label="Nitrogen Dioxide (NO₂)",
        short_label="NO₂",
        averaging_window="24-hour avg",
        unit="µg/m³",
        description="A reactive reddish-brown gas belonging to the nitrogen oxides (NOx) family.",
        sources="Commonly emitted by road traffic, fuel combustion in power plants, and industrial boilers.",
        health_implications="High or prolonged exposure can irritate airways, reduce lung function, and increase susceptibility to respiratory infections.",
    ),
    "SO2_24h": FeatureMeta(
        column="SO2_24h",
        label="Sulfur Dioxide (SO₂)",
        short_label="SO₂",
        averaging_window="24-hour avg",
        unit="µg/m³",
        description="A pungent, colorless gas formed when sulfur-containing fuels are burned.",
        sources="Common sources include coal- and oil-fired power generation, metal smelting, refineries, and heavy-fuel transport.",
        health_implications="Can irritate the respiratory tract and trigger bronchoconstriction or breathing difficulty, particularly in people with asthma.",
    ),
    "NH3_24h": FeatureMeta(
        column="NH3_24h",
        label="Ammonia (NH₃)",
        short_label="NH₃",
        averaging_window="24-hour avg",
        unit="µg/m³",
        description="A colorless, pungent alkaline gas that also acts as a precursor to secondary particulate matter.",
        sources="Common sources include agricultural fertilizers, livestock waste, sewage treatment, waste decomposition, and certain chemical industries.",
        health_implications="At elevated concentrations, ammonia can irritate the eyes, nose, throat, and respiratory passages.",
    ),
    "CO_8h": FeatureMeta(
        column="CO_8h",
        label="Carbon Monoxide (CO)",
        short_label="CO",
        averaging_window="8-hour avg",
        unit="mg/m³",
        description="A colorless, odorless gas produced by incomplete combustion of carbon-containing fuels. Reported in mg/m³ (not directly comparable by raw value to µg/m³ pollutants).",
        sources="Common sources include motor vehicle exhaust, biomass burning, generators, and industrial combustion processes.",
        health_implications="Reduces oxygen-carrying capacity in the blood; elevated exposure can affect cardiovascular health and cause fatigue or dizziness.",
    ),
    "Ozone_8h": FeatureMeta(
        column="Ozone_8h",
        label="Ground-Level Ozone (O₃)",
        short_label="O₃",
        averaging_window="8-hour avg",
        unit="µg/m³",
        description="A secondary pollutant formed near ground level through sunlight-driven reactions between nitrogen oxides (NOx) and volatile organic compounds (VOCs).",
        sources="Not emitted directly; forms photochemically downstream of vehicle, industrial, and solvent emissions.",
        health_implications="Can trigger coughing, throat irritation, airway inflammation, and reduced lung function during outdoor exertion.",
    ),
}

WEATHER_METADATA: dict[str, FeatureMeta] = {
    "AT_24h": FeatureMeta(
        column="AT_24h",
        label="Ambient Temperature (AT)",
        short_label="Temperature",
        averaging_window="24-hour avg",
        unit="°C",
        description="Average near-surface air temperature.",
    ),
    "RH_24h": FeatureMeta(
        column="RH_24h",
        label="Relative Humidity (RH)",
        short_label="Humidity",
        averaging_window="24-hour avg",
        unit="%",
        description="Moisture content of air relative to saturation.",
    ),
    "WS_24h": FeatureMeta(
        column="WS_24h",
        label="Wind Speed (WS)",
        short_label="Wind Speed",
        averaging_window="24-hour avg",
        unit="m/s",
        description="Horizontal wind speed influencing pollutant dispersion.",
    ),
    "SR_24h": FeatureMeta(
        column="SR_24h",
        label="Solar Radiation (SR)",
        short_label="Solar Rad.",
        averaging_window="24-hour avg",
        unit="W/m²",
        description="Incoming solar irradiance at the monitoring station.",
    ),
    "BP_24h": FeatureMeta(
        column="BP_24h",
        label="Barometric Pressure (BP)",
        short_label="Pressure",
        averaging_window="24-hour avg",
        unit=None,
        description="Station barometric pressure (raw units are inconsistent).",
        unit_note=(
            "Unit unverified: raw CPCB headers state 'BP (mmHg)', but numeric "
            "values mix mmHg and hPa/mbar across stations and years; missing "
            "for all Kerala stations."
        ),
    ),
}

POLLUTANT_COLUMNS: list[str] = list(POLLUTANT_METADATA.keys())
WEATHER_COLUMNS: list[str] = list(WEATHER_METADATA.keys())

HIGH_POLLUTION_THRESHOLD = 200.0
