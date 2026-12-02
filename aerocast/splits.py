import pandas as pd

FOLDS = [
    ("2018-07-01", "2019-01-01"),
    ("2019-01-01", "2019-07-01"),
    ("2019-07-01", "2019-10-01"),
]
CAL = ("2019-10-01", "2020-01-01")
TEST = ("2020-01-01", "2020-07-02")


def before(frame: pd.DataFrame, start: str) -> pd.DataFrame:
    return frame[frame.target_date < start]


def block(frame: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    return frame[(frame.Date >= start) & (frame.target_date < end)]
