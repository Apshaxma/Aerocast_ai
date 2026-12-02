# Next-day Indian city AQI

**Selected rule:** ŷ(c,t+1) = AQI(c,t). A city's freshest measurement was the lowest-MAE candidate on the prespecified expanding folds. Serve the rule with its held-out interval calibration and versioned feature contract. Users can replay the two other naive rules without a calibrated interval. A future training run can select a fitted candidate through the same interface.

## Feature availability and intended use

| Feature family | Construction at end of issue day t | Purpose |
|---|---|---|
| Latest and lagged AQI | a(t), a(t−1), a(t−6), a(t−7) | Level, recent change and weekly recurrence. t−6 shares the target weekday. |
| Seven-day window | Mean, sample SD, minimum and maximum of available a(t−6)…a(t), at least three observations | Background level, volatility and recent range |
| Exponential mean | span 7, α=2/8, uncentred recursion, adjusted=False, calendar gaps retained | Emphasize recent observations |
| Pollutants | PM2.5, PM10, NO2, CO, SO2 and O3 at t−1 | Historical composition, leaving one day between measurement and issuance |
| Calendar | sine and cosine of target weekday/7 and (day-of-year−1)/365.2425, each multiplied by 2π before trigonometric transformation | Continuous weekly and annual cycles |
| City | Four fixed city indicators | Location offsets and interactions in the learned candidates |

Each city is sorted and reindexed to full daily intervals before shifting or rolling. Target is the next calendar day's measured AQI. A missing label never becomes a training observation. The EDA uses month and seasonal groups. City-day data contains no weather or hour-of-day signal. Estimation using same-day sliders remains an archived educational example.

Each fold fits imputation and scaling only to eligible training rows. One-day boundary purging requires all train labels to predate the next issue block. The final fitted candidate sees labels through 2019-09-30. Selected persistence has no learned weights. Calibration uses 347 later pairs before final testing. A city-wide cutoff prevents staggered city splits from sharing future dates.

## Candidate assumptions and complexity

Persistence needs one reading. Weekly persistence looks up the same weekday. The trailing average assumes a slowly changing local mean. OLS assumes an additive unpenalised response. Ridge uses squared-error loss with α=1 or 100 to stabilize collinear predictors. The forest averages 64 depth-9 trees with at least eight samples per leaf. Histogram boosting fits 100 additive stages with up to 15 leaves and L2=2. Early stopping is disabled to avoid internal random validation. Seeds are 42 for stochastic fits. Linear models and trees use the same fold-fitted preprocessing. Predictions clip to the valid index domain for scoring.

The bounded search compares eight configurations. XGBoost and deep models were outside the chosen compute budget. No learned alternative improved validation MAE over the rule. OLS did improve validation RMSE. See the model-by-model measurements and split tables. [Evaluation](EVALUATION_REPORT.md) · [Profile](CANDIDATE_PROFILE.md)

## Interpretation and limitations

The issue-day value is the entire global explanation for persistence. In the Mumbai July 1 replay, replacing AQI 53 with the pooled training median of 114 increases the forecast by 61. Shuffling that feature raises calibration MAE by 76.50 points. Neither result estimates the impact of an emission control measure. The selected model does not consume weather, so it cannot assign a measured weather effect. The API's local substitution deltas for learned winners need not be additive. SHAP adds little for an identity rule.

The final run's process RSS snapshot was about 199 MiB, including data, imports and all candidates' experiment overhead. Single-row model-only persistence inference took about 0.004 ms on this host. These figures exclude HTTP and feature preparation. The versioned JSON records dependencies, environment, Git revision, feature names, calibration radius, training reference ranges and scores. No executable estimator file is needed for the selected rule. [Run metadata](experiment.json)

## Independent review

The paired validation uncertainty interval for forest MAE minus persistence MAE crosses zero. Retain persistence under the fixed MAE selection rule. In the development-only December replay, city calibration improved peak coverage while reducing marginal coverage. The pooled band remains the served interval. [Paired analysis and calibration results](SCIENTIFIC_VALIDITY_REVIEW.md)
