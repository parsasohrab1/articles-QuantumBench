"""Train device vs external device benchmark generalization."""
from __future__ import annotations

import numpy as np

from quantumbench.baselines import compare_baselines_on_device
from quantumbench.model import BenchmarkResult, circuit_bell, circuit_single_x, run_benchmark


def train_external_eval(
    train_device: str = "FakeSherbrooke",
    external_device: str = "FakeKyoto",
    qubit_sets: list[list[int]] | None = None,
) -> dict:
    if qubit_sets is None:
        qubit_sets = [[0, 1], [2, 3], [4, 5], [10, 11]]
    train_rows, ext_rows = [], []
    for qubits in qubit_sets:
        bell = circuit_bell()
        tr = run_benchmark(train_device, bell, qubits, shots=2048, label="bell")
        ex = run_benchmark(external_device, bell, qubits, shots=2048, label="bell")
        train_rows.append(tr)
        ext_rows.append(ex)
        sx = circuit_single_x()
        train_rows.append(run_benchmark(train_device, sx, [qubits[0]], shots=2048, label="x_gate"))
        ext_rows.append(run_benchmark(external_device, sx, [qubits[0]], shots=2048, label="x_gate"))

    def summarize(rows: list[BenchmarkResult]) -> dict:
        return {
            "mean_fidelity_proxy": float(np.mean([r.fidelity_proxy for r in rows])),
            "circuits": [
                {
                    "circuit": r.circuit,
                    "qubits": r.qubits,
                    "fidelity_proxy": r.fidelity_proxy,
                }
                for r in rows
            ],
        }

    return {
        "train_device": train_device,
        "external_device": external_device,
        "train": summarize(train_rows),
        "external": summarize(ext_rows),
        "generalization_gap": float(
            np.mean([r.fidelity_proxy for r in train_rows])
            - np.mean([r.fidelity_proxy for r in ext_rows])
        ),
        "baselines_train_device": compare_baselines_on_device(train_device, qubit_sets=qubit_sets),
        "baselines_external_device": compare_baselines_on_device(external_device, qubit_sets=qubit_sets),
    }