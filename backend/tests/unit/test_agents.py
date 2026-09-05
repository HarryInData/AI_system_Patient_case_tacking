import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from app.rag.retrieval import knowledge_retriever
from app.agents.safety_agent import safety_agent
from app.agents.validation_agent import validation_agent
from app.agents.extraction_agent import extraction_agent
from app.agents.question_agent import question_agent
from app.agents.orchestrator import orchestrator

def test_safety_agent_red_flags():
    flags = safety_agent.evaluate("Seene me dard ho raha hai")
    assert len(flags) > 0, f"Expected red flag, got: {flags}"
    assert flags[0]["id"] == "RF-01"

def test_validation_agent_contradiction():
    events = [
        {"text": "Mujhe bukhar nahi hai"},
        {"text": "Kal raat 101 bukhar tha"}
    ]
    missing, contradictions = validation_agent.audit({}, events)
    assert len(contradictions) > 0
    assert contradictions[0]["field"] == "fever"

def test_extraction_agent():
    extracted = extraction_agent.extract("Pet me dard hai 10 din se", "CHIEF_COMPLAINT")
    assert "chief_complaint" in extracted
    assert extracted["chief_complaint"]["source"] == "patient_reported"

def test_question_agent_rag():
    q = question_agent.get_next_question("CHIEF_COMPLAINT", "", "hi")
    assert "hi" in q
    assert len(q["options"]) > 0

def test_orchestrator_turn():
    res = orchestrator.process_turn(
        current_stage="CHIEF_COMPLAINT",
        patient_text="Mere pet me dard hai",
        state_payload={},
        history_events=[],
        language="hi"
    )
    assert res["action"] == "ask_question"
    assert res["current_stage"] == "HPI"
    assert "chief_complaint" in res["extracted_fields"]

if __name__ == "__main__":
    test_safety_agent_red_flags()
    test_validation_agent_contradiction()
    test_extraction_agent()
    test_question_agent_rag()
    test_orchestrator_turn()
    print("ALL AGENT TESTS PASSED SUCCESSFULLY!")
