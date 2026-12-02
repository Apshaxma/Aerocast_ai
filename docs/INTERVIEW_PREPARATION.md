# Interview preparation

Answer each question with a definition, a concrete example from the archive and a limitation. The learning guide provides the concepts; the audit, evaluation report and model card provide the numbers.

1. Why might a city's complete-case mean understate a severe episode?
2. Why might the probability of coverage given a peak differ from nominal coverage?
3. How can seasonality create correlation between unrelated series?
4. What would a one-unit coefficient mean after scaling?
5. Why is explicitly inverting XᵀX fragile with correlated lags?
6. Why does predictor scaling affect convergence?
7. How does changing a feature's scale change a ridge penalty?
8. Why can a regression tree struggle beyond the largest training target?
9. Why can a forest beat a baseline on RMSE while losing on MAE?
10. Why would out-of-bag error be inadequate for deployment-time evaluation?
11. How do learning rate and number of stages interact?
12. What role does λ play when a leaf has few examples?
13. Why is mean signed error on a test set different from bias in the bias–variance decomposition?
14. How could a temporal regime shift mimic overfitting?
15. Why can't nine untimestamped legacy columns establish a next-day target?
16. Does one changing city average prove a physical emissions trend?
17. How would collapsing missing dates change a lag correlation?
18. When does weekly seasonal persistence become a weak baseline?
19. What bug would arise from shifting a multi-city table globally?
20. Why would a centered rolling mean improve offline performance artificially?
21. Which type of leakage cannot be ruled out without publication vintages?
22. Why is a random row holdout optimistic for lagged city series?
23. How can weighting every city-day differ from weighting every city equally?
24. Can a model have lower MAE and higher RMSE?
25. Why is test R² neither classification accuracy nor skill relative to persistence?
26. Why does exchangeability fail for neighboring days or nearby cities?
27. How can correlated pollutant histories change the meaning of SHAP values?
28. What evidence would distinguish covariate shift from model degradation?
29. Why do two deterministic runs have different run IDs and timing fields?
30. Why does checking an artifact hash require a trusted metadata source?
31. Which hash identifies the member that training consumes, and why hash the member instead of the containing ZIP?
32. How would you distinguish publisher-reported AQI from a reconstructed official index?
33. What did the original in-sample linear fit reveal and what could it never establish?
34. How would you distinguish a missing date row from a missing AQI on a present date?
35. Which measurements survive the range checks, and which AQIs are ineligible?
36. Why were early Mumbai observations insufficient for estimating historical performance?
37. Which assumptions about archive publication remain untestable from the CSV?
38. How would you extend the study to three-day targets without a leakage gap?
39. Why is the weekly comparison evaluated on the same rows as the other candidates?
40. How do you interpret a 62.9% high-pollution coverage rate for a nominal 90% interval?
41. What does the unseen Chennai check establish when persistence wins?
42. What is the difference between a checksum and a signature from a trusted publisher?
43. Which requests should receive 404, 409, 422 and 503 from this service?
44. What would you need before making public-health or current-day claims?
45. What is the smallest additional experiment that could test whether forecast weather improves performance?
46. How would you compare persistence with the forest while accounting for temporal correlation in their paired errors?

## Five-minute walkthrough

| Time | Show | Explain |
|---|---|---|
| 0:00–0:45 | Legacy audit and archive hash | Why a static estimation example cannot support a forecast |
| 0:45–1:45 | Mumbai overview and issue date | Walk through AQI 53, the July 2 target and the 6–100 interval |
| 1:45–2:45 | Split plot and leakage test | City calendar, target shift, purge and separate calibration |
| 2:45–3:45 | Model performance | Persistence narrowly wins on MAE, while OLS has better validation RMSE |
| 3:45–4:30 | Peak coverage and worst cases | Where a plausible-looking forecast misses badly |
| 4:30–5:00 | CLI, run metadata and tests | Show how another engineer can reproduce and inspect the result |
