# Industrial Alarm Threshold Calibration (SKAB), with the PlantGuard fault-triage prototype

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25127349.svg)](https://doi.org/10.5281/zenodo.25127349)
[![tests](https://github.com/MHKhan50/industrial-alarm-threshold-calibration/actions/workflows/tests.yml/badge.svg)](https://github.com/MHKhan50/industrial-alarm-threshold-calibration/actions/workflows/tests.yml)

Version `0.2.0`

A reproducible Agentic AI research prototype for industrial equipment fault triage using synthetic telemetry. Five agents perform signal triage, evidence retrieval, risk assessment, maintenance-priority planning, and safety auditing.

**Main finding (real data):** A threshold set on the separate healthy run is useless here.

## Real-data study: SKAB pump rig, alarm calibration
`skab_study/` uses the Skoltech Anomaly Benchmark (a real water-circulation test rig, 8 sensors, 34 labelled fault
experiments plus one healthy run; read from GitHub at run time, not stored here). Question: should an alarm threshold
be set on a separate healthy run, or on the first minutes of the same run? Detectors: max z-score, Hotelling T²,
isolation forest, PCA residual. Kaggle (CPU, Internet on): `notebooks/skab_study_cpu.ipynb`.

### Results (Kaggle CPU, 34 experiments)
Each experiment is scored after its first 400 points; thresholds are the 99th percentile of the reference scores, so
about 1% of normal points should raise an alarm. 53% of scored points are faulty on average, so an alarm that fires on
every point already reaches F1 0.69.

![F1 and false-alarm rate by detector and calibration](skab_study/results/skab_calibration.png)

| Detector | Calibration | F1 | Recall | False-alarm rate | Runs with >10% false alarms |
|---|---|---|---|---|---|
| Max z-score | healthy run | 0.698 | 0.97 | 0.90 | 31 / 34 |
| Max z-score | first 400 s | 0.734 | 0.83 | 0.42 | 29 / 34 |
| Hotelling T² | healthy run | 0.699 | 0.97 | 0.89 | 31 / 34 |
| Hotelling T² | first 400 s | 0.736 | 0.86 | 0.50 | 31 / 34 |
| Isolation forest | healthy run | 0.679 | 0.92 | 0.85 | 32 / 34 |
| Isolation forest | first 400 s | 0.481 | 0.40 | 0.15 | 21 / 34 |
| PCA residual | healthy run | 0.698 | 0.97 | 0.90 | 32 / 34 |
| PCA residual | first 400 s | 0.733 | 0.79 | 0.37 | 26 / 34 |
| *Alarm on every point* | - | 0.692 | 1.00 | 1.00 | 34 / 34 |

1. **A threshold set on the separate healthy run is useless here.** It flagged 85-90% of normal points; its F1
   (0.68-0.70) is what an alarm that never switches off scores. The rig's normal state differs from run to run.
2. **Calibrating on the first minutes of the same run helps but is still far off target.** False alarms fell to
   15-50% of normal points, still 15-50 times the intended 1%: the normal state also drifts within a run.
3. **The F1 gain from local calibration is small and uncertain**: +0.036 to +0.037 for z-score, T² and PCA (95%
   bootstrap intervals over experiments include zero; local better in 22-25 of 34 runs). For isolation forest local
   calibration cut false alarms most but halved recall (F1 -0.20, CI -0.27 to -0.13).
4. **F1 alone misleads on SKAB.** With half the points faulty, a detector can look reasonable by alarming
   constantly; false-alarm rate and the always-alarm baseline have to be reported next to it.

Status: complete for this question. The synthetic five-agent triage prototype above is unchanged; a real triage
system would need thresholds that are re-estimated during operation, which these results argue for.

## Safety boundary
All sensor readings and maintenance records are synthetic. This project does not connect to PLC, SCADA, industrial control systems, or real equipment. It issues no machine commands and does not replace qualified maintenance personnel. Outputs are advisory research results only.

## macOS / VS Code setup
Clone the repository, open the `industrial-alarm-threshold-calibration` folder in VS Code, then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest -q
plantguard demo
plantguard benchmark --output reports/benchmark.json
```

Use `/opt/homebrew/bin/python3.11` instead of `python3` if preferred.

## Limitations

- **Prototype:** The prototype's telemetry is synthetic, and no code connects to real control systems.

## Roadmap

Open questions:

Does a decomposed multi-agent workflow improve traceability and safety-gated triage compared with a threshold-only baseline on controlled synthetic scenarios?

Expand scenarios with noise, drift, and sensor dropout; create expert-reviewed labels; compare threshold, classical ML, retrieval-augmented, and multi-agent methods; evaluate macro-F1, critical-fault recall, false-negative rate, calibration, abstention, latency, and cost. Current six-case synthetic results are smoke tests, not industrial validation.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
