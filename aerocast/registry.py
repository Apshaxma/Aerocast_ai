"""Local-only immutable run directories, checked before deserialisation."""

import importlib.metadata as md
import json
import os
import re
import uuid
from pathlib import Path

import skops.io as sio

from .data import SHA, digest
from .features import FEATURES
from .models import BASE, NAMES

# Exact extra scientific types emitted by the pinned, locally fitted candidates.
ALLOWED = {
    "numpy.dtype",
    "sklearn.tree._tree.Tree",
    "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor",
}
VERSIONS = ("scikit-learn", "numpy", "scipy", "skops", "pandas")


def versions() -> dict:
    return {name: md.version(name) for name in VERSIONS}


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, default=str) + "\n")


def publish(root: Path, staging: Path, run_id: str) -> None:
    staging.rename(root / run_id)
    pointer = root / f".current-{uuid.uuid4().hex}"
    pointer.write_text(run_id)
    os.replace(pointer, root / "current")


def load(root: Path):
    run_id = (root / "current").read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{32}", run_id):
        raise ValueError("Invalid registry pointer")
    run = root / run_id
    info = json.loads((run / "metadata.json").read_text())
    if (
        info["format"] != 1
        or info["id"] != run_id
        or info["features"] != FEATURES
        or info["dataset_sha256"] != SHA
        or info["versions"] != versions()
        or info["winner"] not in NAMES
    ):
        raise ValueError("Incompatible model or feature version")
    model = None
    if info["winner"] not in BASE:
        path = run / "model.skops"
        if digest(path) != info["model_sha256"]:
            raise ValueError("Model checksum mismatch")
        unknown = set(sio.get_untrusted_types(file=path))
        if unknown - ALLOWED:
            raise ValueError("Unapproved model type")
        model = sio.load(path, trusted=sorted(unknown))
        if list(model.feature_names_in_) != FEATURES:
            raise ValueError("Model feature order mismatch")
    return run, info, model
