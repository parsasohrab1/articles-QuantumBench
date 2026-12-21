"""Named baselines for calibration-conditioned benchmarking."""
from __future__ import annotations

import numpy as np

from quantumbench.model import (
    BenchmarkResult,
    circuit_bell,
    circuit_single_x,
    run_benchmark,
    run_ideal_benchmark,
    run_uniform_depolarizing_benchmark,
)


def compare_baselines_on_device(
    device: str,
    qubit_sets: list[list[int]] | None = None,
    shots: int = 2048,
) -> dict:
    if qubit_sets is None:
        qubit_sets = [[0, 1], [2, 3], [4, 5], [10, 11]]

    rows: dict[str, list[BenchmarkResult]] = {
        "calibration_conditioned": [],
        "homogenized_mean_errors": [],
        "ideal_noiseless": [],
    }
    for qubits in qubit_sets:
        bell = circuit_bell()
        sx = circuit_single_x()
        rows["calibration_conditioned"].append(
            run_benchmark(device, bell, qubits, shots=shots, label="bell")
        )
        rows["calibration_conditioned"].append(
            run_benchmark(device, sx, [qubits[0]], shots=shots, label="x_gate")
        )
        rows["homogenized_mean_errors"].append(
            run_uniform_depolarizing_benchmark(device, bell, qubits, shots=shots, label="bell")
        )
        rows["homogenized_mean_errors"].append(
            run_uniform_depolarizing_benchmark(device, sx, [qubits[0]], shots=shots, label="x_gate")
        )
        rows["ideal_noiseless"].append(run_ideal_benchmark(bell, qubits, shots=shots, label="bell"))
        rows["ideal_noiseless"].append(
            run_ideal_benchmark(sx, [qubits[0]], shots=shots, label="x_gate")
        )

    def mean_fid(key: str) -> float:
        return float(np.mean([r.fidelity_proxy for r in rows[key]]))

    return {
        "device": device,
        "shots": shots,
        "mean_fidelity_proxy": {k: mean_fid(k) for k in rows},
        "calibration_minus_homogenized": mean_fid("calibration_conditioned")
        - mean_fid("homogenized_mean_errors"),
    }