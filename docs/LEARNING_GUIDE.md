# AeroCast AI learning guide

Use the real archive for exploration and the small test fixtures for experiments that intentionally break temporal assumptions. Each exercise has a concrete check against the repository.

## 1. Descriptive statistics

A summary describes which values were observed and how spread out they were. Missing observations change the population being summarized.

**Mathematics.** Mean = Σx/n. Sample variance = Σ(x−x̄)²/(n−1).

**In this repository.** scripts/report.py summarizes AQI and pollutant fields.

**Exercise.** Compare Mumbai's median with its 90th percentile using only valid days.

**Interview question.** Why might a city's complete-case mean understate a severe episode?

**Independent coding task.** Write a grouped quantile summary that reports the nonmissing count alongside every statistic.

## 2. Probability fundamentals

Treat coverage as a counted event under a specified sampling population. Conditioning on peak observations changes that population.

**Mathematics.** P(A|B) = P(A∩B)/P(B), for P(B)>0.

**In this repository.** experiment.grouped_results computes overall and peak coverage.

**Exercise.** Use the report to recover the number of covered peak forecasts.

**Interview question.** Why might the probability of coverage given a peak differ from nominal coverage?

**Independent coding task.** Implement an interval hit indicator and a function that accepts a subgroup mask.

## 3. Covariance and correlation

Covariance measures co-movement in original units. Correlation rescales it by the two standard deviations.

**Mathematics.** r = cov(X,Y)/(sX sY).

**In this repository.** scripts/report.py uses pairwise available Mumbai observations.

**Exercise.** Compare the same-day heatmap with the lag-one relationship.

**Interview question.** How can seasonality create correlation between unrelated series?

**Independent coding task.** Compute pairwise Pearson coefficients and sample counts from centered arrays.

## 4. Linear regression

The model treats the expected response as an additive function of its predictors.

**Mathematics.** ŷ = b + Σβⱼxⱼ.

**In this repository.** models.fit constructs OLS inside a fold-fitted pipeline.

**Exercise.** Identify two collinear features and inspect coefficients after standardisation.

**Interview question.** What would a one-unit coefficient mean after scaling?

**Independent coding task.** Fit a linear model to a training fold and reverse its standardisation for interpretation.

## 5. Least squares

The least-squares fit minimizes the sum of squared residuals; large misses get extra weight.

**Mathematics.** β̂ = argminβ ||Xβ−y||²; a pseudoinverse handles rank deficiency.

**In this repository.** models.fit uses sklearn LinearRegression and the audit uses a separate diagnostic fit.

**Exercise.** Compare OLS's ranking on validation MAE and RMSE.

**Interview question.** Why is explicitly inverting XᵀX fragile with correlated lags?

**Independent coding task.** Reproduce a fitted fold with numpy.linalg.lstsq and an intercept column.

## 6. Gradient descent

Move parameters against the local loss gradient. Step size affects speed and stability.

**Mathematics.** βₖ₊₁ = βₖ − η·2Xᵀ(Xβₖ−y)/n.

**In this repository.** The OLS candidate in models.py provides a reference solution for this exercise; the deployed rule has no optimiser.

**Exercise.** On one training fold, plot loss over iterations for two step sizes.

**Interview question.** Why does predictor scaling affect convergence?

**Independent coding task.** Implement batch gradient descent and compare predictions with the least-squares solver.

## 7. Regularisation

A penalty shrinks coefficients to reduce sensitivity to collinear or noisy measurements.

**Mathematics.** Ridge minimizes ||y−Xβ||² + α||β||², excluding the intercept from the penalty.

**In this repository.** models.fit compares α=1 and α=100 using identical fold transformations.

**Exercise.** Inspect the two validation scores and coefficient norms.

**Interview question.** How does changing a feature's scale change a ridge penalty?

**Independent coding task.** Trace coefficient paths for several penalties on training data only.

## 8. Decision trees

A tree partitions feature space into ranges and uses an aggregate response in each leaf.

