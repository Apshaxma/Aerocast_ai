# Engineering audit · 88/100

Scores are judgment calls against the supplied rubric. Tests, plots and published run metadata support the assessment. The original score was 16/100. This is one bounded review; model performance was never tuned to raise an engineering score.

| Dimension | Before | After | Evidence and remaining deduction |
|---|---:|---:|---|
| Core functionality /15 | 5 | 14 | Verified acquisition, train, evaluate, local inference, four-city dashboard. One historical horizon. |
| Architecture and quality /15 | 2 | 13 | Shared features, separate modules, atomic registry, CLI and typed HTTP contract. Runtime config and model set intentionally limited. |
| Technical depth /15 | 2 | 13 | Purged multi-city folds, eight configurations, held-out calibration, transfer and peak analysis. Short final period; no data vintages. |
| Testing and reliability /15 | 0 | 14 | Leakage perturbation, calendar gaps, boundaries, API errors and all learned artifact families. Browser interaction checks were local. |
| Evaluation and reproducibility /10 | 0 | 9 | Hash-pinned archive, lockfile, fold metrics, baseline comparison, real held-out observations. Publication timing is assumed. |
| Security and privacy /10 | 2 | 8 | Checked local artifacts, isolated legacy bytes, non-root container and typed requests. Trusts local metadata and has no public-service controls. |
| Documentation /10 | 0 | 9 | Dataset/model cards, evidence, 30-topic learning guide, interview preparation and AI disclosure. Independent human reproduction remains pending. |
| Deployment and CI/CD /5 | 1 | 4 | Local Docker execution and CI checks. Hosted workflow awaits an approved push. |
| User experience /5 | 4 | 4 | Historical dates, forecasts, uncertainty, comparisons and responsive views. Accessibility has only limited local verification. |
| **Total** | **16** | **88** | **Suitable for local portfolio demonstration.** |

[Verification record](RELEASE_READINESS.md) · [Performance evidence](EVALUATION_REPORT.md) · [Known limitations](KNOWN_LIMITATIONS.md)
