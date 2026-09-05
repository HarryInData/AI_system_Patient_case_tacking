import logging
from typing import Dict, Any, Tuple
from app.agents.safety_agent import safety_agent
from app.agents.extraction_agent import extraction_agent
from app.agents.validation_agent import validation_agent
from app.agents.question_agent import question_agent
from app.agents.summary_agent import summary_agent

logger = logging.getLogger("medikiosk.orchestrator")

from app.ai.groq_client import llm_service

STAGES_ORDER = [
    "CHIEF_COMPLAINT",
    "HPI",
    "PAST_HISTORY",
    "MEDICATIONS",
    "ALLERGIES",
    "AYUSH",
    "COMPLETE"
]

class IntakeOrchestrator:
    def process_turn(
        self,
        current_stage: str,
        patient_text: str,
        state_payload: Dict[str, Any],
        history_events: list,
        language: str = "hi",
        is_ayush: bool = False
    ) -> Dict[str, Any]:
        """Orchestrate one turn of the clinical intake dialogue using Groq dynamic reasoning."""
        
        # 1. Safety & Red Flag check
        red_flags = safety_agent.evaluate(patient_text)
        if red_flags:
            return {
                "action": "red_flag_alert",
                "red_flags": red_flags,
                "current_stage": current_stage,
                "next_question": None
            }

        # 2. Add patient turn to conversation events
        history_events.append({
            "speaker": "patient",
            "stage": current_stage,
            "text": patient_text
        })

        # 3. Dynamic Groq LLM Clinical Reasoning & Health Query Check
        dynamic_res = llm_service.generate_dynamic_followup(
            conversation_history=history_events,
            current_complaint=patient_text,
            current_stage=current_stage,
            question_count=len(history_events),
            language=language
        )

        # Health Relevance Guardrail: If patient query is off-topic/non-health, politely redirect
        if dynamic_res.get("is_health_related") is False:
            return {
                "action": "ask_question",
                "current_stage": current_stage,
                "next_question": {
                    "hi": dynamic_res.get("hi", "नमस्ते! कृपया अपनी बीमारी, दर्द या किसी शारीरिक तकलीफ़ के बारे में बताइए ताकि डॉक्टर आपकी सही जाँच कर सकें।"),
                    "en": dynamic_res.get("en", "Hello! Please describe your health symptoms or medical concerns so the doctor can assist you."),
                    "options": dynamic_res.get("options", ["पेट में दर्द / Stomach ache", "तेज़ बुखार / Fever", "सिरदर्द / Headache", "खाँसी-जुकाम / Cough"]),
                    "field_target": "chief_complaint",
                    "is_health_related": False
                },
                "extracted_fields": state_payload,
                "missing_fields": [],
                "contradictions": [],
                "red_flags": []
            }

        # 4. Extract clinical entities
        extracted = extraction_agent.extract(patient_text, current_stage)
        state_payload.update(extracted)

        # Ensure chief_complaint is captured for initial stage
        if current_stage == "CHIEF_COMPLAINT" and "chief_complaint" not in state_payload:
            state_payload["chief_complaint"] = {
                "value": patient_text,
                "source": "patient_reported",
                "status": "unverified"
            }

        if dynamic_res.get("extracted_summary"):
            state_payload["last_symptom_summary"] = {
                "value": dynamic_res["extracted_summary"],
                "source": "ai_groq_extracted"
            }

        # 5. Validation (Completeness & Contradictions)
        missing_fields, contradictions = validation_agent.audit(state_payload, history_events)

        # 6. Check if intake is complete
        is_complete = dynamic_res.get("is_complete", False) or len(history_events) >= 5

        if is_complete:
            brief = summary_agent.generate_brief(state_payload, missing_fields, contradictions, red_flags)
            return {
                "action": "interview_complete",
                "current_stage": "COMPLETE",
                "next_question": None,
                "extracted_fields": state_payload,
                "missing_fields": missing_fields,
                "contradictions": contradictions,
                "red_flags": red_flags,
                "summary_brief": brief
            }

        # 7. State Machine Transition
        next_stage_idx = 0
        try:
            cur_idx = STAGES_ORDER.index(current_stage)
            next_stage_idx = cur_idx + 1
        except ValueError:
            next_stage_idx = 1

        if next_stage_idx < len(STAGES_ORDER):
            next_stage = STAGES_ORDER[next_stage_idx]
            if next_stage == "AYUSH" and not is_ayush:
                next_stage = "PAST_HISTORY" if cur_idx < 2 else "COMPLETE"
        else:
            next_stage = "COMPLETE"

        # 8. Use dynamic Groq question if provided, fallback to RAG templates
        if dynamic_res.get("hi") and dynamic_res.get("en"):
            next_q = {
                "hi": dynamic_res["hi"],
                "en": dynamic_res["en"],
                "field_target": next_stage.lower(),
                "options": dynamic_res.get("options", []),
                "input_type": "choice_or_voice",
                "is_health_related": True
            }
        else:
            cc_val = state_payload.get("chief_complaint", {}).get("value", "")
            next_q = question_agent.get_next_question(next_stage, cc_val, language)

        return {
            "action": "ask_question",
            "current_stage": next_stage,
            "next_question": next_q,
            "extracted_fields": state_payload,
            "missing_fields": missing_fields,
            "contradictions": contradictions,
            "red_flags": red_flags
        }

orchestrator = IntakeOrchestrator()
