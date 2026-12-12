"""Rolling qubit-subset replay with latency, drift, failure reporting."""
from __future__ import annotations

import time
from typing import Any

import numpy as np

from quantumbench.model import circuit_single_x, run_benchmark


def calibration_replay(
    device: str = "FakeSherbrooke",
    qubits: list[int] | None = None,
    window: int = 8,
) -> dict[str, Any]:
    if qubits is None:
        qubits = list(range(20))
    latencies: list[float] = []
    fidelities: list[float] = []
    failures = 0
    alerts = 0
    baseline: float | None = None

    for start in range(0, max(1, len(qubits) - window + 1)):
        subset = qubits[start : start + window]
        t0 = time.perf_counter()
        try:
            res = run_benchmark(device, circuit_single_x(), [subset[0]], shots=1024, label="x_gate")
        except Exception:
            failures += 1
            continue
        latencies.append((time.perf_counter() - t0) * 1000.0)
        fidelities.append(res.fidelity_proxy)
        if baseline is None:
            baseline = res.fidelity_proxy
        elif baseline - res.fidelity_proxy > 0.08:
            alerts += 1

    drift = float(np.std(fidelities[-5:])) if len(fidelities) >= 5 else float("nan")
    return {
        "device": device,
        "replay_windows": len(latencies),
        "mean_latency_ms": float(np.mean(latencies)) if latencies else float("nan"),
        "p95_latency_ms": float(np.percentile(latencies, 95)) if latencies else float("nan"),
        "mean_fidelity_proxy": float(np.mean(fidelities)) if fidelities else float("nan"),
        "fidelity_drift_std": drift,
        "fidelity_drop_alerts": alerts,
        "run_failures": failures,
    }