# From an estimation demo to a forecasting experiment

The original interface returned a number when a user adjusted eight pollutant and weather sliders. Its strongest-looking statistic was also its central scientific problem: the target could be almost reconstructed from the simultaneous values, and nothing in the file established which observation came next.

The redesign starts with a checkable Indian city-day archive. It preserves the original estimator as historical material, builds a separate time-indexed dataset and fixes the forecast contract before training. Four cities provide a longer shared training history while keeping Mumbai identifiable in the results. Every candidate faces the same target dates. A separate validation block calibrates uncertainty after model selection.

The lowest validation MAE came from the simplest possible rule. The forest was close, and OLS performed better under squared error. Shipping persistence preserves the meaning of the chosen objective. On the final period, it erred by 15.12 AQI points on average. Its uncertainty analysis supplies a more useful portfolio discussion than a single headline score: an interval with 92.6% overall coverage covered only 44 of 70 peaks.

The training registry, API, browser dashboard and tests use the same feature contract. A recruiter can inspect the experiment in the README; a reviewer can regenerate the data hash, folds and metrics. The data card and limitations make the claims testable.

## Résumé bullets

- Built a reproducible Python forecasting pipeline for next-day AQI across four Indian cities using a hash-verified 29,531-row historical archive, calendar-aligned features and purged chronological validation.
- Benchmarked eight forecasting configurations across 1,778 validation city-days and evaluated the selected persistence baseline on 727 held-out forecasts, measuring MAE of 15.12 AQI points and 62.9% interval coverage during pollution peaks.
- Delivered a typed FastAPI service, responsive dashboard and Docker workflow with versioned model artifacts, input-distribution checks and automated tests for leakage, inference and artifact compatibility.

## Independent review

A paired date-block analysis showed the forest and persistence had statistically unresolved differences in validation MAE. Testing one alternative calibration on development dates alone exposed a tradeoff between city-specific peak coverage and pooled coverage. This evidence supports retaining the original simple model and reporting the limits of its interval.
