# Local portfolio release

**Recommendation:** approve a private portfolio walkthrough on upgrade/v2. The package supports independent local reproduction. A public CI result and a human review of the portfolio claims remain pending. The archive ends in 2020, and peak interval coverage is inadequate for environmental alerting.

| Verification | Observed outcome |
|---|---|
| Clean checkout | Cloned upgrade/v2 into a separate directory with no existing environment, data or run. Installed Python 3.12 dependencies with uv sync --locked. |
| Acquisition | Downloaded version 12 from Kaggle and matched the exact city_day.csv SHA-256. The CLI also accepts the same verified member by local import. |
| Full reproducibility | Repeated the fixed training protocol in the clean checkout. All eight validation candidates' numerical metrics, fold metrics, model selection, calibration, test groups and Chennai transfer scores matched. The two final-test prediction CSVs were byte-identical. |
| Prediction evidence | SHA-256 of predictions.csv: 8abd94d1cfde0dccc408ad8205d04641e907180e0be7d574348dc0f34a4e2a63. The scientific run records training revision a0934ac; clean reproduction used 9ca3f6b. IDs and timings differ as intended. |
| Automated tests | 35 passed, 96.59% Python application statement coverage. Synthetic-fixture training, model selection, calibration, checked serialization, CLI and HTTP inference execute without the real archive in tests. |
| Static checks | Ruff lint and format checks passed; mypy passed on all ten application modules. |
| Security | Bandit reported zero medium/high issues. The low-severity subprocess import advisory concerns a fixed Git revision query. pip-audit reported no known vulnerabilities in the checked installed dependencies and skipped the local editable project. |
| Deployment | Docker image built locally; non-root serving with read-only mounts returned a ready health response and the historical Mumbai forecast. |
| Browser | Opened all four views in Chromium/Brave. Switched the reference model, checked the 390-pixel viewport for horizontal overflow and captured genuine desktop and mobile screenshots. |
| CI | Workflow passed local actionlint validation and its lint/test commands ran locally. No hosted workflow run was requested or observed. |
| History | Original main commit and its ancestors are preserved. Upgrade commits are isolated on upgrade/v2. No push, merge or public deployment occurred. |

The test run emits dependency deprecation warnings from pandas/NumPy date arithmetic and the Starlette HTTP test client. The lockfile pins the verified environment. Recheck these paths at the next dependency upgrade. Python coverage excludes browser JavaScript, screenshots and report scripts. Security scans are point-in-time checks. [Security review](SECURITY_REVIEW.md) · [Known limitations](KNOWN_LIMITATIONS.md)

## Independent review

The independent review approves a supervised historical portfolio demo. All 35 Python tests passed with 96.59% statement coverage. A separate Node regression covers the timeline repair. The reviewed image was built locally, with data and run directories mounted read-only. The owner subsequently confirmed publication rights for the two legacy artifacts and authorized a draft PR. Merge requires separate final approval. [Owner-provided provenance](../data/README.md) [Independent score and evidence](INDEPENDENT_AUDIT.md)
