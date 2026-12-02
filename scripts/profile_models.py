"""Measure candidates on the last validation fold, excluding final-test observations."""

import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import skops.io as sio
from threadpoolctl import threadpool_limits

from aerocast import splits
from aerocast.data import CITIES, read
from aerocast.features import eligible, make_features
from aerocast.models import NAMES, fit, predict


@threadpool_limits.wrap(limits=1)
def main():
    data = read()
    rows = eligible(make_features(data[data.City.isin(CITIES)]))
    start, end = splits.FOLDS[-1]
    train = splits.before(rows, start)
    one = splits.block(rows, start, end).iloc[:1]
    results = []
    for name in NAMES:
        t = time.perf_counter()
        model = fit(name, train)
        seconds = time.perf_counter() - t
        rss = psutil.Process().memory_info().rss / 2**20
        payload = sio.dumps(model) if model is not None else b""
        timings = []
        for _ in range(40):
            t = time.perf_counter()
            predict(name, model, one)
            timings.append((time.perf_counter() - t) * 1000)
        results.append([name, seconds, rss, len(payload), np.median(timings)])
        if payload:
            print(name, sio.get_untrusted_types(data=payload))
    report = pd.DataFrame(
        results,
        columns=[
            "Candidate",
            "Fit seconds",
            "Process RSS MiB",
            "Artifact bytes",
            "Median one-row ms",
        ],
    )
    Path("docs/CANDIDATE_PROFILE.md").write_text(
        "# Candidate resource measurements\n\nFit on the training side of the last validation fold, with one native-library thread. Forty warm predictions on one validation row include feature column selection and model transformation. RSS is a post-fit snapshot of the shared Python process, including pandas, imported libraries and allocator reuse. It is neither an isolated model footprint nor peak training memory. Bytes measure the skops representation, with zero executable artifact bytes for algebraic rules. Reproduce with `uv run python scripts/profile_models.py`.\n\n"
        + report.round(4).to_markdown(index=False)
        + "\n"
    )


if __name__ == "__main__":
    main()
