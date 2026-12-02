"""Pinned acquisition and daily observation validation."""

import hashlib
import io
import os
import tempfile
import zipfile
from pathlib import Path

import httpx
import numpy as np
import pandas as pd

URL = "https://www.kaggle.com/api/v1/datasets/download/rohanrao/air-quality-data-in-india?datasetVersionNumber=12"
SHA = "0d84b21c3e4878bbad8df362f2ab05f61ad959538dddf5918e714077ed3c1847"
RAW = Path("data/raw/city_day.csv")
CITIES = ("Mumbai", "Delhi", "Hyderabad", "Bengaluru")
POLLUTANTS = [
    "PM2.5",
    "PM10",
    "NO",
    "NO2",
    "NOx",
    "NH3",
    "CO",
    "SO2",
    "O3",
    "Benzene",
    "Toluene",
    "Xylene",
]
SCHEMA = ["City", "Date", *POLLUTANTS, "AQI", "AQI_Bucket"]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def acquire(source: Path | None = None, dest: Path = RAW) -> Path:
    if source:
        content = source.read_bytes()
    else:
        response = httpx.get(URL, follow_redirects=True, timeout=120)
        response.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            content = archive.read("city_day.csv")
    if hashlib.sha256(content).hexdigest() != SHA:
        raise ValueError("Dataset checksum differs from version 12")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
        tmp.write(content)
    os.replace(tmp.name, dest)
    return dest


def validate(raw: pd.DataFrame) -> pd.DataFrame:
    if set(raw) != set(SCHEMA) or raw.columns.duplicated().any() or raw.empty:
        raise ValueError("Expected the complete city_day.csv schema")
    frame = raw[SCHEMA].drop_duplicates().copy()
    if (
        frame.City.isna().any()
        or not frame.City.map(lambda x: isinstance(x, str) and bool(x.strip())).all()
    ):
        raise ValueError("Missing city name")
    if not frame.Date.astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
        raise ValueError("Expected local dates in YYYY-MM-DD format")
    frame["Date"] = pd.to_datetime(
        frame.Date, format="%Y-%m-%d", errors="raise"
    ).dt.tz_localize("Asia/Kolkata")
    if frame.duplicated(["City", "Date"]).any():
        raise ValueError("Conflicting duplicate city-date")
    for col in [*POLLUTANTS, "AQI"]:
        values = pd.to_numeric(frame[col], errors="raise")
        frame[col] = values.where(np.isfinite(values) & (values >= 0))
    frame["AQI"] = frame.AQI.where(frame.AQI.between(0, 500))
    return frame.sort_values(["City", "Date"]).reset_index(drop=True)


def read(path: Path = RAW) -> pd.DataFrame:
    if digest(path) != SHA:
        raise ValueError("Unknown dataset version or measurement schema")
    return validate(pd.read_csv(path))


def category(value: float) -> str:
    if not np.isfinite(value) or not 0 <= value <= 500:
        return "Outside index range"
    rounded = int(np.floor(value + 0.5))
    for high, name in zip(
        [50, 100, 200, 300, 400, 500],
        ["Good", "Satisfactory", "Moderately polluted", "Poor", "Very poor", "Severe"],
        strict=True,
    ):
        if rounded <= high:
            return name
    raise ValueError("Invalid AQI")
