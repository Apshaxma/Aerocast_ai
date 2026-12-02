"""Local dashboard and versioned, typed inference interface."""

import json
import logging
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .data import CITIES, RAW, read
from .inference import Forecast, Request, Service

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="AeroCast AI", version="2.0.0")
app.mount("/assets", StaticFiles(directory=STATIC), name="assets")
logger = logging.getLogger("uvicorn.error")


@lru_cache(maxsize=1)
def service() -> Service:
    try:
        return Service(
            read(Path(os.getenv("AEROCAST_DATA", str(RAW)))),
            Path(os.getenv("AEROCAST_RUNS", "runs")),
        )
    except (OSError, KeyError, ValueError) as exc:
        raise HTTPException(
            503, "Verified dataset and compatible trained run required"
        ) from exc


@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(STATIC / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ready", "version": service().meta["id"]}


@app.get("/locations")
def locations() -> list[str]:
    return list(CITIES)


@app.get("/metadata")
def metadata() -> dict:
    m = service().meta
    return {
        k: m[k]
        for k in (
            "id",
            "winner",
            "features",
            "versions",
            "test",
            "training_last_label",
            "horizon_days",
            "dataset_version",
            "importance",
            "calibration",
            "interval_radius",
        )
    }


@app.get("/history/{city}")
def history(city: str, days: int = Query(default=90, ge=1, le=2500)) -> list[dict]:
    if city not in CITIES:
        raise HTTPException(404, "Unknown city")
    d = service().data
    subset = d[d.City == city].tail(days).copy()
    subset["Date"] = subset.Date.dt.strftime("%Y-%m-%d")
    return json.loads(subset.to_json(orient="records"))


@app.post("/forecast", response_model=Forecast)
def forecast(request: Request) -> Forecast:
    try:
        result = service().forecast(request)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    logger.info(
        json.dumps(
            {
                "event": "forecast",
                "version": result.version,
                "city": result.city,
                "issued": str(result.issued),
                "model": result.model,
            }
        )
    )
    return result


@app.get("/comparison")
def comparison() -> dict:
    return service().meta["validation"]


@app.get("/evaluation")
def evaluation() -> dict:
    s = service()
    return {
        "groups": s.meta["evaluation"],
        "test_models": s.meta["test_models"],
        "transfer_chennai": s.meta["transfer_chennai"],
        "predictions": json.loads(
            pd.read_csv(s.run / "predictions.csv").to_json(orient="records")
        ),
    }


@app.get("/quality/{city}")
def quality(city: str) -> dict:
    if city not in CITIES:
        raise HTTPException(404, "Unknown city")
    s = service()
    d = s.data[s.data.City == city]
    recent = s.features[s.features.City == city].tail(30)
    shift = {}
    for col, (low, high) in s.meta["ranges"].items():
        observed = recent[col].dropna()
        if len(observed):
            shift[col] = {
                "n": len(observed),
                "share_outside_training_1_99": float(
                    (~observed.between(low, high)).mean()
                ),
            }
    return {
        "city": city,
        "first": str(d.Date.min().date()),
        "last": str(d.Date.max().date()),
        "rows": len(d),
        "missing_dates": (d.Date.max() - d.Date.min()).days + 1 - len(d),
        "missing": d.isna().sum().to_dict(),
        "valid_aqi": int(np.isfinite(d.AQI).sum()),
        "recent_feature_shift": shift,
        "source": "Rohan Rao · CPCB · Kaggle v12",
    }
