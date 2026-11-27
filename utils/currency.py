"""Rupiah (IDR) <-> Bangladeshi Taka (BDT) conversion.

The model was trained on Cost_without_study in Taka, while users type Rupiah.
The live rate comes from open.er-api.com (free, no API key) and is cached for
12 hours. If the request fails, a fallback rate recorded on 27 Nov 2026 is used.
"""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from typing import TypeVar

import pandas as pd

import streamlit as st

RATE_URL = "https://open.er-api.com/v6/latest/BDT"
FALLBACK_IDR_PER_BDT = 146.09
FALLBACK_DATE = "27 Nov 2026"


@dataclass(frozen=True)
class Rate:
    idr_per_bdt: float
    updated: str
    live: bool  # False when the fallback rate is in use


@st.cache_data(ttl="12h", show_spinner=False)
def get_rate() -> Rate:
    """Current IDR per 1 BDT, falling back to a fixed rate when offline."""
    try:
        req = urllib.request.Request(RATE_URL, headers={"User-Agent": "teduh-app"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.load(resp)
        rate = float(data["rates"]["IDR"])
        if data.get("result") != "success" or rate <= 0:
            raise ValueError("unexpected response")
        updated = str(data.get("time_last_update_utc", ""))[5:16]  # "27 Nov 2026"
        return Rate(rate, updated or "hari ini", True)
    except Exception:  # noqa: BLE001 - any network/parse problem -> fallback
        return Rate(FALLBACK_IDR_PER_BDT, FALLBACK_DATE, False)


Amount = TypeVar("Amount", float, pd.Series)


def idr_to_bdt(idr: Amount, rate: Rate | None = None) -> Amount:
    rate = rate or get_rate()
    return idr / rate.idr_per_bdt


def bdt_to_idr(bdt: Amount, rate: Rate | None = None) -> Amount:
    rate = rate or get_rate()
    return bdt * rate.idr_per_bdt


def rupiah(value: float) -> str:
    """Format as Rupiah with Indonesian thousand separators, e.g. Rp1.500.000."""
    return "Rp" + f"{value:,.0f}".replace(",", ".")


def rate_note(rate: Rate | None = None) -> str:
    rate = rate or get_rate()
    kind = "kurs" if rate.live else "kurs cadangan"
    value = f"{rate.idr_per_bdt:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"1 Taka ≈ Rp{value} ({kind} per {rate.updated})"
