import numpy as np
import pytest
from fastapi.testclient import TestClient

from aerocast import api, cli, models
from aerocast import registry as store
from aerocast.features import FEATURES, eligible, make_features
from aerocast.inference import Request, Service


def test_metrics_and_baselines(obs):
    data = eligible(make_features(obs))
    for k, col in models.BASE.items():
        np.testing.assert_array_equal(
            models.predict(k, models.fit(k, data), data), data[col]
        )
    s = models.metrics(np.array([1.0, 3.0]), [2.0, 2.0], [0.0, 1.0])
    assert s["mae"] == s["rmse"] == 1 and s["r2"] == s["bias"] == 0
    assert s["skill"] == pytest.approx(1 / 3)
    s = models.metrics(np.ones(3), np.ones(3), np.ones(3))
    assert s["skill"] is None and s["r2"] is None


def test_seeded_forest_and_train_only_transform(obs):
    data = eligible(make_features(obs))
    fit = data.iloc[:100].copy()
    fit.iloc[0, fit.columns.get_loc("CO_lag1")] = np.nan
    one = models.fit("Forest", fit)
    two = models.fit("Forest", fit)
    assert one[0].statistics_[FEATURES.index("CO_lag1")] == pytest.approx(
        fit.CO_lag1.median()
    )
    np.testing.assert_array_equal(
        one.predict(data[FEATURES]), two.predict(data[FEATURES])
    )


def test_pipeline_artifact_and_service(obs, registry):
    root, m = registry
    run, info, model = store.load(root)
    assert info["winner"] == min(
        m["validation"], key=lambda n: m["validation"][n]["mae"]
    )
    assert info["calibration_n"] > 0 and info["evaluation"]["overall"]["n"] > 0
    s = Service(obs, root)
    f = s.forecast(Request(city="Mumbai"))
    assert f.lower <= f.value <= f.upper and (f.target - f.issued).days == 1
    base = s.forecast(Request(city="Mumbai", model="Weekly"))
    assert base.model == "Weekly" and base.lower is None
    with pytest.raises(ValueError):
        s.forecast(Request(city="Mumbai", issued="2019-12-01"))
    assert model is not None
    path = run / "model.skops"
    path.write_bytes(path.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="checksum"):
        store.load(root)
    info["format"] = 12
    store.write_json(run / "metadata.json", info)
    with pytest.raises(ValueError, match="Incompatible"):
        store.load(root)
    (root / "current").write_text("../test")
    with pytest.raises(ValueError, match="pointer"):
        store.load(root)


def test_api_offline_and_cli(obs, registry, monkeypatch, tmp_path, capsys):
    root, m = registry
    api.service.cache_clear()
    monkeypatch.setenv("AEROCAST_RUNS", str(root))
    monkeypatch.setattr(api, "read", lambda path: obs)
    client = TestClient(api.app)
    for url in [
        "/",
        "/health",
        "/locations",
        "/metadata",
        "/history/Mumbai?days=4",
        "/quality/Mumbai",
        "/comparison",
        "/evaluation",
    ]:
        assert client.get(url).status_code == 200
    assert len(client.get("/history/Mumbai?days=4").json()) == 4
    for url, code in [
        ("/history/Mumbai?days=0", 422),
        ("/history/Unknown", 404),
        ("/quality/Unknown", 404),
    ]:
        assert client.get(url).status_code == code
    for req, code in [
        ({}, 422),
        ({"city": "Mumbai"}, 200),
        ({"city": "Bad"}, 404),
        ({"city": "Mumbai", "horizon": 2}, 422),
        ({"city": "Mumbai", "issued": "2030-01-01"}, 422),
        ({"city": "Mumbai", "model": "Bad"}, 422),
        ({"city": "Mumbai", "version": "old"}, 409),
    ]:
        assert client.post("/forecast", json=req).status_code == code
    monkeypatch.setattr(cli, "read", lambda p: obs)
    for args in [
        ["evaluate"],
        ["validate"],
        ["forecast", "--city", "Delhi"],
        ["prepare", "--output", str(tmp_path / "prepared.csv")],
    ]:
        cli.main(["--runs", str(root), *args])
    assert (tmp_path / "prepared.csv").is_file() and m[
        "winner"
    ] in capsys.readouterr().out
    api.service.cache_clear()
    monkeypatch.setenv("AEROCAST_RUNS", str(tmp_path / "absent"))
    assert client.get("/health").status_code == 503
    api.service.cache_clear()


def test_baseline_artifact(obs, registry):
    root, meta = registry
    run = root / meta["id"]
    meta["winner"] = "Persistence"
    store.write_json(run / "metadata.json", meta)
    s = Service(obs, root)
    f = s.forecast(Request(city="Delhi"))
    assert s.model is None and f.explanation.keys() == {"aqi_now"}
    assert f.value == obs[obs.City == "Delhi"].iloc[-1].AQI


def test_unapproved_types(obs, registry, monkeypatch):
    root, _ = registry
    monkeypatch.setattr(
        store.sio, "get_untrusted_types", lambda **kw: ["unapproved.Type"]
    )
    with pytest.raises(ValueError, match="Unapproved"):
        store.load(root)


@pytest.mark.parametrize("name", ["OLS", "Ridge-1", "Forest", "Boosting"])
def test_supported_artifact_roundtrip(name, obs, tmp_path):
    import skops.io as sio
    from threadpoolctl import threadpool_limits

    from aerocast.data import SHA, digest

    rows = eligible(make_features(obs))
    run_id = "a" * 32
    staging = tmp_path / "staging"
    staging.mkdir()
    with threadpool_limits(limits=1):
        model = models.fit(name, rows)
        path = staging / "model.skops"
        sio.dump(model, path)
        store.write_json(
            staging / "metadata.json",
            {
                "id": run_id,
                "format": 1,
                "features": FEATURES,
                "dataset_sha256": SHA,
                "versions": store.versions(),
                "winner": name,
                "model_sha256": digest(path),
            },
        )
        store.publish(tmp_path, staging, run_id)
        _, _, loaded = store.load(tmp_path)
        np.testing.assert_array_equal(
            models.predict(name, model, rows), models.predict(name, loaded, rows)
        )
