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


def run_ideal_benchmark(
    circuit: QuantumCircuit,
    qubits: list[int],
    shots: int = 4096,
    label: str = "bell",
    device_label: str = "ideal_noiseless",
) -> BenchmarkResult:
    """Noiseless Aer simulator upper bound (not device-calibrated)."""
    sim = AerSimulator()
    return _execute_benchmark(device_label, circuit, qubits, shots, label, sim)


def run_uniform_depolarizing_benchmark(
    device: str,
    circuit: QuantumCircuit,
    qubits: list[int],
    shots: int = 4096,
    label: str = "bell",
    p_error: float | None = None,
) -> BenchmarkResult:
    """Homogenized-mean gate + readout errors from backend calibration (weak baseline)."""
    from qiskit_aer.noise import ReadoutError, depolarizing_error

    cls = BACKENDS[device]
    backend = cls()
    props = backend.properties()
    gate_errs: list[float] = []
    cx_errs: list[float] = []
    ro_errs: list[float] = []
    nq = backend.num_qubits
    for q in range(min(48, nq)):
        try:
            ro_errs.append(float(props.readout_error(q)))
        except Exception:
            pass
        for g in ("sx", "x", "rz", "h"):
            try:
                ge = props.gate_error(g, q)
                if ge is not None and ge == ge:
                    gate_errs.append(float(ge))
            except Exception:
                pass
        for g in ("cx", "ecr"):
            try:
                ge = props.gate_error(g, (q, (q + 1) % nq))
                if ge is not None and ge == ge:
                    cx_errs.append(float(ge))
            except Exception:
                pass
    mean_1q = p_error if p_error is not None else float(np.mean(gate_errs or [0.01]))
    mean_2q = float(np.mean(cx_errs or [0.02]))
    mean_ro = float(np.mean(ro_errs or [0.02]))
    nm = NoiseModel()
    err1 = depolarizing_error(min(max(mean_1q, 1e-6), 0.25), 1)
    err2 = depolarizing_error(min(max(mean_2q, 1e-6), 0.25), 2)
    nm.add_all_qubit_quantum_error(err1, ["x", "sx", "rz", "h"])
    nm.add_all_qubit_quantum_error(err2, ["cx", "ecr"])
    p0, p1 = max(0.0, min(1.0, 1.0 - mean_ro)), mean_ro
    nm.add_all_qubit_readout_error(ReadoutError([[p0, p1], [p1, p0]]))
    sim = AerSimulator(noise_model=nm)
    return _execute_benchmark(f"{device}_homogenized_mean_errors", circuit, qubits, shots, label, sim)


def _execute_benchmark(
    device: str,
    circuit: QuantumCircuit,
    qubits: list[int],
    shots: int,
    label: str,
    sim: AerSimulator,
) -> BenchmarkResult:
    transpiled = circuit.copy()
    result = sim.run(transpiled, shots=shots).result()
    counts = result.get_counts()
    p0 = counts.get("0" * circuit.num_qubits, 0) / shots
    if label == "bell":
        p11 = counts.get("1" * circuit.num_qubits, 0) / shots
        fidelity_proxy = float(p0 + p11)
    else:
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


def run_benchmark(
    device: str,
    circuit: QuantumCircuit,
    qubits: list[int],
    shots: int = 4096,
    label: str = "bell",
) -> BenchmarkResult:
    nm = noise_model_for(device)
    sim = AerSimulator(noise_model=nm)
    return _execute_benchmark(device, circuit, qubits, shots, label, sim)