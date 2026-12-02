import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .features import FEATURES

BASE = {"Persistence": "aqi_now", "Weekly": "lag6", "Rolling": "mean7"}
NAMES = [*BASE, "OLS", "Ridge-1", "Ridge-100", "Forest", "Boosting"]


def fit(name: str, data: pd.DataFrame, impute: str = "median") -> Pipeline | None:
    if name in BASE:
        return None
    candidates = {
        "OLS": LinearRegression(),
        "Ridge-1": Ridge(alpha=1),
        "Ridge-100": Ridge(alpha=100),
        "Forest": RandomForestRegressor(
            n_estimators=64, max_depth=9, min_samples_leaf=8, random_state=42, n_jobs=1
        ),
        "Boosting": HistGradientBoostingRegressor(
            max_iter=100,
            max_leaf_nodes=15,
            l2_regularization=2,
            early_stopping=False,
            random_state=42,
        ),
    }
    model = Pipeline(
        [
            ("impute", SimpleImputer(strategy=impute, keep_empty_features=True)),
            ("scale", StandardScaler()),
            ("regressor", candidates[name]),
        ]
    )
    return model.fit(data[FEATURES], data.y)


def predict(name: str, model: Pipeline | None, data: pd.DataFrame) -> np.ndarray:
    if model is None:
        return data[BASE[name]].to_numpy(dtype=float)
    return np.clip(model.predict(data[FEATURES]), 0, 500)


def metrics(actual, predicted, persistence) -> dict:
    residual = np.asarray(predicted) - np.asarray(actual)
    mae = float(np.abs(residual).mean())
    denom = np.abs(np.asarray(persistence) - actual).mean()
    var = np.var(actual)
    return {
        "n": len(actual),
        "mae": mae,
        "rmse": float(np.sqrt(np.mean(residual**2))),
        "r2": float(1 - np.mean(residual**2) / var) if var else None,
        "bias": float(residual.mean()),
        "skill": float(1 - mae / denom) if denom else None,
    }
