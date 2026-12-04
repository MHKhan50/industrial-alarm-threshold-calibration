# Research protocol

## Question
Does a decomposed agent workflow improve traceability, uncertainty handling, and safety-gated fault triage over simpler baselines?

## Dataset
Six synthetic telemetry scenarios and five fictional maintenance evidence records. No real industrial data is included.

## Planned comparisons
Threshold-only classifier; classical ML; retrieval-augmented single-agent workflow; full multi-agent workflow; agent ablations.

## Metrics
Fault macro-F1, critical-fault recall, false-negative rate, evidence coverage, abstention, calibration, audit violation rate, latency, and inference cost.

## Validation
Freeze scenario seeds and labels; separate development and held-out sets; repeat across seeds; report confidence intervals and paired comparisons. Obtain qualified industrial-maintenance and safety review before making domain claims.

## Limitations
This is a software smoke benchmark, not evidence of industrial performance. Outputs are advisory, require human approval, and must never be connected to machine-control systems.
