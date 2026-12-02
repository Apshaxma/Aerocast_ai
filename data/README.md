# Acquire the historical archive

From the repository root, run `uv run aerocast download`. The command downloads the public version-12 ZIP from Kaggle, reads only its named city_day.csv entry, checks its SHA-256, and atomically installs it under data/raw/. A local copy can be imported with `uv run aerocast download --from-file /path/to/city_day.csv`. Keep original bytes, including line endings. The CLI rejects other files, unit conventions and archive versions.

| Field | Value |
|---|---|
| Publisher | Rohan Rao (Vopani), crediting India's Central Pollution Control Board |
| Archive | Air Quality Data in India (2015–2020), Kaggle version 12 |
| Last publisher update | 2020-07-28 |
| Archive license label | CC0 Public Domain |
| Member size | 2,574,056 bytes |
| SHA-256 | 0d84b21c3e4878bbad8df362f2ab05f61ad959538dddf5918e714077ed3c1847 |

[Publisher and attribution](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) · [Publisher metadata](https://www.kaggle.com/api/v1/datasets/view/rohanrao/air-quality-data-in-india) · [CC0 terms](https://creativecommons.org/publicdomain/zero/1.0/)

The historical ZIP and raw CSV are excluded from Git. The repository owner confirms that they generated legacy/data.csv and trained legacy/aqi_model.pkl for their academic AQI prediction project and hold the rights to publish both. This owner-provided confirmation establishes their provenance for this release. The generation procedure, measurement units and training recipe remain undocumented. No run reads it for historical forecasting.
