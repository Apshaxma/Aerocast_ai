import io
import zipfile

import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from aerocast import data, splits
from aerocast.features import FEATURES, eligible, make_features, season


@pytest.mark.parametrize(
    "value,expected",
    [
        (0, "Good"),
        (50, "Good"),
        (50.5, "Satisfactory"),
        (100, "Satisfactory"),
        (101, "Moderately polluted"),
        (200, "Moderately polluted"),
        (201, "Poor"),
        (300, "Poor"),
        (301, "Very poor"),
        (400, "Very poor"),
        (401, "Severe"),
        (500, "Severe"),
        (501, "Outside index range"),
        (-1, "Outside index range"),
        (np.nan, "Outside index range"),
    ],
)
def test_categories(value, expected):
    assert data.category(value) == expected


def test_import_download(tmp_path, raw, monkeypatch):
    source = tmp_path / "in.csv"
    raw.to_csv(source, index=False)
    out = tmp_path / "data" / "out.csv"
    with pytest.raises(ValueError, match="checksum"):
        data.acquire(source, out)
    monkeypatch.setattr(data, "SHA", data.digest(source))
    assert len(data.read(data.acquire(source, out))) == len(raw)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        archive.writestr("city_day.csv", source.read_bytes())
    import httpx

    monkeypatch.setattr(
        data.httpx,
        "get",
        lambda *a, **k: httpx.Response(
            200,
            request=httpx.Request("GET", "https://example.org"),
            content=buf.getvalue(),
        ),
    )
    assert data.acquire(dest=out).read_bytes() == source.read_bytes()
    out.write_bytes(b"changed")
    with pytest.raises(ValueError, match="version"):
        data.read(out)


@pytest.mark.parametrize(
    "col,value",
    [
        ("Date", "2020-02-30"),
        ("Date", "2020-2-03"),
        ("Date", None),
        ("City", " "),
        ("PM10", "bad"),
    ],
)
def test_bad_values(raw, col, value):
    raw[col] = raw[col].astype(object)
    raw.loc[0, col] = value
    with pytest.raises(ValueError):
        data.validate(raw)


def test_schema_duplicates_and_order(raw):
    with pytest.raises(ValueError):
        data.validate(raw.drop(columns="PM2.5"))
    dedup = data.validate(
        pd.concat([raw, raw.iloc[:1]]).sample(frac=1, random_state=42)
    )
    assert len(dedup) == len(raw) and dedup.iloc[0].City == "Bengaluru"
    assert str(dedup.Date.dt.tz) == "Asia/Kolkata"
    with pytest.raises(ValueError, match="Conflicting"):
        data.validate(pd.concat([raw, raw.iloc[:1].assign(AQI=400)]))
    raw.loc[0, ["AQI", "CO", "PM10"]] = [501, -1, 800]
    row = data.validate(raw).query("City=='Mumbai'").iloc[0]
    assert pd.isna(row.AQI) and pd.isna(row.CO) and row.PM10 == 800


def test_lags_missing_intervals_and_mask(raw):
    raw = raw.drop(index=8)
    frame = make_features(data.validate(raw))
    m = frame[frame.City == "Mumbai"].reset_index(drop=True)
    assert np.isnan(m.iloc[0].lag1) and np.isnan(m.iloc[9].lag1)
    assert np.isnan(m.iloc[7].y)
    assert m.iloc[7].lag6 == m.iloc[1].aqi_now
    assert m.iloc[7].mean7 == pytest.approx(m.iloc[1:8].aqi_now.mean())
    assert m.iloc[7].std7 == pytest.approx(m.iloc[1:8].aqi_now.std())
    assert m.iloc[7].min7 == m.iloc[1:8].aqi_now.min()
    assert m.iloc[7].max7 == m.iloc[1:8].aqi_now.max()
    assert (
        m.iloc[10].target_date == m.iloc[11].Date and m.iloc[10].y == m.iloc[11].aqi_now
    )
    assert 7 not in eligible(m).index and 7 in eligible(m, False).index
    assert frame.groupby("City").head(1).lag6.isna().all()


def test_future_perturbation_and_other_city_invariance(obs):
    ref = make_features(obs)
    altered = obs.copy()
    altered.loc[
        (altered.Date > "2020-01-01") | (altered.City != "Mumbai"),
        ["AQI", *data.POLLUTANTS],
    ] = 420
    changed = make_features(altered)
    mask = (ref.Date <= "2020-01-01") & (ref.City == "Mumbai")
    assert_frame_equal(ref.loc[mask, FEATURES], changed.loc[mask, FEATURES])
    assert (ref.loc[mask, "y"] != changed.loc[mask, "y"]).any()


def test_purged_dates(obs):
    frame = eligible(make_features(obs))
    a = splits.before(frame, "2020-01-01")
    b = splits.block(frame, "2020-01-01", "2020-02-01")
    assert a.target_date.max() < b.Date.min()
    assert b.target_date.max().day == 31 and set(a.City) == set(b.City)
    assert [season(m) for m in [1, 4, 7, 11]] == [
        "Winter",
        "Pre-monsoon",
        "Monsoon",
        "Post-monsoon",
    ]
