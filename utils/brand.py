"""Teduh brand assets (from the Teduh logo kit in assets/brand/)."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils.theme_watch import current_mode

BRAND_DIR = Path(__file__).resolve().parent.parent / "assets" / "brand"

FAVICON = BRAND_DIR / "favicon-48.png"
HEADER_LIGHT = BRAND_DIR / "teduh-header.png"  # mark + "Teduh", dark text
HEADER_DARK = BRAND_DIR / "teduh-header-dark.png"  # mark + "Teduh", light text
MARK_LIGHT = BRAND_DIR / "teduh-mark.svg"
MARK_DARK = BRAND_DIR / "teduh-mark-dark.svg"


def is_dark() -> bool:
    # Kept in sync with the viewer's light/dark switch by utils/theme_watch.py.
    return current_mode() == "dark"


def header_logo() -> None:
    """Brand lockup in the app header; swaps to the light-text version in dark mode."""
    st.logo(HEADER_DARK if is_dark() else HEADER_LIGHT, size="large")


def mark(width: int = 64) -> None:
    """The leaf-canopy mark on its own, e.g. above a page title."""
    st.image(
        str(MARK_DARK if is_dark() else MARK_LIGHT),
        width=width,
        alt="Logo Teduh: kanopi daun yang menaungi titik hangat",
    )
