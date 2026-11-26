"""Data loading helpers for the HousePrice AI project."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "HousePrices.csv"

NUMERIC_COLS = ["price", "lotsize", "bedrooms", "bathrooms", "stories", "garage"]
BINARY_COLS = ["driveway", "recreation", "fullbase", "gasheat", "aircon", "prefer"]
FEATURES = [
    "lotsize", "bedrooms", "bathrooms", "stories", "garage",
    "driveway", "recreation", "fullbase", "gasheat", "aircon", "prefer",
]

# Friendly names used in the UI
FEATURE_LABELS = {
    "lotsize": "Lot size",
    "bedrooms": "Bedrooms",
    "bathrooms": "Bathrooms",
    "stories": "Stories",
    "garage": "Garage spaces",
    "driveway": "Driveway",
    "recreation": "Recreation room",
    "fullbase": "Full basement",
    "gasheat": "Gas heating",
    "aircon": "Air conditioning",
    "prefer": "Preferred neighbourhood",
}


def load_raw() -> pd.DataFrame:
    """Raw dataset (yes/no columns kept as text)."""
    df = pd.read_csv(DATA_PATH)
    if "rownames" in df.columns:
        df = df.drop(columns="rownames")
    return df


def load_encoded() -> pd.DataFrame:
    """Dataset with yes/no columns converted to 1/0 (same as the R pipeline)."""
    df = load_raw()
    for col in BINARY_COLS:
        df[col] = (df[col].astype(str).str.lower() == "yes").astype(int)
    return df


def iqr_bounds(series: pd.Series) -> tuple[float, float]:
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    return float(q1 - 1.5 * iqr), float(q3 + 1.5 * iqr)


def skewness(series: pd.Series) -> float:
    x = series.dropna().to_numpy(dtype=float)
    m, s = x.mean(), x.std()
    return float(np.mean(((x - m) / s) ** 3)) if s else 0.0


def money(value: float, short: bool = True) -> str:
    """$68,122 -> '$68K' (short) or '$68,122'."""
    if short and abs(value) >= 1000:
        k = value / 1000
        return f"${k:,.0f}K" if abs(k) >= 100 else f"${k:,.1f}K"
    return f"${value:,.0f}"
