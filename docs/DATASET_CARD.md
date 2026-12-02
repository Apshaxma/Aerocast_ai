# Historical city-day archive

Rohan Rao's version 12 archive credits CPCB and publishes hourly and daily station and city files plus station metadata. The selected city_day.csv reports one date per city. It includes the publisher's AQI and category. This experiment predicts that published column without recreating official subindices or asserting that each row is a certified CPCB bulletin. CC0 is the publisher's dedication for the compilation. Source attribution remains visible throughout the project. The software has no newly assigned license. [Publisher](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) · [Metadata](https://www.kaggle.com/api/v1/datasets/view/rohanrao/air-quality-data-in-india)

| Property | Verified from downloaded member |
|---|---|
| Size | 29,531 rows × 16 columns |
| Calendar | 2015-01-01 through 2020-07-01, varying by city |
| Locations | 26 Indian cities, city aggregates |
| Recorded AQI | 24,850 nonmissing, including 543 above 500 |
| Eligible AQI domain | 24,307 nonmissing values in 0–500, before lag/label requirements |
| Mumbai | 2,009 rows, 775 usable AQIs; first AQI 2018-05-07 |
| Calendar integrity | No duplicate city-dates or missing date rows inside each city's coverage span |
| Timing assumption | Date interpreted as a local civil day in Asia/Kolkata; issue after the day's measurements become available |

The sample omits rural areas and masks station-level extremes. The publisher supplies no vintage history, publication hour or per-row unit metadata. The frozen range policy removes out-of-index AQIs while preserving pollutant extremes and original bytes. All archive-wide exclusions and city counts are exposed in the EDA. Reproduction uses the member hash, not the mutable latest dataset label.

## Source selection

CPCB supplies the national AQI methodology and is the upstream source credited by Rao. Its public bulletin and monitoring interfaces are valuable for individual official reports. A historical experiment needs a stable dated extract. The OGD historical ambient-air catalog includes pollutant observations, with varying resources and methodology. We did not verify a single equivalent versioned Mumbai AQI series through that catalog. The Rao extract supplied the target, license label, city history and reproducible bytes needed here. [CPCB](https://cpcb.nic.in/) · [OGD catalog](https://www.data.gov.in/catalog/historical-daily-ambient-air-quality-data)

The UCI Beijing Multi-Site archive is a viable CC BY 4.0 alternative with 420,768 hourly observations at 12 sites during 2013–2017. It records pollutant concentrations and meteorology. A suitable alternative task would forecast PM2.5 in µg/m³. Geographic coverage and target definition favored the Indian archive for this cycle. [UCI dataset](https://archive.ics.uci.edu/dataset/501/beijingmultisiteairqualitydata)

[Acquisition and hash](../data/README.md) · [Dictionary](DATA_DICTIONARY.md) · [City coverage](city_coverage.csv)

## Independent review

The independent download reproduced the member hash and city coverage. Ahmedabad reports AQI 2,049 on 2018-02-19; 412 of the 543 above-domain values occur there. This concentration makes range filtering geographically uneven. CC0 permits redistribution without an attribution condition to the extent of the dedicator’s rights. Attribution to Rao and CPCB is retained for provenance. Publisher metadata cannot independently clear underlying third-party rights. The review branch excludes the downloaded archive.
