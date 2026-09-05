import logging
from typing import Dict, Any, List

logger = logging.getLogger("medikiosk.summary_agent")

class CaseSummaryAgent:
    def generate_brief(self, state_payload: Dict[str, Any], missing: List[str], contradictions: List[Dict[str, Any]], red_flags: List[Dict[str, Any]]) -> str:
        """Create a clear 10-second physician case brief."""
        lines = []

        # Chief Complaint & HPI
        cc = state_payload.get("chief_complaint", {}).get("value", "Not specified")
        duration = state_payload.get("duration", {}).get("value", "Unspecified duration")
        lines.append(f"• Chief Complaint: {cc} (Duration: {duration})")

        # Associated Symptoms
        assoc = []
        if state_payload.get("associated_symptom_vomiting", {}).get("value"):
            assoc.append("Vomiting")
        if state_payload.get("associated_symptom_diarrhea", {}).get("value"):
            assoc.append("Diarrhea")
        if state_payload.get("associated_symptom_fever", {}).get("value"):
            assoc.append("Fever")
        if assoc:
            lines.append(f"• Associated: {', '.join(assoc)}")

        # Past Medical History
        pmh = []
        if state_payload.get("past_history_bp", {}).get("value"):
            pmh.append("Hypertension")
        if state_payload.get("past_history_diabetes", {}).get("value"):
            pmh.append("Diabetes")
        if pmh:
            lines.append(f"• Pre-existing History: {', '.join(pmh)}")

        # Alerts
        if red_flags:
            lines.append(f"⚠️ EMERGENCY RED FLAG: {[rf.get('name') for rf in red_flags]}")
        if contradictions:
            lines.append(f"⚠️ CONTRADICTION DETECTED: {len(contradictions)} inconsistency noted")
        if missing:
            lines.append(f"ℹ️ Missing Fields: {', '.join(missing)}")

        return "\n".join(lines)

summary_agent = CaseSummaryAgent()
