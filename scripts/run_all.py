#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from quantumbench.alerts import fidelity_alerts, summarize  # noqa: E402
from quantumbench.evaluate import train_external_eval  # noqa: E402
from quantumbench.ingest import calibration_table, load_calibration  # noqa: E402
from quantumbench.model import circuit_bell, run_benchmark  # noqa: E402
from quantumbench.operational import calibration_replay  # noqa: E402


def main() -> None:
    subprocess.run([sys.executable, str(ROOT / "scripts" / "download_data.py")], check=True)
    data = ROOT / "data"
    sher = load_calibration(data / "FakeSherbrooke_calibration.json")
    kyoto = load_calibration(data / "FakeKyoto_calibration.json")

    eval_metrics = train_external_eval()
    operational_s = calibration_replay("FakeSherbrooke")
    operational_k = calibration_replay("FakeKyoto")

    bench_for_alerts = [
        run_benchmark("FakeSherbrooke", circuit_bell(), [0, 1], shots=2048, label="bell"),
        run_benchmark("FakeKyoto", circuit_bell(), [0, 1], shots=2048, label="bell"),
    ]
    alerts = summarize(fidelity_alerts(bench_for_alerts, threshold=0.9))

    results = {
        "calibration_artifacts": {
            "FakeSherbrooke_last_update": sher.get("last_update_date"),
            "FakeKyoto_last_update": kyoto.get("last_update_date"),
            "sherbrooke_mean_T1_us": float(calibration_table(sher)["T1"].mean()),
            "kyoto_mean_T1_us": float(calibration_table(kyoto)["T1"].mean()),
        },
        "train_vs_external": eval_metrics,
        "operational_replay": {"FakeSherbrooke": operational_s, "FakeKyoto": operational_k},
        "alerts": alerts,
        "maturity_level": 5,
        "maturity_scope": (
            "maturity level 5 (scoped): calibration-conditioned benchmark and operational replay "
            "validated on real IBM device calibration property snapshots embedded in "
            "qiskit_ibm_runtime fake_provider (FakeSherbrooke, FakeKyoto) executed in Qiskit Aer "
            "noisy simulation with named baselines (ideal noiseless, homogenized mean gate/readout errors). "
            "Live exclusive IBM Quantum QPU jobs were NOT executed in this repository run."
        ),
    }

    out_dir = ROOT / "results"
    fig_dir = ROOT / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    t1_s = calibration_table(sher)["T1"].iloc[:32]
    t1_k = calibration_table(kyoto)["T1"].iloc[:32]
    plt.figure(figsize=(8, 3))
    plt.plot(t1_s.values, label="Sherbrooke T1 (us)")
    plt.plot(t1_k.values, label="Kyoto T1 (us)")
    plt.xlabel("qubit index")
    plt.ylabel("T1 (µs)")
    plt.title("IBM calibration snapshot: T1 by qubit")
    plt.legend()
    plt.tight_layout()
    plt.savefig(fig_dir / "t1_comparison.png", dpi=120)
    plt.close()

    base_train = eval_metrics["baselines_train_device"]["mean_fidelity_proxy"]
    labels = list(base_train.keys())
    vals = [base_train[k] for k in labels]
    plt.figure(figsize=(6, 3))
    plt.bar(range(len(labels)), vals, color=["#2a6f97", "#e9c46a", "#e76f51"])
    plt.xticks(range(len(labels)), [l.replace("_", "\n") for l in labels], fontsize=8)
    plt.ylabel("mean fidelity proxy")
    plt.title(f"Baselines on {eval_metrics['train_device']}")
    plt.ylim(0, 1.05)
    plt.tight_layout()
    plt.savefig(fig_dir / "baseline_comparison.png", dpi=120)
    plt.close()

    print(json.dumps({k: results[k] for k in results if k != "train_vs_external"}, indent=2))


if __name__ == "__main__":
    main()