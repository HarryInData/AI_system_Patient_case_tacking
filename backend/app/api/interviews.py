from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.entities import KioskSession, CaseRecord
from app.schemas.clinical_schemas import PatientMessageRequest
from app.agents.orchestrator import orchestrator

router = APIRouter(prefix="/interviews", tags=["Interviews"])

@router.post("/{session_id}/message")
def process_message(session_id: str, req: PatientMessageRequest, db: Session = Depends(get_db)):
    session = db.query(KioskSession).filter(KioskSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    case = db.query(CaseRecord).filter(CaseRecord.session_id == session_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case record not found")

    # Call orchestrator
    result = orchestrator.process_turn(
        current_stage=session.stage,
        patient_text=req.text,
        state_payload=session.state_payload or {},
        history_events=session.history_events or [],
        language=session.language,
        is_ayush=False
    )

    # Update session
    session.stage = result.get("current_stage", session.stage)
    session.question_count += 1
    session.state_payload = result.get("extracted_fields", session.state_payload)

    # Update case record
    case.payload = session.state_payload
    case.missing_fields = result.get("missing_fields", [])
    case.contradictions = result.get("contradictions", [])
    if result.get("red_flags"):
        case.is_red_flag = True
        case.triage_priority = "EMERGENCY"
        case.red_flags = result.get("red_flags", [])

    if result.get("action") == "interview_complete":
        session.status = "completed"
        case.doctor_notes = result.get("summary_brief", "")

    db.commit()

    return result