**Mathematics.** Split gain = parent SSE − left SSE − right SSE.

**In this repository.** The forest candidate in models.py limits depth and leaf size.

**Exercise.** Trace the split path for a single validation row through one tree.

**Interview question.** Why can a regression tree struggle beyond the largest training target?

**Independent coding task.** Build a stump that searches training thresholds for minimum child SSE.

## 9. Random forest

Average a collection of decorrelated trees to reduce prediction variance. Feature subsampling depends on the estimator settings.

**Mathematics.** ŷ = (1/B) Σ fᵦ(x).

**In this repository.** models.fit uses 64 trees, bootstrap sampling and sklearn's regression default max_features=1.0.

**Exercise.** Compare forest validation bias with persistence and its absolute error.

**Interview question.** Why can a forest beat a baseline on RMSE while losing on MAE?

**Independent coding task.** Extract predictions per tree and compare their average with the forest output.

## 10. Bagging

Resample training observations with replacement, fit separate estimators and average their predictions.

**Mathematics.** For one observation the chance of exclusion in an n-draw sample is (1−1/n)ⁿ.

**In this repository.** RandomForestRegressor in models.py bootstraps within training folds. Time validation remains external.

**Exercise.** Estimate the distinct-row fraction for a bootstrap sample.

**Interview question.** Why would out-of-bag error be inadequate for deployment-time evaluation?

**Independent coding task.** Implement a training-only bootstrap ensemble and score it on a later validation block.

## 11. Gradient boosting

Each stage fits a weak learner to the direction that reduces the current loss.

**Mathematics.** Fₘ(x)=Fₘ₋₁(x)+ηhₘ(x); for squared loss the negative gradient is proportional to y−F.

**In this repository.** models.fit configures histogram boosting with 100 stages and 15 leaves.

**Exercise.** Compare boosting's validation bias and fit cost with the forest.

**Interview question.** How do learning rate and number of stages interact?

**Independent coding task.** Implement three residual-fitting rounds with shallow sklearn trees.

## 12. XGBoost

Second-order gradient boosting uses gradients and curvature plus a complexity penalty when deciding splits.

**Mathematics.** For a regularised leaf, w* = −Σgᵢ/(Σhᵢ+λ).

**In this repository.** The bounded comparison uses sklearn histogram boosting; XGBoost is a learning extension.

**Exercise.** Hand-calculate a leaf update from three gradients and Hessians.

**Interview question.** What role does λ play when a leaf has few examples?

**Independent coding task.** Write a leaf-weight calculator and verify its effect as λ increases.

## 13. Bias and variance

Across retraining samples, stable but inflexible estimates may be biased, while flexible estimates may vary substantially.

**Mathematics.** Expected squared error = noise variance + squared bias + estimator variance under standard assumptions.

**In this repository.** models.py supplies linear and ensemble alternatives; evaluation also reports signed mean error, a distinct statistic.

**Exercise.** Compare fold-to-fold forest and Ridge errors.

**Interview question.** Why is mean signed error on a test set different from bias in the bias–variance decomposition?

**Independent coding task.** Simulate repeated training on a toy process and estimate the decomposition.

## 14. Overfitting and underfitting

Overfitting captures unstable sample-specific patterns. Underfitting misses useful structure even on training observations.

**Mathematics.** Generalisation gap = validation loss − training loss on comparable distributions.

**In this repository.** experiment.train performs chronological comparisons and fixes model complexity.

**Exercise.** Measure the gap for two tree depths on the first fold only.

**Interview question.** How could a temporal regime shift mimic overfitting?

**Independent coding task.** Create a fold report with both training and subsequent validation losses.

## 15. Time-series fundamentals

A forecast is defined by an origin, an available history and a horizon. These determine which inputs are admissible.

**Mathematics.** ŷ(t+h|t) = f(Iₜ), where Iₜ is information available at issuance.

**In this repository.** features.make_features records Date, target_date and y separately.

**Exercise.** Trace the July 1 Mumbai forecast to its July 2 target.

