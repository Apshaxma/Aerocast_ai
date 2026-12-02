# Where the evidence ends

- The archive stops on July 1, 2020. The service supports historical issuance dates in the post-calibration period and one daily horizon. It requires a recorded issue-day AQI and sufficient recent history.
- Unknown publication times and revisions prevent an exact as-published backtest. The experiment assumes the issue-day aggregate can be used after the local day's measurements arrive.
- Four urban city aggregates omit station-level exposure, rural populations and local weather. Chennai provides one transfer check. Benchmarking additional cities requires a prespecified protocol.
- Missingness is substantial and can be informative. Mumbai's first three years have no AQI. Paired availability and the weekly baseline's lag requirement select a subset of city-days. Excluding AQIs above the official domain can reduce representation of extreme episodes.
- The archive's field names and bytes are verified. Per-sensor units, city aggregation weights and raw calibration logs cannot be independently recovered from the selected member.
- The six-month final period covers part of the annual cycle and unusual 2020 conditions. Correlated days and cities reduce the effective sample size; the 0.19-point validation gap is descriptive. No statistically significant superiority claim is made.
- A fixed pooled interval overcovers some cities and misses many peaks. Input quantile flags can reflect seasonality. Confirm degradation with later observed labels.
- Registry metadata and its hashes require a trusted local owner. There is no authentication, hosted deployment evidence, continuous retraining or public-health alerting.

## Independent review

The uncertainty comparison has just one subsequent development month. Temporal dependence and a disclosed final test prevent an independent release claim for a changed calibration method. Regression coverage now includes chart geometry across missing calendar dates. Actual publication lags remain unknown.
