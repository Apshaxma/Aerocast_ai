![AeroCast AI — historical air quality forecasting](docs/banner.svg)

![Python 3.12](https://img.shields.io/badge/Python-3.12-193b45) ![FastAPI](https://img.shields.io/badge/API-FastAPI-187366) ![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-187366) [![GitHub Actions CI](https://github.com/Apshaxma/AQI_PREDICTION_app/actions/workflows/ci.yml/badge.svg?branch=upgrade%2Fv2)](https://github.com/Apshaxma/AQI_PREDICTION_app/actions/workflows/ci.yml)

**Can a learned model beat tomorrow-equals-today for Indian city air quality?** On 1,778 historical validation forecasts, the random forest came closest. Persistence won on the prespecified MAE criterion by 0.19 AQI points. The dashboard serves that result and shows where it breaks down.

AeroCast AI is a local, reproducible **next-day forecasting study** for Mumbai, Delhi, Bengaluru and Hyderabad. It includes chronological model selection, calibrated prediction intervals, an unseen-city check, an inference API and a browser dashboard. The original eight-slider estimator is preserved in Git history and under legacy/. [Original audit](docs/INITIAL_AUDIT.md)

![AeroCast dashboard showing a real July 1, 2020 Mumbai forecast issuance](docs/figures/dashboard.png)

[Model performance screenshot](docs/figures/performance.png) · [Mobile screenshot](docs/figures/mobile.png) · [Five-minute demonstration](docs/DEMO_GUIDE.md)

The independent replay reproduced the forecast records byte for byte. The paired forest-minus-persistence MAE interval spans zero. Choosing the simpler forecast under the declared metric is a defensible outcome of benchmarking. [Independent audit](docs/INDEPENDENT_AUDIT.md) · [Scientific review](docs/SCIENTIFIC_VALIDITY_REVIEW.md)

## Run locally

Use Python 3.12 and uv. Run these commands in the upgraded checkout:

```bash
uv sync --locked
uv run aerocast download
uv run aerocast validate
uv run aerocast train
uv run aerocast forecast --city Mumbai --issued 2020-07-01
uv run aerocast dashboard
```

Open [the local dashboard](http://127.0.0.1:8000/) or [interactive API documentation](http://127.0.0.1:8000/docs). The download is a one-time, checksum-verified acquisition of the public v12 archive. After download, training and serving work offline. For local import, use `uv run aerocast download --from-file /path/to/city_day.csv`. The prepared checkout accompanying this release already contains the verified data and completed run under Git-ignored directories.

## Data and forecast contract

Rohan Rao's *Air Quality Data in India (2015–2020)* credits CPCB. Its Kaggle metadata labels the archive CC0 Public Domain. The pinned city_day.csv has **29,531 rows, 16 fields and 26 cities**, spanning January 2015 through July 1, 2020. Of 24,850 nonmissing AQI values, 543 exceed the 0–500 index domain. The experiment keeps the original bytes and excludes out-of-domain AQI from features and labels. Mumbai contributes 775 usable AQIs, starting May 7, 2018. [Dataset source](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) · [Data card and alternatives](docs/DATASET_CARD.md) · [Acquisition hash](data/README.md)

Issue the forecast after local day t's measurements are available and predict the publisher's measured AQI on day t+1. The only exposed horizon is one day. A July 1 issuance can support a July 2 forecast even though the archive ends on July 1. Later issue dates require new historical inputs. The archive supplies neither publication vintages nor weather forecasts.

```mermaid
flowchart LR
    A[Kaggle v12] --> B[Verify hash and schema]
    B --> C[City calendars and causal features]
    C --> D[Expanding validation]
    D --> E[Select on MAE]
    E --> F[Calibrate interval]
    F --> G[Frozen test evaluation]
    G --> H[Local run registry]
    C --> I[FastAPI inference]
    H --> I
    I --> J[Dashboard and CLI replay]
```

Daily reindexing prevents a row shift from silently jumping across a missing date. The candidates use current and lagged AQI, trailing statistics, exponentially weighted levels, previous-day pollutants, city indicators and cyclical target-date features. Each fold fits its own imputer and scaler. Training labels must precede the first issuance in the next block. Calibration is separate from both model selection and final testing. [Feature definitions](docs/MODEL_CARD.md) · [Frozen protocol](docs/UPGRADE_PLAN.md)

![Chronological partition of the archive](docs/figures/splits.png)

## What the experiment found

| Candidate | Validation MAE ↓ | Validation RMSE ↓ |
|---|---:|---:|
| Persistence | **15.67** | 26.51 |
| Random forest | 15.86 | 25.74 |
| Histogram gradient boosting | 16.15 | 25.86 |
| Ordinary least squares | 16.18 | **25.32** |
| Ridge, α=1 | 16.19 | 25.35 |
| Ridge, α=100 | 16.68 | 26.02 |
| Trailing seven-day mean | 20.88 | 33.44 |
| Weekly persistence | 28.63 | 45.58 |

On **727 untouched test city-days**, the selected forecast had **MAE 15.12**, RMSE 24.49, R² 0.868 and signed bias +0.81 AQI points. Its MAE skill relative to persistence is 0% because it is the reference itself. Mumbai MAE was 14.45 on 182 forecasts. The unseen-city Chennai check yielded MAE 10.85 on another 182 forecasts, scored separately.

The 90% interval had empirical coverage **92.6% overall** and **62.9% on the 70 observed AQIs above 200**. Mean overall width was 93.68 points. Peak undercoverage is a material limitation for pollution episodes. Shuffling issue-day AQI raised calibration MAE by 76.50 points. For the selected rule the local explanation is exact: Mumbai's observed 53 on July 1 produces a July 2 forecast of 53, with interval 6–100. [Evaluation and worst misses](docs/EVALUATION_REPORT.md) · [Resource measurements](docs/CANDIDATE_PROFILE.md)

![Forecast errors, validation performance and the Mumbai test period](docs/figures/evaluation.png)

## Reproduce and inspect

```bash
uv run aerocast prepare --output /tmp/aerocast-features.csv
uv run aerocast evaluate
uv run python scripts/report.py
uv run python scripts/profile_models.py
uv run pytest --cov=aerocast --cov-fail-under=85
uv run ruff check aerocast scripts tests
uv run mypy aerocast
uv run bandit -r aerocast -ll
```

Each run gets its own ID under runs/. Its metadata records source hash, Git revision, dates, parameters, dependencies, training references and metrics. A completed run becomes current atomically. The service caches the active run at startup or first request; restart after publishing a different run. Compare scores and predictions for reproducibility. Identifiers and wall-clock timings vary. [Recorded experiment](docs/experiment.json)

| HTTP interface | Use |
|---|---|
| GET /health, /locations, /metadata | Readiness, supported cities and active model version |
| GET /history/{city}?days=90 | Historical records in chronological order |
| POST /forecast | JSON fields city, issued, horizon, model, version; defaults use the last observed AQI date and the selected model |
| GET /comparison, /evaluation | Validation candidates and held-out test metrics with real predictions |
| GET /quality/{city} | Coverage, missing values and recent distribution checks |

By default, forecast uses the city's last observed AQI date, requires eligible lags and returns a validation error if that date lacks sufficient history. The API rejects unsupported horizons and unobserved issue dates. Version mismatches return 409. Missing data or an incompatible registry at startup yields 503. Logs record the issue date, city, model and version.

```bash
curl -sS http://127.0.0.1:8000/forecast \
  -H 'Content-Type: application/json' \
  -d '{"city":"Mumbai","issued":"2020-07-01","horizon":1}'
```

## Docker

After downloading data and training on the host, build and serve from the repository root. Use your local numeric user and group on Linux so the service can read the private run directory.

```bash
docker build --build-arg GIT_REVISION="$(git rev-parse HEAD)" -t aerocast-ai:local .
docker run --rm --user "$(id -u):$(id -g)" -p 127.0.0.1:8000:8000 \
  -v "$PWD/data/raw:/app/data/raw:ro" -v "$PWD/runs:/app/runs:ro" aerocast-ai:local
```

## Evidence and documentation

| Area | Read |
|---|---|
| Scientific design | [Dataset card](docs/DATASET_CARD.md), [dictionary](docs/DATA_DICTIONARY.md), [EDA](docs/EXPLORATORY_DATA_ANALYSIS.md), [model card](docs/MODEL_CARD.md) |
| Evaluation | [Experiment protocol](docs/UPGRADE_PLAN.md), [evaluation](docs/EVALUATION_REPORT.md), [candidate resources](docs/CANDIDATE_PROFILE.md) |
| Engineering | [Initial audit](docs/INITIAL_AUDIT.md), [final audit](docs/FINAL_AUDIT.md), [security](docs/SECURITY_REVIEW.md), [release evidence](docs/RELEASE_READINESS.md) |
| Portfolio | [Project case study](docs/PROJECT_CASE_STUDY.md), [learning guide](docs/LEARNING_GUIDE.md), [interview questions](docs/INTERVIEW_PREPARATION.md), [demo](docs/DEMO_GUIDE.md) |
| Use and attribution | [Known limitations](docs/KNOWN_LIMITATIONS.md), [AI assistance disclosure](docs/AI_ASSISTANCE.md), [contributing](CONTRIBUTING.md) |

This is a historical research demonstration. Peak uncertainty, uneven monitoring, one daily horizon and a partial-year final test limit its use. The CI badge links to the configured GitHub workflow; hosted results require an approved push. All implementation and verification reported here occurred locally.
