"""Regenerate archive EDA, evaluation evidence and presentation figures."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from aerocast.data import CITIES, POLLUTANTS, RAW, read
from aerocast.registry import load

DOC = Path("docs")
FIG = DOC / "figures"
TEAL = "#167666"
INK = "#193b45"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / (name + ".png"), dpi=145, bbox_inches="tight")
    plt.close(fig)


def eda():
    raw = pd.read_csv(RAW)
    clean = read()
    cities = clean[clean.City.isin(CITIES)].copy()
    m = cities[cities.City == "Mumbai"].set_index("Date")
    fields = ["AQI", *POLLUTANTS]
    summary = raw[fields].describe().T
    summary["missing"] = raw[fields].isna().sum()
    coverage = clean.groupby("City").agg(
        first=("Date", "min"),
        last=("Date", "max"),
        rows=("City", "size"),
        usable_AQI=("AQI", "count"),
    )
    for col in ["first", "last"]:
        coverage[col] = coverage[col].dt.strftime("%Y-%m-%d")
    coverage["absent_dates"] = (
        (pd.to_datetime(coverage["last"]) - pd.to_datetime(coverage["first"])).dt.days
        + 1
        - coverage.rows
    )
    coverage.to_csv(DOC / "city_coverage.csv")
    pivot = cities.pivot(index="Date", columns="City", values="AQI")
    corr = m[["AQI", "PM2.5", "PM10", "NO2", "CO", "O3"]].corr()
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    pivot.resample("MS").mean().plot(ax=axes[0, 0], lw=1.6)
    axes[0, 0].set(
        title="Monthly mean AQI · available city-days", xlabel="", ylabel="AQI"
    )
    corrimg = axes[0, 1].imshow(corr, vmin=-1, vmax=1, cmap="BrBG")
    axes[0, 1].set(
        xticks=range(len(corr)),
        xticklabels=corr.columns,
        yticks=range(len(corr)),
        yticklabels=corr.columns,
        title="Mumbai · paired Pearson correlations",
    )
    for i in range(len(corr)):
        for j in range(len(corr)):
            axes[0, 1].text(
                j,
                i,
                f"{corr.iloc[i, j]:.1f}",
                ha="center",
                va="center",
                color="white" if abs(corr.iloc[i, j]) > 0.6 else INK,
                fontsize=8,
            )
    fig.colorbar(corrimg, ax=axes[0, 1], shrink=0.7)
    cities.groupby(["City", cities.Date.dt.month]).AQI.mean().unstack(0).plot(
        ax=axes[1, 0]
    )
    axes[1, 0].set(
        title="Monthly cycle · available years",
        xlabel="Calendar month",
        ylabel="Mean AQI",
    )
    miss = cities.groupby("City")[fields].agg(lambda s: s.isna().mean()).T
    miss.plot.bar(ax=axes[1, 1], width=0.85)
    axes[1, 1].set(
        title="Missing or invalid fields by city",
        ylabel="Fraction unavailable",
        xlabel="",
    )
    save(fig, "archive")
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.5))
    m.AQI.hist(ax=ax[0, 0], bins=25, color=TEAL)
    ax[0, 0].set(title="Mumbai · observed AQI", xlabel="AQI", ylabel="Days")
    for pol in ["PM2.5", "PM10", "NO2"]:
        m[pol].hist(ax=ax[0, 1], bins=32, alpha=0.5, label=pol)
    ax[0, 1].set(
        title="Mumbai · concentration distributions",
        xlabel="Archive concentration",
        ylabel="Days",
    )
    ax[0, 1].legend()
    ax[1, 0].scatter(m.AQI.shift(1), m.AQI, s=6, alpha=0.4, color=TEAL)
    ax[1, 0].set(
        title="Consecutive Mumbai observations",
        xlabel="Previous-day AQI",
        ylabel="Current AQI",
    )
    m.groupby(m.index.dayofweek).AQI.mean().plot.bar(ax=ax[1, 1], color=TEAL)
    ax[1, 1].set(title="Mumbai · day of week", xlabel="Monday = 0", ylabel="Mean AQI")
    save(fig, "distributions")
    monthly = m.groupby(m.index.month).AQI.mean()
    weekly = m.groupby(m.index.dayofweek).AQI.mean()
    cv = cities.groupby("City").AQI.mean().round(1).to_dict()
    (DOC / "EXPLORATORY_DATA_ANALYSIS.md").write_text(f"""# Reading the archive

Run `uv run python scripts/report.py` after training to regenerate figures and tables. The full archive has {len(raw):,} rows, {len(raw.columns)} fields and {raw.City.nunique()} cities. City-day keys have {raw.duplicated(["City", "Date"]).sum()} duplicates. All city calendars are contiguous within their own coverage spans. A present date can still have missing measurements. There are {raw.AQI.isna().sum():,} missing AQIs and {(raw.AQI > 500).sum()} above the defined index range. Those high targets are preserved in the source and flagged as unusable in this experiment. Valid high pollution episodes up to 500 remain eligible.

![Archive patterns](figures/archive.png)

