# Bounded experiment protocol

Freeze this design before fitting any candidate. Forecast the version 12 city-day AQI field on the next local calendar date after the issuance day's measurements become available. Publication lag is unknown. The model estimates a retrospective end-of-day scenario. Exclude recorded AQI outside the defined 0–500 index domain from inputs and labels while retaining the raw file and anomaly counts.

Pool Mumbai, Delhi, Hyderabad and Bengaluru. Mumbai is the reporting priority. The other three have long monitoring histories and overlapping coverage. Reserve Chennai as an unseen-city transfer check. Use identical eligible city-days for every candidate, with observed issuance AQI, AQI six days earlier (same weekday as tomorrow) and a measured next-day label. All other missing predictors use training medians by default.

| Stage | First issuance | End, exclusive |
|---|---|---|
| Initial fit | 2015-01-01 | 2018-07-01 |
| Expanding fold 1 | 2018-07-01 | 2019-01-01 |
| Expanding fold 2 | 2019-01-01 | 2019-07-01 |
| Expanding fold 3 | 2019-07-01 | 2019-10-01 |
| Interval calibration | 2019-10-01 | 2020-01-01 |
| Final test | 2020-01-01 | 2020-07-02 |

At each fit, require label date strictly before the next issuance block. Score only rows with both issuance and label within the scoring block. Select minimum pooled out-of-fold MAE, breaking exact ties by candidate order. Compare persistence, weekly persistence, trailing mean, ordinary least squares, two Ridge penalties, one shallow forest and one histogram boosting configuration. Refit the winner on pre-calibration data. Freeze it for calibration and final testing. Evaluate the winner and reference baselines on the final test. Fix peak analysis at observed AQI >200. Use a pooled empirical 90% absolute-residual interval and report peak coverage. No iterative search after testing.
