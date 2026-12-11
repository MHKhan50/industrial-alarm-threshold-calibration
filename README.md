# PlantGuard: Industrial Fault Triage AgentBench

Version `0.1.0`

A reproducible Agentic AI research prototype for industrial equipment fault triage using synthetic telemetry. Five agents perform signal triage, evidence retrieval, risk assessment, maintenance-priority planning, and safety auditing.

## Research question
Does a decomposed multi-agent workflow improve traceability and safety-gated triage compared with a threshold-only baseline on controlled synthetic scenarios?

## Safety boundary
All sensor readings and maintenance records are synthetic. This project does not connect to PLC, SCADA, industrial control systems, or real equipment. It issues no machine commands and does not replace qualified maintenance personnel. Outputs are advisory research results only.

## macOS / VS Code setup
Clone the repository, open the `industrial-fault-triage-agentbench` folder in VS Code, then run:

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

## Research roadmap
Expand scenarios with noise, drift, and sensor dropout; create expert-reviewed labels; compare threshold, classical ML, retrieval-augmented, and multi-agent methods; evaluate macro-F1, critical-fault recall, false-negative rate, calibration, abstention, latency, and cost. Current six-case synthetic results are smoke tests, not industrial validation.

## Status

Version 0.1.0, research prototype. 5 tests pass. Telemetry is synthetic and the code never connects to real control systems.

## Real-data study: SKAB pump rig, alarm calibration (in progress)
`skab_study/` uses the Skoltech Anomaly Benchmark (a real water-circulation test rig, 8 sensors, 34 labelled fault
experiments plus one healthy run; read from GitHub at run time, not stored here). Question: should an alarm threshold
be set on a separate healthy run, or on the first minutes of the same run? Detectors: max z-score, Hotelling T²,
isolation forest, PCA residual. Kaggle (CPU, Internet on): `notebooks/skab_study_cpu.ipynb`.
