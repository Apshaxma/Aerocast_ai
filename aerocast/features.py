"""Calendar-aligned, per-city causal predictors."""

import numpy as np
import pandas as pd

from .data import CITIES

GASES = ["PM2.5", "PM10", "NO2", "CO", "SO2", "O3"]
AQ = ["aqi_now", "lag1", "lag6", "lag7", "mean7", "std7", "min7", "max7", "ewm7"]
FEATURES = [
    *AQ,
    *[f"{c}_lag1" for c in GASES],
    "week_sin",
    "week_cos",
    "year_sin",
    "year_cos",
    *[f"city_{c}" for c in CITIES],
]


def make_features(frame: pd.DataFrame) -> pd.DataFrame:
    groups = []
    for city, rows in frame.groupby("City", sort=True):
        days = rows.set_index("Date").sort_index().asfreq("D")
        aqi = days.AQI
        block = pd.DataFrame({"aqi_now": aqi}, index=days.index)
        for lag in (1, 6, 7):
            block[f"lag{lag}"] = aqi.shift(lag)
        window = aqi.rolling(7, min_periods=3)
        for stat in ("mean", "std", "min", "max"):
            block[f"{stat}7"] = getattr(window, stat)()
        block["ewm7"] = aqi.ewm(span=7, adjust=False, ignore_na=False).mean()
        for col in GASES:
            block[f"{col}_lag1"] = days[col].shift(1)
        target_day = days.index + pd.Timedelta(days=1)
        for label, phase in [
            ("week", target_day.dayofweek / 7),
            ("year", (target_day.dayofyear - 1) / 365.2425),
        ]:
            block[f"{label}_sin"] = np.sin(2 * np.pi * phase)
            block[f"{label}_cos"] = np.cos(2 * np.pi * phase)
        for name in CITIES:
            block[f"city_{name}"] = float(name == city)
        block["City"] = city
        block["target_date"] = target_day
        block["y"] = aqi.shift(-1)
        groups.append(block.reset_index())
    return pd.concat(groups, ignore_index=True)


def eligible(frame: pd.DataFrame, labels: bool = True) -> pd.DataFrame:
    return frame.dropna(subset=["aqi_now", "lag6", "mean7"] + (["y"] if labels else []))


def season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month <= 5:
        return "Pre-monsoon"
    if month <= 9:
        return "Monsoon"
    return "Post-monsoon"
