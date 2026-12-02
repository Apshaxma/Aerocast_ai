# Initial audit · 16/100

Reviewed all four original files and four commits through `c88716c258f735df650d9182170773b0db17f623`. The original app operates on eight simultaneous sliders. It has no forecast origin, future label, station, timestamp or location. The original code and files remain accessible in the parent history and under `legacy/`. Running the original app was unnecessary for static review.

## Data and model evidence

The 1,000 × 9 table has 0 missing cells and 0 duplicate rows. No citation, collection method, license, units or generating seed accompanies it. Narrow bounded distributions, roughly central means and a maximum absolute predictor-predictor correlation of 0.059 are consistent with artificial sampling. They cannot establish a synthetic origin.

|             |   count |   mean |    std |    min |    25% |    50% |    75% |    max |
|:------------|--------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| NO2         |    1000 | 100.6  |  56.97 |   5.9  |  51.02 | 101.88 | 150.14 | 199.94 |
| CO          |    1000 |  10.19 |   5.81 |   0.16 |   4.9  |  10.42 |  15.23 |  19.99 |
| SO2         |    1000 |  76.36 |  43.02 |   2    |  40.68 |  76.09 | 114.34 | 149.68 |
| O3          |    1000 |  93.36 |  48.7  |  10.11 |  51.12 |  92.32 | 135.38 | 179.92 |
| PM2.5       |    1000 | 150.76 |  84.61 |   5.01 |  77.26 | 150.9  | 223.3  | 299.34 |
| PM10        |    1000 | 204.4  | 112.79 |  12.41 | 107.26 | 201.26 | 298.54 | 399.75 |
| Temperature |    1000 |  29.8  |   8.69 |  15    |  22.2  |  29.55 |  37.7  |  45    |
| Humidity    |    1000 |  53.41 |  25.64 |  10    |  31.25 |  53.55 |  74.3  |  99.9  |
| AQI         |    1000 | 298.23 |  65.72 | 109.75 | 253.17 | 298.11 | 342.81 | 475.64 |

A diagnostic OLS fit to the supplied rows gives intercept 24.248 and slopes {'NO2': 0.414, 'CO': 5.047, 'SO2': 0.628, 'O3': 0.497, 'PM2.5': 0.333, 'PM10': 0.249, 'Temperature': -0.315, 'Humidity': -0.098}. In-sample R² is 0.995964, residual RMSE 4.173, and maximum absolute residual 13.584. A weighted formula with noise is plausible. The fit rules out an exact unrounded linear identity on the recorded inputs and does not identify the generator. This is an in-sample diagnostic of the CSV, never a performance score for the stored estimator.

Static byte strings in the 691-byte artifact identify sklearn LinearRegression, feature names and sklearn 1.6.1. Its compatibility and object contents cannot be certified from strings alone. The archived app loads the file at startup via joblib. Pickle-compatible loading can execute code. The artifact was never deserialised. A positional NumPy array drops feature-name validation, and sliders include values far outside observed ranges, especially CO. No training script, split, held-out metrics or artifact signature exists. Five unpinned requirements permit incompatible versions.

The category function switches at 50, 100, 150, 200 and 300 with undocumented labels; its chart leaves gaps at fractional boundaries. This differs from Indian CPCB categories. “Live Meter” reflects a button prediction without a monitoring feed. Contemporaneous pollutants can reconstruct a derived target. Using them from the target day in a future forecast would leak information.

## Evidence score

| Dimension | Score | Basis |
|---|---:|---|
| Functionality | 5/15 | UI, sliders and scalar prediction path |
| Architecture | 2/15 | Single script and unvalidated positional interface |
| Technical depth | 2/15 | Serialized linear estimator without training evidence |
| Testing | 0/15 | No tests |
| Evaluation | 0/10 | No experiment or holdout |
| Security | 2/10 | Local UI, implicit pickle execution |
| Documentation | 0/10 | No README or data card |
| Deployment | 1/5 | Unpinned requirements only |
| UX | 4/5 | Interactive meter and presets, misleading temporal label |
