"""Load serialized calibration JSON artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def load_calibration(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def calibration_table(payload: dict) -> pd.DataFrame:
    rows = []
    for i, q in enumerate(payload.get("qubits", [])):
        row = {"qubit": i}
        for name, meta in q.items():
            if name in ("T1", "T2", "readout_error", "prob_meas0_prep1", "prob_meas1_prep0"):
                row[name] = meta.get("value")
        rows.append(row)
    return pd.DataFrame(rows)