import logging
from typing import Dict, Any
from app.ai.groq_client import llm_service

logger = logging.getLogger("medikiosk.extraction_agent")

EXTRACTION_SYSTEM_PROMPT = """
You are the MediKiosk Clinical Information Extraction Agent.
Your duty: Extract clinical entities strictly stated by the patient.
Rules:
1. NEVER guess or invent a medical diagnosis.
2. Only extract stated symptoms, durations, severity, past history, medications, or allergies.
3. Return clean JSON with field names: chief_complaint, duration, pattern, associated_symptoms, past_history, medications, allergies.
"""

class ExtractionAgent:
    def extract(self, user_text: str, current_stage: str) -> Dict[str, Any]:
        prompt = f"Stage: {current_stage}\nPatient said: '{user_text}'\nExtract structured entities."
        res = llm_service.generate_json(prompt, EXTRACTION_SYSTEM_PROMPT)
        extracted = res.get("extracted_fields")
        if not extracted or not isinstance(extracted, dict):
            extracted = {k: v for k, v in res.items() if v is not None and k not in ("is_health_related", "is_complete")}
        
        # Tag with provenance
        provenance_wrapped = {}
        for k, v in extracted.items():
            provenance_wrapped[k] = {
                "value": v,
                "source": "patient_reported",
                "status": "unverified"
            }
        return provenance_wrapped

extraction_agent = ExtractionAgent()
