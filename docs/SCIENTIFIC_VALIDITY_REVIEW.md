# Independent scientific validity review

The paired forest-minus-persistence validation MAE difference was +0.188 AQI. A 95% circular moving-block bootstrap interval was [-0.26, 0.61] AQI. The bootstrap resampled 14-day blocks within each validation fold, retaining cities together by date and weighting by eligible city-days (2,000 draws, seed 439). This is conditional on the fitted candidates, one block length and the observed regimes. The gap does not establish general superiority.

## One targeted development experiment

Fixed comparison: fit pooled versus city-specific 90% absolute-residual radii on October–November 2019, evaluate once in December 2019. All labels precede the next block; both intervals clip to the index domain. The high-pollution subset is defined by the realised target only for scoring.

| Calibration   |   December n |   Coverage |   Peak n |   Peak coverage |   Mean width |
|:--------------|-------------:|-----------:|---------:|----------------:|-------------:|
| Pooled        |          118 |      0.856 |       35 |           0.714 |       85.881 |
| City-specific |          118 |      0.805 |       35 |           0.857 |       85.636 |

This single development month provides limited evidence for a deployable conditional interval. City stratification can adapt to differences in volatility but cannot identify tomorrow's unexpected peak at issuance. Retain the submitted pooled calibration. The disclosed final test supplies no fresh confirmation for a changed method.

## Alignment and selection

Inspected features.py, splits.py, models.py and experiment.py. City-local daily reindexing precedes shifts. The latest input is the issuance-day AQI, other pollutant features lag by one calendar day. Rolling statistics end at issuance and exponentially weighted means recurse forward. Label is the next local calendar day. All candidates use the same row mask, including the six-day lag for weekly persistence. Median imputation and scaling fit within each expanding training partition. Training labels strictly precede validation issuance; validation, calibration and test labels are disjoint. The fixed protocol and implementation appear in the training commit preceding the recorded results. Code selection uses validation MAE only. Commit evidence cannot independently establish an author's prior knowledge.

No computational target leakage or calendar alignment defect was found. This is a retrospective end-of-day experiment. Absence of publication times and historical revisions prevents certification of real-time availability. Missing and out-of-domain readings reduce eligibility, especially in early Mumbai history. City aggregates hide station turnover. Daily persistence tracks slowly varying levels (Mumbai lag-one correlation 0.898), yet misses each one-day change in full. OLS lowers RMSE and raises average signed bias on validation. Fold and city composition affect these tradeoffs. Pooled R² benefits from between-city level differences.

The held-out peak coverage is conditional on realised AQI above 200. Selecting days with a high future outcome also selects upward surprises. Signed peak bias and misses describe those cases; they do not provide an issue-time alert rule. Coverage is 78.5% in Delhi versus 100% in Bengaluru and Hyderabad. Winter MAE is 23.62, versus 9.84 in the sampled monsoon period. A pooled width near 94 points spans much of a category. Location, volatility, missingness and calendar mix limit transportability.
