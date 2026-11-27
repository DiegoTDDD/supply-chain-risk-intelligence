"""The dashboard's numbers, read from reports/results.json (written by the notebooks)."""

import json
from pathlib import Path

RESULTS_PATH = Path(__file__).resolve().parents[1] / "reports" / "results.json"


def load() -> dict:
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
