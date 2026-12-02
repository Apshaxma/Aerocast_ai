"""One bounded expanding-window experiment; immutable, atomic publication."""

import importlib.metadata as md
import math
import os
import platform
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import skops.io as sio
from sklearn.inspection import permutation_importance
from threadpoolctl import threadpool_limits

from . import splits
from .data import CITIES, SHA, digest
from .features import FEATURES, eligible, make_features, season
from .models import BASE, NAMES, fit, metrics, predict
from .registry import publish, versions, write_json


def benchmark(name, data, impute):
    start = time.perf_counter()
    model = fit(name, data, impute)
    return model, time.perf_counter() - start


def grouped_results(rows: pd.DataFrame) -> dict:
    result = {}
    groups = [("overall", rows), ("peak", rows[rows.y > 200])]
    groups += [(f"city/{key}", g) for key, g in rows.groupby("City")]
    groups += [
        (f"season/{key}", g)
        for key, g in rows.groupby(rows.target_date.dt.month.map(season))
    ]
    for label, part in groups:
        if len(part):
            score = metrics(part.y, part.predicted, part.aqi_now)
            score.update(
                coverage=float(part.y.between(part.lower, part.upper).mean()),
                width=float((part.upper - part.lower).mean()),
            )
            result[label] = score
    return result


def evaluate_rows(name, model, data, radius):
    frame = data[["City", "Date", "target_date", "y", "aqi_now"]].copy()
    frame["predicted"] = predict(name, model, data)
    frame["lower"] = (frame.predicted - radius).clip(lower=0)
    frame["upper"] = (frame.predicted + radius).clip(upper=500)
    frame["residual"] = frame.predicted - frame.y
    return frame


def importance(name, model, data):
    if model is None:
        rng = np.random.default_rng(42)
        base = data[BASE[name]].to_numpy()
        y = data.y.to_numpy()
        return {
            BASE[name]: float(
                np.mean([np.abs(rng.permutation(base) - y).mean() for _ in range(5)])
                - np.abs(base - y).mean()
            )
        }

    # Use deployed clipped forecast and MAE as the score.
    def score(est, x, y):
        return -np.abs(np.clip(est.predict(x), 0, 500) - y).mean()

    values = permutation_importance(
        model, data[FEATURES], data.y, scoring=score, random_state=42, n_repeats=5
    )
    return dict(
        sorted(
            zip(FEATURES, values.importances_mean, strict=True),
            key=lambda item: -item[1],
        )
    )


def revision():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True
        ).strip()  # nosec B603 B607
    except (OSError, subprocess.CalledProcessError):
        return os.environ.get("AEROCAST_REVISION", "unavailable")


@threadpool_limits.wrap(limits=1)
def train(observations: pd.DataFrame, root: Path, impute: str = "median") -> dict:
    all_rows = eligible(make_features(observations))
    data = all_rows[all_rows.City.isin(CITIES)]
    scores, fold_scores = {}, []
    for name in NAMES:
        predictions: list[float] = []
        labels, refs, times = [], [], []
        for start, end in splits.FOLDS:
            train_rows = splits.before(data, start)
            valid = splits.block(data, start, end)
            model, seconds = benchmark(name, train_rows, impute)
            estimates = predict(name, model, valid)
            predictions.extend(estimates)
            labels.extend(valid.y)
            refs.extend(valid.aqi_now)
            times.append(seconds)
            fold_scores.append(
                dict(
                    model=name,
                    start=start,
                    end=end,
                    train_n=len(train_rows),
                    **metrics(valid.y, estimates, valid.aqi_now),
                )
            )
        scores[name] = dict(
            **metrics(np.array(labels), predictions, refs), fit_seconds=sum(times)
        )
    winner = min(NAMES, key=lambda n: scores[n]["mae"])
    fitting = splits.before(data, splits.CAL[0])
    calibration = splits.block(data, *splits.CAL)
    model, seconds = benchmark(winner, fitting, impute)
    cal_errors = np.sort(abs(calibration.y - predict(winner, model, calibration)))
    k = math.ceil((len(cal_errors) + 1) * 0.90)
    if k > len(cal_errors):
        raise ValueError("Insufficient calibration examples")
    radius = float(cal_errors[k - 1])
    weights = importance(winner, model, calibration)
    final = splits.block(data, *splits.TEST)
    forecast = evaluate_rows(winner, model, final, radius)
    comparisons = {
        n: metrics(final.y, predict(n, None, final), final.aqi_now) for n in BASE
    }
    comparisons[winner] = metrics(final.y, forecast.predicted, final.aqi_now)
    transfer = splits.block(all_rows[all_rows.City == "Chennai"], *splits.TEST)
    latency = []
    one = calibration.iloc[:1]
    for _ in range(40):
        start_time = time.perf_counter()
        predict(winner, model, one)
        latency.append((time.perf_counter() - start_time) * 1000)
    root.mkdir(parents=True, exist_ok=True)
    run_id = uuid.uuid4().hex
    stage = Path(tempfile.mkdtemp(dir=root, prefix=".building-"))
    try:
        if model is not None:
            sio.dump(model, stage / "model.skops")
        summary = {
            "format": 1,
            "id": run_id,
            "dataset_version": 12,
            "dataset_sha256": SHA,
            "revision": revision(),
            "features": FEATURES,
            "cities": CITIES,
            "winner": winner,
            "imputation": impute,
            "seed": 42,
            "training_start": str(fitting.Date.min().date()),
            "training_last_label": str(fitting.target_date.max().date()),
            "folds": splits.FOLDS,
            "calibration": splits.CAL,
            "test": splits.TEST,
            "horizon_days": 1,
            "versions": versions(),
            "environment": {
                "python": platform.python_version(),
                "platform": platform.platform(),
                "dependencies": {
                    p.metadata["Name"]: p.version for p in md.distributions()
                },
            },
            "interval_radius": radius,
            "calibration_n": len(calibration),
            "nominal_coverage": 0.9,
            "validation": scores,
            "fold_scores": fold_scores,
            "test_models": comparisons,
            "evaluation": grouped_results(forecast),
            "transfer_chennai": metrics(
                transfer.y, predict(winner, model, transfer), transfer.aqi_now
            )
            if len(transfer)
            else None,
            "importance": weights,
            "reference": fitting[FEATURES].median().fillna(0).to_dict(),
            "ranges": {
                col: list(fitting[col].quantile([0.01, 0.99]).fillna(0))
                for col in FEATURES
            },
            "parameters": model[-1].get_params() if model is not None else {},
            "coefficients": dict(zip(FEATURES, model[-1].coef_, strict=True))
            if model is not None and hasattr(model[-1], "coef_")
            else {},
            "fit_seconds": seconds,
            "inference_ms_median": float(np.median(latency)),
            "process_rss_mib": psutil.Process().memory_info().rss / 2**20,
            "model_bytes": (stage / "model.skops").stat().st_size
            if model is not None
            else 0,
            "model_sha256": digest(stage / "model.skops")
            if model is not None
            else None,
        }
        write_json(stage / "metadata.json", summary)
        forecast.to_csv(stage / "predictions.csv", index=False)
        publish(root, stage, run_id)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return summary
