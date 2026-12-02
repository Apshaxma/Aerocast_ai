# Next-day forecast evaluation

Frozen design in [the experiment protocol](UPGRADE_PLAN.md). All candidates used the same dates, locations, availability mask and daily horizon. Pooled absolute error was chosen before fitting. Fit time sums the three expanding folds; timing varies by host.

## Pooled validation

|             |    n |     mae |    rmse |     r2 |   bias |   skill |   fit_seconds |
|:------------|-----:|--------:|--------:|-------:|-------:|--------:|--------------:|
| Persistence | 1778 | 15.667  | 26.5086 | 0.8895 | 0.0664 |  0      |        0      |
| Weekly      | 1778 | 28.635  | 45.5757 | 0.6734 | 0.2132 | -0.8277 |        0      |
| Rolling     | 1778 | 20.8841 | 33.4406 | 0.8242 | 0.0865 | -0.333  |        0      |
| OLS         | 1778 | 16.1762 | 25.3224 | 0.8992 | 3.5583 | -0.0325 |        0.138  |
| Ridge-1     | 1778 | 16.1927 | 25.3487 | 0.899  | 3.5857 | -0.0336 |        0.1282 |
| Ridge-100   | 1778 | 16.6801 | 26.0226 | 0.8935 | 3.5965 | -0.0647 |        0.1375 |
| Forest      | 1778 | 15.855  | 25.742  | 0.8958 | 2.0858 | -0.012  |       17.3309 |
| Boosting    | 1778 | 16.1481 | 25.8626 | 0.8948 | 3.0026 | -0.0307 |        1.388  |

Persistence had the lowest validation MAE, 0.19 AQI points ahead of Forest. The lowest RMSE belonged to OLS. The selection metric rewards absolute error, while a few large errors have greater influence on RMSE. Weekly persistence and the seven-day mean depend on older readings and can respond slowly to level changes. Compare fold-level outcomes in the run metadata before generalising the pooled ranking.

## Final test

|             |   n |     mae |    rmse |     r2 |   bias |   skill |
|:------------|----:|--------:|--------:|-------:|-------:|--------:|
| Persistence | 727 | 15.1224 | 24.4932 | 0.8681 | 0.8061 |  0      |
| Weekly      | 727 | 28.5997 | 43.0237 | 0.5929 | 4.8638 | -0.8912 |
| Rolling     | 727 | 20.533  | 31.5311 | 0.7814 | 2.7432 | -0.3578 |

January through July 1, 2020 targets, starting January 2. All test forecasts used measured history available by their respective issue day, so later forecasts can use earlier test-period observations. No parameters or intervals were updated in that period. Final test evaluated the selected forecast and reference baselines only. MAPE is omitted because division by small AQI inflates relative errors. R² compares squared error with predicting the test mean.

|                    |   n |    mae |   rmse |    r2 |   bias |   skill |   coverage |   width |
|:-------------------|----:|-------:|-------:|------:|-------:|--------:|-----------:|--------:|
| overall            | 727 | 15.122 | 24.493 | 0.868 |  0.806 |       0 |      0.926 |  93.682 |
| peak               |  70 | 39.043 | 48.734 | 0.32  | -9.271 |       0 |      0.629 |  92.986 |
| city/Bengaluru     | 182 |  7.742 | 10.424 | 0.713 |  0.214 |       0 |      1     |  93.912 |
| city/Delhi         | 181 | 29.381 | 39.754 | 0.792 |  2.055 |       0 |      0.785 |  93.608 |
| city/Hyderabad     | 182 |  9     | 12.376 | 0.781 |  0.187 |       0 |      1     |  93.22  |
| city/Mumbai        | 182 | 14.445 | 23.723 | 0.8   |  0.775 |       0 |      0.918 |  93.989 |
| season/Monsoon     | 124 |  9.839 | 17.831 | 0.759 |  0.129 |       0 |      0.976 |  92.71  |
| season/Pre-monsoon | 368 | 11.478 | 17.552 | 0.761 |  0.712 |       0 |      0.97  |  94     |
| season/Winter      | 235 | 23.617 | 34.724 | 0.839 |  1.311 |       0 |      0.83  |  93.698 |

![Evaluation plots](figures/evaluation.png)

## Uncertainty and largest misses

The order statistic ceil(0.90 × (n+1)) on 347 held-out absolute residuals gave a ±47-point band, clipped to [0,500]. Final coverage was 92.6%, with mean width 93.68. For 70 observed peaks above 200, coverage was 62.9%, mean signed error was -9.27 and MAE was 39.04. These are marginal empirical prediction intervals. Temporal and cross-city dependence prevent a distribution-free guarantee. Wide intervals and substantial undercoverage at peaks limit use.

| City   | target_date               |   y |   predicted |   residual |
|:-------|:--------------------------|----:|------------:|-----------:|
| Delhi  | 2020-06-30 00:00:00+05:30 | 114 |         233 |        119 |
| Delhi  | 2020-01-24 00:00:00+05:30 | 155 |         273 |        118 |
| Delhi  | 2020-02-23 00:00:00+05:30 | 221 |         104 |       -117 |
| Delhi  | 2020-01-23 00:00:00+05:30 | 273 |         378 |        105 |
| Delhi  | 2020-01-26 00:00:00+05:30 | 349 |         251 |        -98 |
| Delhi  | 2020-01-25 00:00:00+05:30 | 251 |         155 |        -96 |
| Delhi  | 2020-02-14 00:00:00+05:30 | 186 |         279 |         93 |
| Mumbai | 2020-01-28 00:00:00+05:30 |  94 |         183 |         89 |

Large day-to-day changes defeat persistence by construction. Error cancellation helps explain why pooled signed bias is small despite sizeable absolute misses. Winter had higher MAE than the sampled monsoon days. The test covers only part of the annual cycle and includes the 2020 pandemic period. Avoid attributing error changes to a specific intervention.

## Transfer and interpretation

On unseen Chennai city-days, the selected forecast produced 182 pairs, MAE 10.85 and RMSE 17.75. For persistence this tests portability of an unchanged rule and offers no evidence of learned spatial transfer. Shuffling aqi_now, the highest-ranked feature on the calibration sample, increased MAE by 76.50 points (five seeded permutations). Shuffling across cities and dates disrupts both spatial and temporal structure. The magnitude is a predictive diagnostic, not a physical effect.

[Exact fold metrics, environment, configuration and hashes](experiment.json)

## Independent review

The independent clean run matched all eight validation MAE/RMSE pairs, all fold metrics, test metrics and the original prediction CSV SHA-256. A date-block bootstrap retaining city dependence puts the forest-minus-persistence gap at +0.188 AQI, with 95% interval −0.26 to +0.61. [Independent scientific review](SCIENTIFIC_VALIDITY_REVIEW.md)
