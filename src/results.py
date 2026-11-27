"""Headline metrics, recorded by the notebooks in reports/results.json.

The README and the dashboard show only numbers from this file, and CI re-runs the notebooks on
the real data and compares (scripts/check_results.py, ADR 0007).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

RESULTS_PATH = Path(__file__).resolve().parents[1] / "reports" / "results.json"


def _plain(value: object) -> object:
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float):
        return round(value, 6)
    return value


def record(module: str, path: Path | None = None, **metrics: object) -> dict:
    """Replace one module's metrics in the results file and return them.

    RESULTS_PATH can be redirected with the SUPPLY_CHAIN_RESULTS environment variable, which CI
    uses to write fresh results next to the committed ones.
    """
    path = path or Path(os.environ.get("SUPPLY_CHAIN_RESULTS", RESULTS_PATH))
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    data[module] = {k: _plain(v) for k, v in metrics.items()}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return data[module]


def load(path: Path = RESULTS_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