**Interview question.** Why can't nine untimestamped legacy columns establish a next-day target?

**Independent coding task.** Write an alignment check that rejects labels whose dates differ from t+1.

## 16. Stationarity

Weak stationarity requires a stable mean and covariance that depends only on lag. Seasonal pollution can violate this.

**Mathematics.** E[Xₜ]=μ; Cov(Xₜ,Xₜ₊ₖ)=γ(k).

**In this repository.** The monthly and yearly views in scripts/report.py reveal changes through the archive.

**Exercise.** Inspect rolling seasonal means before assuming a fixed calibration distribution.

**Interview question.** Does one changing city average prove a physical emissions trend?

**Independent coding task.** Compare consecutive 90-day means and variances with their observation counts.

## 17. Autocorrelation

A value can be predictive because the same series remains similar over short intervals.

**Mathematics.** ρ(k)=Corr(Xₜ,Xₜ₋ₖ) on aligned calendar pairs.

**In this repository.** The EDA computes Mumbai lag-one and lag-seven correlations.

**Exercise.** Compare both correlations with persistence and seasonal persistence losses.

**Interview question.** How would collapsing missing dates change a lag correlation?

**Independent coding task.** Build a calendar-aware autocorrelation table including valid pair counts.

## 18. Seasonality

Recurring seasonal or weekly patterns can inform forecasts without knowing future measurements.

**Mathematics.** A periodic encoding is (sin(2πt/P),cos(2πt/P)).

**In this repository.** features.py encodes weekday and annual phase of the known target date.

**Exercise.** Explain why December and January are close on a circular encoding.

**Interview question.** When does weekly seasonal persistence become a weak baseline?

**Independent coding task.** Compare absolute errors by target month and include all sample sizes.

## 19. Lag features

An explicitly indexed past value connects an admissible observation to a forecast. Every city needs its own timeline.

**Mathematics.** Lag k at issuance t = x(c,t−k).

**In this repository.** make_features builds lag1, lag6, lag7 and six previous-day pollutant values.

**Exercise.** Show that the previous matching target weekday belongs to t−6.

**Interview question.** What bug would arise from shifting a multi-city table globally?

**Independent coding task.** Construct a two-city missing-day fixture and verify every lag by joining on date.

## 20. Rolling windows

A trailing window summarizes recent level, volatility and range without viewing later observations.

**Mathematics.** Mean7(t)=Σobserved a(s)/nₜ for t−6≤s≤t; require nₜ≥3.

**In this repository.** features.py uses rolling(7,min_periods=3) and sample standard deviation.

**Exercise.** Calculate mean and SD manually when one day is missing.

**Interview question.** Why would a centered rolling mean improve offline performance artificially?

**Independent coding task.** Recreate all four window statistics using date-filtered rows.

## 21. Data leakage

Information unavailable at issuance can enter through labels, preprocessing, group boundaries or archive revisions.

**Mathematics.** A causal feature map obeys F(history through t)=F(full history) at t.

**In this repository.** test_future_perturbation_and_other_city_invariance changes future readings and checks predictor invariance.

**Exercise.** Try centered rolling in a disposable copy and inspect the failing assertion.

**Interview question.** Which type of leakage cannot be ruled out without publication vintages?

**Independent coding task.** Write a poison-future test for imputation plus a separate label-date boundary test.

## 22. Time-series cross-validation

Growing training histories and later validation blocks mimic repeated historical deployment.

**Mathematics.** For each fold, max(training label date) < min(validation issue date).

**In this repository.** splits.before and splits.block enforce shared city cutoffs.

**Exercise.** Draw the last eligible train label and first validation issue for each fold.

**Interview question.** Why is a random row holdout optimistic for lagged city series?

**Independent coding task.** Generalize the purge predicate to an arbitrary h-day label.

## 23. Mean absolute error

Each absolute miss contributes linearly in AQI points. The conditional median minimizes expected absolute loss.

**Mathematics.** MAE=Σ|ŷ−y|/n.

**In this repository.** models.metrics and the predeclared selector use MAE.

