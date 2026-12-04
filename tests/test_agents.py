from plantguard_agentbench.orchestrator import PlantGuardOrchestrator
def test_bearing_fault_is_evidence_backed_and_gated():
    r=PlantGuardOrchestrator().run("pump",{"vibration":9.2,"temperature":82,"current":12.1})
    assert r["fault_assessment"]["fault"]=="bearing_wear"
    assert r["evidence"]["evidence_id"]=="SYN-M01"
    assert r["plan"]["requires_human_approval"] is True
    assert r["safety_audit"]["passed"]
def test_missing_sensor_data_requests_review():
    r=PlantGuardOrchestrator().run("fan",{"vibration":None,"temperature":88,"current":7.1})
    assert r["fault_assessment"]["fault"]=="insufficient_data"
    assert r["plan"]["proposed_action"]=="request_sensor_data_review"
def test_multiple_anomalies_escalate():
    r=PlantGuardOrchestrator().run("line",{"vibration":8.4,"temperature":86,"current":19.3})
    assert r["risk"]["risk_level"]=="critical"
    assert r["plan"]["proposed_action"]=="priority_human_inspection"
