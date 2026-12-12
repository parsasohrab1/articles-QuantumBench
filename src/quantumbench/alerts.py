"""Alerts when benchmark fidelity breaches calibration-informed thresholds."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass
class BenchAlert:
    device: str
    circuit: str
    fidelity_proxy: float
    threshold: float
    message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def fidelity_alerts(results, threshold: float = 0.85) -> list[BenchAlert]:
    alerts: list[BenchAlert] = []
    for r in results:
        if r.fidelity_proxy < threshold:
            alerts.append(
                BenchAlert(
                    device=r.device,
                    circuit=r.circuit,
                    fidelity_proxy=r.fidelity_proxy,
                    threshold=threshold,
                    message=f"{r.device} {r.circuit} fidelity proxy {r.fidelity_proxy:.3f} < {threshold}",
                )
            )
    return alerts


def summarize(alerts: list[BenchAlert]) -> dict[str, Any]:
    return {"count": len(alerts), "samples": [a.to_dict() for a in alerts[:10]]}