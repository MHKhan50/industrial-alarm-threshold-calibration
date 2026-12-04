from .agents import SignalTriageAgent,EvidenceAgent,RiskAgent,PlanningAgent,SafetyAuditAgent
class PlantGuardOrchestrator:
    def __init__(self):
        self.triage=SignalTriageAgent(); self.evidence=EvidenceAgent(); self.risk=RiskAgent()
        self.planning=PlanningAgent(); self.audit=SafetyAuditAgent()
    def run(self,equipment,signals):
        triage=self.triage.run(signals); evidence=self.evidence.run(triage["fault"])
        risk=self.risk.run(triage["fault"]); plan=self.planning.run(triage["fault"],risk,evidence)
        audit=self.audit.run(evidence,plan)
        return {"equipment":equipment,"fault_assessment":triage,"evidence":evidence,"risk":risk,"plan":plan,"safety_audit":audit}
