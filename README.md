# articles-QuantumBench

Reproducible IBM-device benchmark suite driven by **real calibration property snapshots** from `qiskit_ibm_runtime.fake_provider` (FakeSherbrooke, FakeKyoto), executed in **Qiskit Aer** noisy simulation with operational replay and alerts.

**Author:** Mohammad Parsa Sohrabi — oil.ms.sohrabi@gmail.com

## Quick start

```bash
pip install -r requirements.txt
pip install -e .
python3 scripts/run_all.py
python3 -m pytest -q
```

## TRL5 evidence (precise scope)

| Claim | Evidence |
|-------|----------|
| Real IBM calibration snapshots serialized | `data/FakeSherbrooke_calibration.json`, `data/FakeKyoto_calibration.json` |
| Noise models from those backends | `quantumbench.model.noise_model_for` |
| Train (Sherbrooke) vs external (Kyoto) | `train_vs_external` in `results/results.json` |
| Operational calibration-conditioned replay | `operational_replay` latency/drift/failures |
| Unit tests + one-command pipeline | `tests/`, `scripts/run_all.py` |

**TRL5 statement:** Demonstrated on real IBM hardware **calibration snapshots** in Aer noisy simulation with device-to-device external validation and rolling replay. **Not demonstrated:** live IBM Quantum queue execution on physical QPUs (no API token / no exclusive hardware jobs in this repo).

## Data

`scripts/download_data.py` exports T1/T2/readout/gate error tables from FakeSherbrooke and FakeKyoto into `data/`.