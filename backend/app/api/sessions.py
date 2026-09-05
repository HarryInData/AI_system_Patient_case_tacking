from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.entities import Patient, KioskSession, ConsentRecord, CaseRecord
from app.schemas.clinical_schemas import SessionStartRequest, ConsentRequest
from app.agents.question_agent import question_agent

router = APIRouter(prefix="/sessions", tags=["Sessions"])

@router.post("/start")
def start_session(req: SessionStartRequest, db: Session = Depends(get_db)):
    # 1. Create or retrieve patient
    patient = Patient(
        full_name=req.full_name,
        age=req.age,
        gender=req.gender,
        phone=req.phone,
        abha_id=req.abha_id,
        preferred_language=req.language
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)

    # 2. Create Session
    session = KioskSession(
        patient_id=patient.id,
        language=req.language,
        stage="CHIEF_COMPLAINT",
        status="active",
        question_count=0,
        history_events=[],
        state_payload={}
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # 3. Create Draft Case Record
    case = CaseRecord(
        patient_id=patient.id,
        session_id=session.id,
        version=1,
        status="draft",
        payload={},
        missing_fields=["chief_complaint", "duration", "past_history", "medications", "allergies"],
        contradictions=[],
        red_flags=[]
    )
    db.add(case)
    db.commit()

    # Initial question
    first_q = question_agent.get_next_question("CHIEF_COMPLAINT", "", req.language)

    return {
        "session_id": session.id,
        "patient_id": patient.id,
        "language": session.language,
        "current_stage": session.stage,
        "first_question": first_q
    }

@router.post("/{session_id}/consent")
def record_consent(session_id: str, req: ConsentRequest, db: Session = Depends(get_db)):
    session = db.query(KioskSession).filter(KioskSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    consent = ConsentRecord(
        session_id=session.id,
        granted=req.granted,
        dpdp_compliant=True,
        language=session.language
    )
    db.add(consent)
    db.commit()

    return {"status": "consent_recorded", "granted": req.granted}

@router.get("/{session_id}")
def get_session_state(session_id: str, db: Session = Depends(get_db)):
    session = db.query(KioskSession).filter(KioskSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session.id,
        "patient": {
            "id": session.patient.id,
            "name": session.patient.full_name,
            "age": session.patient.age,
            "gender": session.patient.gender,
            "language": session.patient.preferred_language
        },
        "stage": session.stage,
        "status": session.status,
        "question_count": session.question_count,
        "state_payload": session.state_payload
    }