**Exercise.** Manually compare errors [1,1,10] and [3,3,3].

**Interview question.** How can weighting every city-day differ from weighting every city equally?

**Independent coding task.** Compute pooled and equal-city MAE on stored predictions.

## 24. Root mean squared error

Squaring gives a few large misses greater influence while the square root restores AQI units.

**Mathematics.** RMSE=√(Σ(ŷ−y)²/n).

**In this repository.** metrics and the model comparison report both RMSE and MAE.

**Exercise.** Identify the worst-case forecasts and their contributions to total squared error.

**Interview question.** Can a model have lower MAE and higher RMSE?

**Independent coding task.** Compute the share of squared error due to the ten largest misses.

## 25. R-squared

Measure reduction in squared error relative to the mean of the scored target sample.

**Mathematics.** R²=1−SSE/Σ(y−ȳ)²; undefined for a constant target.

**In this repository.** models.metrics returns null for zero target variance.

**Exercise.** Explain differences between pooled and city-specific R².

**Interview question.** Why is test R² neither classification accuracy nor skill relative to persistence?

**Independent coding task.** Implement R² with a constant-target test and compare it with MAE skill.

## 26. Forecast uncertainty

A prediction interval describes potential future observations and needs calibration plus held-out coverage checks.

**Mathematics.** q=the ceil((n+1)·0.9)th absolute calibration residual; interval=[ŷ−q,ŷ+q] intersect [0,500].

**In this repository.** experiment.train uses a disjoint calibration block; grouped_results measures coverage and width.

**Exercise.** Compare coverage overall, in Delhi and at AQI above 200.

**Interview question.** Why does exchangeability fail for neighboring days or nearby cities?

**Independent coding task.** Implement empirical coverage with sample counts and inspect it by season.

## 27. SHAP

Shapley attributions average a feature's marginal effect over feature coalitions relative to a chosen reference distribution.

**Mathematics.** φⱼ=ΣS |S|!(p−|S|−1)!/p! · [v(S∪{j})−v(S)], over S excluding j.

**In this repository.** The project uses simpler permutation and substitution diagnostics. For identity persistence only the current AQI matters.

**Exercise.** Explain the difference between marginal substitution and a coalition-based attribution.

**Interview question.** How can correlated pollutant histories change the meaning of SHAP values?

**Independent coding task.** Compute exact Shapley values for a two-feature toy model by enumerating four coalitions.

## 28. Model drift

A shift in input distributions may precede a change in forecast quality. Confirm performance changes with later labels.

**Mathematics.** Out-of-range rate=Σ1[x<q.01 or x>q.99]/n.

**In this repository.** api.quality compares recent feature values with frozen training quantiles; inference flags unusual inputs.

**Exercise.** Find a feature with many recent out-of-range values and inspect seasonal context.

**Interview question.** What evidence would distinguish covariate shift from model degradation?

**Independent coding task.** Compare a recent window's quantiles with a city- and season-matched historical window.

## 29. Experiment tracking

A scientific run records data identity, configuration, code and environment alongside outcomes.

**Mathematics.** A reproducibility key can be a hash of (data bytes, code, configuration, versions).

**In this repository.** experiment.train records these fields; registry.publish assigns each run a separate ID and atomically points to it.

**Exercise.** Find the source hash and training revision in experiment.json.

**Interview question.** Why do two deterministic runs have different run IDs and timing fields?

**Independent coding task.** Write a metadata comparator that ignores run IDs and timings but checks predictions.

## 30. MLOps

Operational reliability links validated inputs, fitted artifacts, serving contracts and monitored outputs.

**Mathematics.** A deployment invariant is training feature order = serving feature order, with identical preprocessing.

**In this repository.** registry.load checks schema and versions; typed API, Docker and CI exercise the service.

**Exercise.** Trigger a version conflict in the forecast API and observe its response.

**Interview question.** Why does checking an artifact hash require a trusted metadata source?

**Independent coding task.** Add a smoke test that independently loads a saved run and forecasts one supported date.
