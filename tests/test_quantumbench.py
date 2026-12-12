from pathlib import Path

from quantumbench.ingest import load_calibration
from quantumbench.model import run_benchmark, circuit_bell

DATA = Path(__file__).resolve().parents[1] / "data"


def test_calibration_json_exists():
    p = DATA / "FakeSherbrooke_calibration.json"
    if not p.exists():
        from scripts.download_data import main as dl  # type: ignore

        dl()
    payload = load_calibration(p)
    assert payload["num_qubits"] >= 100
    assert len(payload["qubits"]) >= 100


def test_aer_benchmark_runs():
    r = run_benchmark("FakeSherbrooke", circuit_bell(), [0, 1], shots=256, label="bell")
    assert 0.0 <= r.fidelity_proxy <= 1.0