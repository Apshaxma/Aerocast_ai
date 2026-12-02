# Independent verification of 03d5bd9

A separate clean checkout, new locked environment, fresh publisher download and rerun of the submitted code support this audit. Independence here refers to the verification procedure; the reviewer is an AI assistant in the same project conversation. This review evaluates the submitted branch and one bounded repair against the owner's rubric.

| Dimension | Submitted | Repaired | Evidence and deduction |
|---|---:|---:|---|
| Core functionality /15 | 14 | 14 | api.py and cli.py support historical replay with shared inputs. Single horizon. |
| Architecture /15 | 12 | 12 | Separate features, splits, models and registry. experiment.train combines selection, calibration, profiling and publication; dashboard rendering has a large multi-view function. |
| Technical depth /15 | 12 | 13 | Eight configurations and peak analysis. Independent paired inference and the single development calibration experiment improve interpretation. Unknown publication vintages persist. |
| Testing /15 | 13 | 14 | Tests perturb future/other-city inputs, verify hand-computed lags and windows, purge boundaries and serialize actual estimators. CI gains a calendar-gap chart regression. Browser interaction is still locally verified. |
| Evaluation /10 | 9 | 9 | Predictions match byte-for-byte, but the final period spans half a year and cannot confirm newly tuned methods. |
| Security /10 | 7 | 7 | Digest and type checks, loopback service, read-only mounts. Trust in local registry and unbounded download buffering limit broader deployment. |
| Documentation /10 | 9 | 9 | Model and dataset cards, source attribution, time diagram, genuine screenshots, runnable instructions, AI disclosure, 30 learning topics and 46 interview questions. |
| Deployment /5 | 4 | 4 | Docker, frozen environment and local workflow checks. Hosted CI unobserved. |
| User experience /5 | 3 | 4 | Calendar gap previously compressed on the performance plot. Repair uses elapsed dates, breaks missing-day paths and states the archive endpoint above all views. |
| **Total** | **83** | **86** | Local historical research demonstration. |

## Data and engineering findings

Inspected the four original files through c88716c and their archived equivalents. The original CSV has 1,000 rows, nine columns and no date or location. The original executable loaded a pickle-compatible object; this audit did not execute it. The training CLI reads only the verified timestamped city-day archive. Publisher metadata confirms version 12, CC0 and CPCB acknowledgement. The selected member is 29,531 × 16 across 26 cities, 2015-01-01 through 2020-07-01. There are 24,850 recorded AQIs, 543 above-domain AQIs, and 4,681 missing. Mumbai has 775 valid days. City-day coverage and pollutant definitions are detailed in [the card](DATASET_CARD.md) and [city counts](city_coverage.csv). Source units and original publication times lack independent per-record validation.

Fresh download SHA-256: 0d84b21c3e4878bbad8df362f2ab05f61ad959538dddf5918e714077ed3c1847. Exact final predictions SHA-256: 8abd94d1cfde0dccc408ad8205d04641e907180e0be7d574348dc0f34a4e2a63. All validation candidates, folds, interval radii and test group metrics matched recorded values. File dates and timings are run-specific.

One presentation-level temporal defect was verified: index-based chart geometry silently connected nonconsecutive eligible test days (Delhi has 181 scored days vs 182 in Mumbai). Corrected app.js and added tests/chart.test.cjs using irregular dates and expected SVG coordinates. This repair changes no model inputs, labels or scores. No forecasting leakage defect was observed.

Reproduce the new diagnostic with `uv run python scripts/independent_review.py` after acquisition. Run `node --test tests/chart.test.cjs` alongside the Python checks. The browser replay, API validation, safe artifact loading and training tests cover distinct behaviours. Python statement coverage excludes JS. Review the [scientific analysis](SCIENTIFIC_VALIDITY_REVIEW.md), [numerical tables](EVALUATION_REPORT.md), [security findings](SECURITY_REVIEW.md) and [release record](RELEASE_READINESS.md).

## Publication decision

Recommend the repaired branch for local portfolio use. The raw historical member is Git-ignored. At audit time the inherited legacy CSV and binary lacked a recorded provenance statement. The owner subsequently confirmed authorship and publication rights for both. [Owner-provided provenance](../data/README.md) No software license was added. These scores describe the local review of the submitted and repaired candidates.