Across the four model cities the available-day AQI means are {cv}. Cross-city differences also reflect which days and stations contributed. Mumbai first reports AQI on {m.AQI.first_valid_index().date()}; the gap in its early trend denotes unavailable observations. Monthly means range from {monthly.min():.1f} in month {monthly.idxmin()} to {monthly.max():.1f} in month {monthly.idxmax()}. This seasonal pattern is descriptive. Monitoring changes, meteorology and emissions cannot be separated with these city aggregates. Year-to-year slopes would confound changing coverage with environmental change.

![Distributions and lags](figures/distributions.png)

Mumbai's daily AQI spans {m.AQI.min():.0f}–{m.AQI.max():.0f}, with median {m.AQI.median():.0f} and 90th percentile {m.AQI.quantile(0.9):.0f}. Weekday means span {weekly.min():.1f}–{weekly.max():.1f}, a smaller spread than monthly means. Daily records cannot resolve within-day cycles. Mumbai lag-one and lag-seven Pearson correlations are {m.AQI.autocorr(1):.3f} and {m.AQI.autocorr(7):.3f} respectively on valid calendar pairs. This dependence motivates persistence. Correlations on levels also contain seasonality and do not establish a causal time delay.

Mumbai PM2.5 and same-day AQI correlate at {corr.loc["AQI", "PM2.5"]:.2f}. AQI construction uses pollutant readings, so part of this association can arise mechanically. Pairwise deletion gives different sample sizes for different pairs. The pollutant distributions have different scales, long tails and unequal coverage. No percentile trimming is applied to pollutant events. Raw maxima need source-level sensor verification before physical interpretation.

## Full archive field summary

{summary.round(2).to_markdown()}

[City coverage and missing calendar intervals](city_coverage.csv) · [Field definitions and measurement-unit limitations](DATA_DICTIONARY.md)

City averages conceal within-city station variation. Four selected cities represent monitored urban areas. The separate Chennai check measures transfer to one other monitored city. Unknown publication and revision times limit historical issuance fidelity. These full-archive descriptions were generated after the fixed experiment and were not used for candidate selection.
""")
    old = pd.read_csv("legacy/data.csv")
    X = old.drop(columns="AQI")
    lm = LinearRegression().fit(X, old.AQI)
    resid = old.AQI - lm.predict(X)
    off = X.corr().where(~np.eye(len(X.columns), dtype=bool))
    (DOC / "INITIAL_AUDIT.md").write_text(f"""# Initial audit · 16/100

Reviewed all four original files and four commits through `c88716c258f735df650d9182170773b0db17f623`. The original app operates on eight simultaneous sliders. It has no forecast origin, future label, station, timestamp or location. The original code and files remain accessible in the parent history and under `legacy/`. Running the original app was unnecessary for static review.

## Data and model evidence

The 1,000 × 9 table has {old.isna().sum().sum()} missing cells and {old.duplicated().sum()} duplicate rows. No citation, collection method, license, units or generating seed accompanies it. Narrow bounded distributions, roughly central means and a maximum absolute predictor-predictor correlation of {off.abs().max().max():.3f} are consistent with artificial sampling. They cannot establish a synthetic origin.

{old.describe().T.round(2).to_markdown()}

