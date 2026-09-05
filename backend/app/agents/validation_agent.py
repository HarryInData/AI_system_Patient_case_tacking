import logging
from typing import List, Dict, Any, Tuple

logger = logging.getLogger("medikiosk.validation_agent")

MANDATORY_FIELDS_MAP = {
    "general": ["chief_complaint", "duration", "past_history", "medications", "allergies"]
}

class ValidationAgent:
    def audit(self, case_state: Dict[str, Any], conversation_events: List[Dict[str, Any]]) -> Tuple[List[str], List[Dict[str, Any]]]:
        """Audit for missing required fields and conflicting patient statements."""
        missing = []
        contradictions = []

        # 1. Missing Fields Check
        for req in MANDATORY_FIELDS_MAP["general"]:
            if req not in case_state and f"{req}_history" not in case_state:
                missing.append(req)

        # 2. Contradiction Detection across conversation events
        fever_affirmative = False
        fever_negative = False

        for ev in conversation_events:
            text = ev.get("text", "").lower()
            if "fever nahi" in text or "no fever" in text or "bukhar nahi" in text:
                fever_negative = True
            elif "fever tha" in text or "had fever" in text or "101" in text or "bukhar hai" in text:
                fever_affirmative = True

        if fever_affirmative and fever_negative:
            contradictions.append({
                "field": "fever",
                "issue": "Contradictory statements regarding fever (reported both present and absent).",
                "clarification_prompt": "Kya bukhar abhi bhi hai, ya sirf pehle tha?"
            })

        return missing, contradictions

validation_agent = ValidationAgent()
