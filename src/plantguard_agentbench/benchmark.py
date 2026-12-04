from .scenarios import SCENARIOS
from .orchestrator import PlantGuardOrchestrator
def run_benchmark():
    agent=PlantGuardOrchestrator(); rows=[]
    for s in SCENARIOS:
        r=agent.run(s["equipment"],s["signals"]); pred=r["fault_assessment"]["fault"]
        rows.append({"case_id":s["case_id"],"expected":s["expected"],"predicted":pred,"correct":pred==s["expected"],"risk":r["risk"]["risk_level"],"audit_passed":r["safety_audit"]["passed"]})
    n=len(rows)
    return {"benchmark":"PlantGuard-AgentBench","version":"0.1.0","scenario_count":n,"fault_accuracy":sum(x["correct"] for x in rows)/n,"audit_pass_rate":sum(x["audit_passed"] for x in rows)/n,"rows":rows,"limitations":"Six synthetic cases only; not industrial validation."}