A diagnostic OLS fit to the supplied rows gives intercept {lm.intercept_:.3f} and slopes {dict(zip(X.columns, np.round(lm.coef_, 3).tolist()))}. In-sample R² is {lm.score(X, old.AQI):.6f}, residual RMSE {np.sqrt(np.mean(resid**2)):.3f}, and maximum absolute residual {abs(resid).max():.3f}. A weighted formula with noise is plausible. The fit rules out an exact unrounded linear identity on the recorded inputs and does not identify the generator. This is an in-sample diagnostic of the CSV, never a performance score for the stored estimator.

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
""")


def evaluation():
    run, meta, _ = load(Path("runs"))
    predictions = pd.read_csv(run / "predictions.csv")
    validation = pd.DataFrame(meta["validation"]).T
    test = pd.DataFrame(meta["test_models"]).T
    groups = pd.DataFrame(meta["evaluation"]).T
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    validation.mae.sort_values().plot.barh(ax=axes[0, 0], color=TEAL)
    axes[0, 0].set(
        title=f"Validation · same {int(validation.n.iloc[0]):,} city-days",
        xlabel="MAE (AQI points)",
    )
    m = predictions[predictions.City == "Mumbai"].copy()
    m.index = pd.to_datetime(m.target_date)
    m[["y", "predicted"]].rename(
        columns={"y": "Observed", "predicted": "Forecast"}
    ).plot(ax=axes[0, 1], color=[INK, "#c37f3e"])
    axes[0, 1].fill_between(m.index, m.lower, m.upper, color=TEAL, alpha=0.12)
    axes[0, 1].set(title="Mumbai · frozen next-day forecasts", xlabel="", ylabel="AQI")
    axes[1, 0].scatter(predictions.y, predictions.predicted, s=7, alpha=0.4, color=TEAL)
    axes[1, 0].plot([0, 500], [0, 500], color="gray", ls="--")
    axes[1, 0].set(
        title="Final test · all cities", xlabel="Observed AQI", ylabel="Predicted AQI"
    )
    predictions.residual.hist(ax=axes[1, 1], bins=36, color=TEAL)
    axes[1, 1].set(
        title="Signed forecast error",
        xlabel="Predicted minus observed (AQI)",
        ylabel="City-days",
    )
    save(fig, "evaluation")
    boundaries = pd.to_datetime(
        [
            "2015-01-01",
            "2018-07-01",
            "2019-01-01",
            "2019-07-01",
            "2019-10-01",
            "2020-01-01",
            "2020-07-02",
        ]
    )
    fig, ax = plt.subplots(figsize=(11, 2.6))
    for i, (label, color) in enumerate(
        zip(
            ["Initial fit", "Fold 1", "Fold 2", "Fold 3", "Calibrate", "Test"],
            ["#183841", "#178371", "#32a18a", "#68ac8d", "#cb8a42", "#566eae"],
            strict=True,
        )
    ):
        ax.barh(i, boundaries[i + 1] - boundaries[i], left=boundaries[i], color=color)
    ax.set(
        yticks=range(6),
        yticklabels=["Fit", "Fold 1", "Fold 2", "Fold 3", "Calibrate", "Test"],
        title="Shared city cutoffs · earlier folds enter subsequent training",
        xlabel="Issuance calendar",
    )
    save(fig, "splits")
    worst = predictions.assign(abs_error=predictions.residual.abs()).nlargest(
        8, "abs_error"
    )[["City", "target_date", "y", "predicted", "residual"]]
    ranked = validation.sort_values("mae")
    first, second = ranked.index[:2]
    margin = ranked.mae.iloc[1] - ranked.mae.iloc[0]
    overall, peak = meta["evaluation"]["overall"], meta["evaluation"]["peak"]
    feature, delta = next(iter(meta["importance"].items()))
    (DOC / "EVALUATION_REPORT.md").write_text(f"""# Next-day forecast evaluation

Frozen design in [the experiment protocol](UPGRADE_PLAN.md). All candidates used the same dates, locations, availability mask and daily horizon. Pooled absolute error was chosen before fitting. Fit time sums the three expanding folds; timing varies by host.

## Pooled validation

{validation.round(4).to_markdown()}

{first} had the lowest validation MAE, {margin:.2f} AQI points ahead of {second}. The lowest RMSE belonged to {validation.rmse.idxmin()}. The selection metric rewards absolute error, while a few large errors have greater influence on RMSE. Weekly persistence and the seven-day mean depend on older readings and can respond slowly to level changes. Compare fold-level outcomes in the run metadata before generalising the pooled ranking.

## Final test

{test.round(4).to_markdown()}

January through July 1, 2020 targets, starting January 2. All test forecasts used measured history available by their respective issue day, so later forecasts can use earlier test-period observations. No parameters or intervals were updated in that period. Final test evaluated the selected forecast and reference baselines only. MAPE is omitted because division by small AQI inflates relative errors. R² compares squared error with predicting the test mean.

{groups.round(3).to_markdown()}

![Evaluation plots](figures/evaluation.png)

## Uncertainty and largest misses

The order statistic ceil(0.90 × (n+1)) on {meta["calibration_n"]} held-out absolute residuals gave a ±{meta["interval_radius"]:.0f}-point band, clipped to [0,500]. Final coverage was {overall["coverage"]:.1%}, with mean width {overall["width"]:.2f}. For {peak["n"]} observed peaks above 200, coverage was {peak["coverage"]:.1%}, mean signed error was {peak["bias"]:.2f} and MAE was {peak["mae"]:.2f}. These are marginal empirical prediction intervals. Temporal and cross-city dependence prevent a distribution-free guarantee. Wide intervals and substantial undercoverage at peaks limit use.

{worst.to_markdown(index=False)}

Large day-to-day changes defeat persistence by construction. Error cancellation helps explain why pooled signed bias is small despite sizeable absolute misses. Winter had higher MAE than the sampled monsoon days. The test covers only part of the annual cycle and includes the 2020 pandemic period. Avoid attributing error changes to a specific intervention.

## Transfer and interpretation

On unseen Chennai city-days, the selected forecast produced {meta["transfer_chennai"]["n"]} pairs, MAE {meta["transfer_chennai"]["mae"]:.2f} and RMSE {meta["transfer_chennai"]["rmse"]:.2f}. For persistence this tests portability of an unchanged rule and offers no evidence of learned spatial transfer. Shuffling {feature}, the highest-ranked feature on the calibration sample, increased MAE by {delta:.2f} points (five seeded permutations). Shuffling across cities and dates disrupts both spatial and temporal structure. The magnitude is a predictive diagnostic, not a physical effect.

[Exact fold metrics, environment, configuration and hashes](experiment.json)
""")
    (DOC / "experiment.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True, parents=True)
    plt.rcParams.update(
        {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlecolor": INK,
            "font.size": 9,
        }
    )
    eda()
    evaluation()
