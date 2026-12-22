"""Main Streamlit entry point for AirQuality IQ using native st.navigation."""

from __future__ import annotations

from typing import Callable

import streamlit as st

from frontend.components import (
    inject_global_styles,
    render_footer,
    render_historical_mode_note,
)
from frontend.config import (
    APP_ICON,
    APP_TITLE,
    BRAND_ICON_DARK,
    BRAND_ICON_LIGHT,
    BRAND_LOGO_DARK,
    BRAND_LOGO_LIGHT,
    DEFAULT_THEME,
    NAV_ITEMS,
)
from frontend.views import (
    about,
    forecast,
    health,
    model_performance,
    overview,
    pollutants,
    trends,
)

PAGE_RENDERERS: dict[str, Callable[[str], None]] = {
    "overview": overview.render,
    "forecast": forecast.render,
    "trends": trends.render,
    "pollutants": pollutants.render,
    "health": health.render,
    "model_performance": model_performance.render,
    "about": about.render,
}


def _init_session_state() -> None:
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = DEFAULT_THEME
    if "sidebar_dark_toggle" not in st.session_state:
        st.session_state["sidebar_dark_toggle"] = st.session_state["theme_mode"] == "dark"


def _on_theme_toggle() -> None:
    st.session_state["theme_mode"] = (
        "dark" if st.session_state["sidebar_dark_toggle"] else "light"
    )


def _make_page_runner(page_key: str) -> Callable[[], None]:
    """Return a zero-argument callable bound to one page view and active theme."""

    def _run() -> None:
        theme_mode: str = st.session_state.get("theme_mode", DEFAULT_THEME)
        PAGE_RENDERERS[page_key](theme_mode)
        render_footer()

    _run.__name__ = f"page_{page_key}"
    return _run


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _init_session_state()

    theme_mode: str = st.session_state["theme_mode"]
    inject_global_styles(theme_mode)

    logo_path = BRAND_LOGO_DARK if theme_mode == "dark" else BRAND_LOGO_LIGHT
    icon_path = BRAND_ICON_DARK if theme_mode == "dark" else BRAND_ICON_LIGHT
    if logo_path.exists():
        st.logo(
            str(logo_path),
            size="medium",
            icon_image=str(icon_path) if icon_path.exists() else None,
        )

    pages = [
        st.Page(
            _make_page_runner(item.key),
            title=item.label,
            icon=item.icon,
            url_path=item.url_path,
            default=(item.key == "overview"),
        )
        for item in NAV_ITEMS
    ]
    selected_page = st.navigation(pages, position="sidebar", expanded=True)

    with st.sidebar:
        st.toggle(
            "Dark mode",
            key="sidebar_dark_toggle",
            on_change=_on_theme_toggle,
        )
        render_historical_mode_note()

    selected_page.run()


if __name__ == "__main__":
    main()
