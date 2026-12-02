# File contract and measurement interpretation

The importer fixes the archive version, field names, recording convention and bytes together. City is the location key. Date is an ISO calendar date with no source offset or publication hour. AQI is a dimensionless publisher-reported index. AQI_Bucket is the source's text category. It is never a predictor. Each remaining field represents an archived daily concentration.

| Fields | Meaning | Treatment |
|---|---|---|
| PM2.5, PM10 | Fine and coarse-inclusive particulate mass by aerodynamic diameter threshold in µm | Use previous-day values |
| NO, NO2, NOx | Nitric oxide, nitrogen dioxide and nitrogen oxides | NO2 lag enters model |
| NH3 | Ammonia | EDA |
| CO | Carbon monoxide | Previous-day value |
| SO2, O3 | Sulfur dioxide and ozone | Previous-day values |
| Benzene, Toluene, Xylene | Aromatic compounds | EDA |
| AQI | Source city-day index | 0–500 inclusive, missing otherwise |
| AQI_Bucket | Publisher category | Display context only |

CPCB's index methodology expresses CO in mg/m³ and PM2.5, PM10, NO2, SO2, O3 and NH3 in µg/m³. The compilation does not embed per-column units or source-station conversion logs in city_day.csv. Concentration inputs retain their archive scales. The checksum prevents substituting another file with unknown unit conversions. This cannot validate physical units for every historical sensor. No unit assumption is made for NO, NOx or the aromatic compounds in calculations. No health thresholds or AQI subindices are computed from concentrations. [CPCB methodology](https://www.cpcb.nic.in/displaypdf.php?id=bmF0aW9uYWwtYWlyLXF1YWxpdHktaW5kZXgvRklOQUwtUkVQT1JUX0FRSV8ucGRm)

Exact duplicate rows collapse; conflicting city-date rows fail validation. Nonnumeric or malformed dates fail. Negative or nonfinite measurements become missing. Valid high concentrations remain unchanged. Only the target and reference-baseline inputs must be observed for scoring. Other predictors use fold-local medians, with a configurable mean alternative. The issued numerical forecast is bounded to [0,500]. The UI rounds half up for an integer CPCB category and reports values outside 0–500 as outside the index range.

| Integer AQI | CPCB band |
|---|---|
| 0–50 | Good |
| 51–100 | Satisfactory |
| 101–200 | Moderately polluted |
| 201–300 | Poor |
| 301–400 | Very poor |
| 401–500 | Severe |
