"""Noise models and standard benchmark circuits."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from qiskit_ibm_runtime.fake_provider import FakeKyoto, FakeSherbrooke

BACKENDS = {
    "FakeSherbrooke": FakeSherbrooke,
    "FakeKyoto": FakeKyoto,
}


@dataclass
class BenchmarkResult:
    device: str
    circuit: str
    qubits: list[int]
    p0: float
    fidelity_proxy: float
    shots: int


def noise_model_for(device: str) -> NoiseModel:
    cls = BACKENDS[device]
    return NoiseModel.from_backend(cls())


def circuit_bell() -> QuantumCircuit:
    """Two-qubit entangling circuit on logical qubits 0 and 1 (noise model maps to backend)."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return qc


def circuit_single_x() -> QuantumCircuit:
    qc = QuantumCircuit(1, 1)
    qc.x(0)
    qc.measure(0, 0)
    return qc


def run_benchmark(
    device: str,
    circuit: QuantumCircuit,
    qubits: list[int],
    shots: int = 4096,
    label: str = "bell",
) -> BenchmarkResult:
    nm = noise_model_for(device)
    sim = AerSimulator(noise_model=nm)
    transpiled = circuit.copy()
    result = sim.run(transpiled, shots=shots).result()
    counts = result.get_counts()
    # for bell, ideal dominant |00> and |11>; use |00> probability as sanity
    p0 = counts.get("0" * circuit.num_qubits, 0) / shots
    if label == "bell":
        p11 = counts.get("1" * circuit.num_qubits, 0) / shots
        fidelity_proxy = float(p0 + p11)
    else:
        # x gate on |0> expects |1>
        p1 = counts.get("1", 0) / shots
        fidelity_proxy = float(p1)
    return BenchmarkResult(
        device=device,
        circuit=label,
        qubits=qubits,
        p0=float(p0),
        fidelity_proxy=fidelity_proxy,
        shots=shots,
    )