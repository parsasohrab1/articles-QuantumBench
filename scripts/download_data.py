#!/usr/bin/env python3
"""Export IBM fake-provider calibration property snapshots to data/*.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from qiskit_ibm_runtime.fake_provider import FakeKyoto, FakeSherbrooke

DEVICES = {
    "FakeSherbrooke": FakeSherbrooke,
    "FakeKyoto": FakeKyoto,
}


def serialize_backend(name: str, backend) -> dict:
    props = backend.properties()
    qubits = []
    if props:
        for q in props.qubits:
            qubits.append(
                {
                    item.name: {"value": float(item.value), "unit": item.unit, "date": str(item.date)}
                    for item in q
                }
            )
    return {
        "device": name,
        "backend_name": backend.name,
        "last_update_date": str(props.last_update_date) if props else None,
        "num_qubits": backend.num_qubits,
        "qubits": qubits,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parents[1] / "data")
    args = p.parse_args()
    args.data_dir.mkdir(parents=True, exist_ok=True)
    for name, cls in DEVICES.items():
        payload = serialize_backend(name, cls())
        out = args.data_dir / f"{name}_calibration.json"
        out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()