# Reading the archive

Run `uv run python scripts/report.py` after training to regenerate figures and tables. The full archive has 29,531 rows, 16 fields and 26 cities. City-day keys have 0 duplicates. All city calendars are contiguous within their own coverage spans. A present date can still have missing measurements. There are 4,681 missing AQIs and 543 above the defined index range. Those high targets are preserved in the source and flagged as unusable in this experiment. Valid high pollution episodes up to 500 remain eligible.

![Archive patterns](figures/archive.png)

Across the four model cities the available-day AQI means are {'Bengaluru': 94.3, 'Delhi': 252.1, 'Hyderabad': 108.2, 'Mumbai': 105.4}. Cross-city differences also reflect which days and stations contributed. Mumbai first reports AQI on 2018-05-07; the gap in its early trend denotes unavailable observations. Monthly means range from 67.0 in month 7 to 167.7 in month 12. This seasonal pattern is descriptive. Monitoring changes, meteorology and emissions cannot be separated with these city aggregates. Year-to-year slopes would confound changing coverage with environmental change.

![Distributions and lags](figures/distributions.png)

Mumbai's daily AQI spans 40–307, with median 91 and 90th percentile 178. Weekday means span 102.3–110.4, a smaller spread than monthly means. Daily records cannot resolve within-day cycles. Mumbai lag-one and lag-seven Pearson correlations are 0.898 and 0.724 respectively on valid calendar pairs. This dependence motivates persistence. Correlations on levels also contain seasonality and do not establish a causal time delay.

Mumbai PM2.5 and same-day AQI correlate at 0.94. AQI construction uses pollutant readings, so part of this association can arise mechanically. Pairwise deletion gives different sample sizes for different pairs. The pollutant distributions have different scales, long tails and unequal coverage. No percentile trimming is applied to pollutant events. Raw maxima need source-level sensor verification before physical interpretation.

## Full archive field summary

|         |   count |   mean |    std |   min |   25% |    50% |    75% |     max |   missing |
|:--------|--------:|-------:|-------:|------:|------:|-------:|-------:|--------:|----------:|
| AQI     |   24850 | 166.46 | 140.7  | 13    | 81    | 118    | 208    | 2049    |      4681 |
| PM2.5   |   24933 |  67.45 |  64.66 |  0.04 | 28.82 |  48.57 |  80.59 |  949.99 |      4598 |
| PM10    |   18391 | 118.13 |  90.61 |  0.01 | 56.26 |  95.68 | 149.74 | 1000    |     11140 |
| NO      |   25949 |  17.57 |  22.79 |  0.02 |  5.63 |   9.89 |  19.95 |  390.68 |      3582 |
| NO2     |   25946 |  28.56 |  24.47 |  0.01 | 11.75 |  21.69 |  37.62 |  362.21 |      3585 |
| NOx     |   25346 |  32.31 |  31.65 |  0    | 12.82 |  23.52 |  40.13 |  467.63 |      4185 |
| NH3     |   19203 |  23.48 |  25.68 |  0.01 |  8.58 |  15.85 |  30.02 |  352.89 |     10328 |
| CO      |   27472 |   2.25 |   6.96 |  0    |  0.51 |   0.89 |   1.45 |  175.81 |      2059 |
| SO2     |   25677 |  14.53 |  18.13 |  0.01 |  5.67 |   9.16 |  15.22 |  193.86 |      3854 |
| O3      |   25509 |  34.49 |  21.69 |  0.01 | 18.86 |  30.84 |  45.57 |  257.73 |      4022 |
| Benzene |   23908 |   3.28 |  15.81 |  0    |  0.12 |   1.07 |   3.08 |  455.03 |      5623 |
| Toluene |   21490 |   8.7  |  19.97 |  0    |  0.6  |   2.97 |   9.15 |  454.85 |      8041 |
| Xylene  |   11422 |   3.07 |   6.32 |  0    |  0.14 |   0.98 |   3.35 |  170.37 |     18109 |

[City coverage and missing calendar intervals](city_coverage.csv) · [Field definitions and measurement-unit limitations](DATA_DICTIONARY.md)

City averages conceal within-city station variation. Four selected cities represent monitored urban areas. The separate Chennai check measures transfer to one other monitored city. Unknown publication and revision times limit historical issuance fidelity. These full-archive descriptions were generated after the fixed experiment and were not used for candidate selection.
