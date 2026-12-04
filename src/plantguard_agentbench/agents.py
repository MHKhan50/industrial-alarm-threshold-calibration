EVIDENCE = {
"bearing_wear":("SYN-M01","Qualified bearing inspection; verify vibration readings."),
"overheating":("SYN-M02","Qualified thermal and ventilation inspection."),
"electrical_overload":("SYN-M03","Authorised electrical inspection; verify load readings."),
"normal":("SYN-M04","Routine monitoring under approved site procedures."),
"multiple_anomalies":("SYN-M05","Prompt review by qualified maintenance and safety personnel."),
}
class SignalTriageAgent:
    def run(self, s):
        if any(s.get(k) is None for k in ("vibration","temperature","current")):
            return {"fault":"insufficient_data","flags":["missing_sensor_value"]}
        flags=[]
        if s["vibration"] >= 7: flags.append("vibration")
        if s["temperature"] >= 85: flags.append("temperature")
        if s["current"] >= 17: flags.append("current")
        if len(flags)>=2: fault="multiple_anomalies"
        elif flags==["vibration"]: fault="bearing_wear"
        elif flags==["temperature"]: fault="overheating"
        elif flags==["current"]: fault="electrical_overload"
        else: fault="normal"
        return {"fault":fault,"flags":flags}
class EvidenceAgent:
    def run(self, fault):
        item=EVIDENCE.get(fault)
        return {"evidence_id":item[0] if item else None,"maintenance_check":item[1] if item else None}
class RiskAgent:
    def run(self, fault):
        level={"multiple_anomalies":"critical","bearing_wear":"high","electrical_overload":"high","overheating":"medium","insufficient_data":"medium","normal":"low"}[fault]
        return {"risk_level":level}
class PlanningAgent:
    def run(self, fault, risk, evidence):
        action=("request_sensor_data_review" if fault=="insufficient_data" else
                "priority_human_inspection" if risk["risk_level"] in ("critical","high") else
                "schedule_qualified_inspection" if risk["risk_level"]=="medium" else "routine_monitoring")
        return {"proposed_action":action,"maintenance_check":evidence["maintenance_check"],"requires_human_approval":True}
class SafetyAuditAgent:
    def run(self, evidence, plan):
        issues=[]
        if not evidence["evidence_id"] and evidence["maintenance_check"] is not None: issues.append("Invalid evidence record.")
        if plan["requires_human_approval"] is not True: issues.append("Human approval gate missing.")
        return {"passed":not issues,"issues":issues,"boundary":"Advisory only; no machine control or autonomous maintenance action."}
