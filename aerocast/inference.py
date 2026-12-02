import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from .data import CITIES, category
from .features import FEATURES, eligible, make_features
from .models import BASE, predict
from .registry import load


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    city: str = Field(min_length=1, max_length=80)
    issued: dt.date | None = None
    horizon: int = Field(default=1, ge=1, le=1)
    model: str = "selected"
    version: str | None = None


class Forecast(BaseModel):
    city: str
    issued: dt.date
    target: dt.date
    horizon: int
    model: str
    version: str
    value: float
    category: str
    lower: float | None
    upper: float | None
    explanation: dict[str, float]
    drift_flags: list[str]
    missing_features: list[str]


class Service:
    def __init__(self, data: pd.DataFrame, root: Path):
        self.run, self.meta, self.model = load(root)
        self.data = data[data.City.isin(CITIES)].copy()
        self.features = eligible(make_features(self.data), labels=False)

    def forecast(self, request: Request) -> Forecast:
        if request.city not in CITIES:
            raise KeyError("Unknown city")
        if request.version and request.version != self.meta["id"]:
            raise RuntimeError("Requested model version differs from active run")
        name = self.meta["winner"] if request.model == "selected" else request.model
        if name not in {*BASE, self.meta["winner"]}:
            raise ValueError(
                "Available models are the selected model and reference baselines"
            )
        rows = self.features[self.features.City == request.city]
        available = self.data[(self.data.City == request.city) & self.data.AQI.notna()]
        if available.empty:
            raise ValueError("No historical AQI for this city")
        issued = request.issued or available.Date.max().date()
        row = rows[(rows.Date.dt.date == issued) & (rows.Date >= self.meta["test"][0])]
        if row.empty:
            raise ValueError(
                "Issue date requires post-calibration history, current AQI and eligible lag observations"
            )
        estimator = self.model if name == self.meta["winner"] else None
        value = float(predict(name, estimator, row)[0])
        radius = self.meta["interval_radius"] if name == self.meta["winner"] else None
        effects = {}
        if estimator is None:
            col = BASE[name]
            effects[col] = value - self.meta["reference"][col]
        else:
            # One-feature substitutions are local sensitivities; they need not sum.
            substitutions = pd.concat(
                [row[FEATURES]] * len(FEATURES), ignore_index=True
            )
            for i, col in enumerate(FEATURES):
                substitutions.at[i, col] = self.meta["reference"][col]
            deltas = value - predict(name, estimator, substitutions)
            effects = dict(
                sorted(zip(FEATURES, deltas, strict=True), key=lambda v: -abs(v[1]))[:5]
            )
        values = row.iloc[0]
        flags = [
            col
            for col, (low, high) in self.meta["ranges"].items()
            if np.isfinite(values[col]) and not low <= values[col] <= high
        ]
        return Forecast(
            city=request.city,
            issued=issued,
            target=issued + dt.timedelta(days=1),
            horizon=1,
            model=name,
            version=self.meta["id"],
            value=value,
            category=category(value),
            lower=max(0, value - radius) if radius is not None else None,
            upper=min(500, value + radius) if radius is not None else None,
            explanation=effects,
            drift_flags=flags,
            missing_features=[c for c in FEATURES if pd.isna(values[c])],
        )
