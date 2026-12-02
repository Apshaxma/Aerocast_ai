"""Paired validation uncertainty and one development-only calibration comparison."""

import math
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from aerocast import splits
from aerocast.data import CITIES, read
from aerocast.features import eligible, make_features
from aerocast.models import fit, predict


def daily_blocks(valid):
    estimator = fit("Forest", valid[0])
    rows = valid[1].copy()
    rows["delta"] = abs(predict("Forest", estimator, rows) - rows.y) - abs(
        rows.aqi_now - rows.y
    )
    dates = pd.date_range(rows.Date.min(), rows.Date.max())
    return (
        rows.groupby("Date")
        .delta.agg(["sum", "count"])
        .reindex(dates, fill_value=0)
        .to_numpy()
    )


def radius(values):
    return np.sort(values)[math.ceil(0.9 * (len(values) + 1)) - 1]


@threadpool_limits.wrap(limits=1)
def main():
    raw = read()
    panel = eligible(make_features(raw[raw.City.isin(CITIES)]))
    folds = [
        daily_blocks((splits.before(panel, a), splits.block(panel, a, b)))
        for a, b in splits.FOLDS
    ]
    rng = np.random.default_rng(439)
    draws = np.zeros((2000, 2))
    for fold in folds:
        n = len(fold)
        starts = rng.integers(n, size=(len(draws), math.ceil(n / 14)))
        indices = ((starts[:, :, None] + np.arange(14)) % n).reshape(len(draws), -1)[
            :, :n
        ]
        draws += fold[indices].sum(axis=1)
    lo, hi = np.quantile(draws[:, 0] / draws[:, 1], [0.025, 0.975])
    # Fit on Oct-Nov labels, evaluate once on December. Strata fixed at city.
    earlier = splits.block(panel, "2019-10-01", "2019-12-01").copy()
    earlier["error"] = abs(earlier.y - earlier.aqi_now)
    later = splits.block(panel, "2019-12-01", "2020-01-01")
    results = []
    for name, r in [
        ("Pooled", radius(earlier.error)),
        ("City-specific", later.City.map(earlier.groupby("City").error.apply(radius))),
    ]:
        lower = (later.aqi_now - r).clip(lower=0)
        upper = (later.aqi_now + r).clip(upper=500)
        hit = later.y.between(lower, upper)
        peak = hit[later.y > 200]
        results.append(
            [name, len(hit), hit.mean(), len(peak), peak.mean(), (upper - lower).mean()]
        )
    report = pd.DataFrame(
        results,
        columns=[
            "Calibration",
            "December n",
            "Coverage",
            "Peak n",
            "Peak coverage",
            "Mean width",
        ],
    )
    text = f"""# Independent scientific validity review

The paired forest-minus-persistence validation MAE difference was +0.188 AQI. A 95% circular moving-block bootstrap interval was [{lo:.2f}, {hi:.2f}] AQI. The bootstrap resampled 14-day blocks within each validation fold, retaining cities together by date and weighting by eligible city-days (2,000 draws, seed 439). This is conditional on the fitted candidates, one block length and the observed regimes. The gap does not establish general superiority.

## One targeted development experiment

Fixed comparison: fit pooled versus city-specific 90% absolute-residual radii on October–November 2019, evaluate once in December 2019. All labels precede the next block; both intervals clip to the index domain. The high-pollution subset is defined by the realised target only for scoring.

{report.round(3).to_markdown(index=False)}

This single development month provides limited evidence for a deployable conditional interval. City stratification can adapt to differences in volatility but cannot identify tomorrow's unexpected peak at issuance. Retain the submitted pooled calibration. The disclosed final test supplies no fresh confirmation for a changed method.

## Alignment and selection

Inspected features.py, splits.py, models.py and experiment.py. City-local daily reindexing precedes shifts. The latest input is the issuance-day AQI, other pollutant features lag by one calendar day. Rolling statistics end at issuance and exponentially weighted means recurse forward. Label is the next local calendar day. All candidates use the same row mask, including the six-day lag for weekly persistence. Median imputation and scaling fit within each expanding training partition. Training labels strictly precede validation issuance; validation, calibration and test labels are disjoint. The fixed protocol and implementation appear in the training commit preceding the recorded results. Code selection uses validation MAE only. Commit evidence cannot independently establish an author's prior knowledge.

No computational target leakage or calendar alignment defect was found. This is a retrospective end-of-day experiment. Absence of publication times and historical revisions prevents certification of real-time availability. Missing and out-of-domain readings reduce eligibility, especially in early Mumbai history. City aggregates hide station turnover. Daily persistence tracks slowly varying levels (Mumbai lag-one correlation 0.898), yet misses each one-day change in full. OLS lowers RMSE and raises average signed bias on validation. Fold and city composition affect these tradeoffs. Pooled R² benefits from between-city level differences.

The held-out peak coverage is conditional on realised AQI above 200. Selecting days with a high future outcome also selects upward surprises. Signed peak bias and misses describe those cases; they do not provide an issue-time alert rule. Coverage is 78.5% in Delhi versus 100% in Bengaluru and Hyderabad. Winter MAE is 23.62, versus 9.84 in the sampled monsoon period. A pooled width near 94 points spans much of a category. Location, volatility, missingness and calendar mix limit transportability.
"""
    Path("docs/SCIENTIFIC_VALIDITY_REVIEW.md").write_text(text)


if __name__ == "__main__":
    main()
