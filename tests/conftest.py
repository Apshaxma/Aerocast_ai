"""All fixtures here are synthetic and are never included in research metrics."""

import numpy as np
import pandas as pd
import pytest

from aerocast import splits
from aerocast.data import CITIES, POLLUTANTS, validate
from aerocast.experiment import train


@pytest.fixture
def raw():
    dates = pd.date_range("2019-11-01", periods=110)
    groups = []
    for i, city in enumerate([*CITIES, "Chennai"]):
        t = np.arange(len(dates))
        aqi = 70 + i * 14 + t * 0.55 + 3 * np.cos(t / 11)
        rows = {
            "City": city,
            "Date": dates.strftime("%Y-%m-%d"),
            "AQI": aqi,
            "AQI_Bucket": "Satisfactory",
        }
        rows.update({col: aqi * (j + 1) / 18 for j, col in enumerate(POLLUTANTS)})
        groups.append(pd.DataFrame(rows))
    return pd.concat(groups, ignore_index=True)


@pytest.fixture
def obs(raw):
    return validate(raw)


@pytest.fixture
def registry(tmp_path, obs, monkeypatch):
    monkeypatch.setattr(
        splits, "FOLDS", [("2019-12-05", "2019-12-18"), ("2019-12-18", "2020-01-01")]
    )
    monkeypatch.setattr(splits, "CAL", ("2020-01-01", "2020-01-20"))
    monkeypatch.setattr(splits, "TEST", ("2020-01-20", "2020-02-19"))
    root = tmp_path / "runs"
    meta = train(obs, root)
    return root, meta
