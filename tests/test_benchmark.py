from plantguard_agentbench.benchmark import run_benchmark
def test_benchmark_is_deterministic():
    assert run_benchmark()==run_benchmark()
def test_benchmark_has_six_cases_and_audits_pass():
    r=run_benchmark()
    assert r["scenario_count"]==6
    assert r["audit_pass_rate"]==1.0
    assert 0<=r["fault_accuracy"]<=1
