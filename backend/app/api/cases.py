from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.models.entities import CaseRecord, Patient, AuditLog
from app.schemas.clinical_schemas import DoctorCasePatchRequest, DoctorConfirmRequest

router = APIRouter(prefix="/cases", tags=["Doctor Cases"])

@router.get("")
def list_cases(status: str = None, db: Session = Depends(get_db)):
    query = db.query(CaseRecord)
    if status:
        query = query.filter(CaseRecord.status == status)
    cases = query.order_by(CaseRecord.created_at.desc()).all()
    
    result = []
    for c in cases:
        result.append({
            "id": c.id,
            "patient_name": c.patient.full_name if c.patient else "Unknown",
            "age": c.patient.age if c.patient else None,
            "gender": c.patient.gender if c.patient else None,
            "version": c.version,
            "status": c.status,
            "is_red_flag": c.is_red_flag,
            "triage_priority": c.triage_priority,
            "chief_complaint": c.payload.get("chief_complaint", {}).get("value", "N/A"),
            "created_at": c.created_at
        })
    return result

@router.get("/{case_id}")
def get_case(case_id: str, db: Session = Depends(get_db)):
    case = db.query(CaseRecord).filter(CaseRecord.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    return {
        "id": case.id,
        "patient": {
            "id": case.patient.id,
            "name": case.patient.full_name,
            "age": case.patient.age,
            "gender": case.patient.gender,
            "phone": case.patient.phone,
            "language": case.patient.preferred_language
        },
        "version": case.version,
        "status": case.status,
        "is_red_flag": case.is_red_flag,
        "triage_priority": case.triage_priority,
        "payload": case.payload,
        "missing_fields": case.missing_fields,
        "contradictions": case.contradictions,
        "red_flags": case.red_flags,
        "doctor_notes": case.doctor_notes,
        "confirmed_by": case.confirmed_by,
        "confirmed_at": case.confirmed_at,
        "created_at": case.created_at
    }

@router.patch("/{case_id}")
def update_case(case_id: str, req: DoctorCasePatchRequest, db: Session = Depends(get_db)):
    case = db.query(CaseRecord).filter(CaseRecord.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if req.payload_updates:
        # Mark updated fields as practitioner_confirmed
        for k, v in req.payload_updates.items():
            case.payload[k] = {
                "value": v,
                "source": "practitioner_confirmed",
                "status": "confirmed"
            }

    if req.doctor_notes is not None:
        case.doctor_notes = req.doctor_notes

    db.commit()
    return {"status": "updated", "case_id": case.id}

@router.post("/{case_id}/confirm")
def confirm_case(case_id: str, req: DoctorConfirmRequest, db: Session = Depends(get_db)):
    case = db.query(CaseRecord).filter(CaseRecord.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # Increment version (append-only principle)
    case.version += 1
    case.status = "confirmed"
    case.confirmed_by = f"{req.practitioner_name} ({req.practitioner_id})"
    case.confirmed_at = datetime.utcnow()
    if req.final_notes:
        case.doctor_notes = f"{case.doctor_notes or ''}\n\n[Doctor Final Observation]: {req.final_notes}".strip()

    # Log audit event
    audit = AuditLog(
        action="DOCTOR_CONFIRM_CASE",
        actor_id=req.practitioner_id,
        actor_role="doctor",
        entity_type="CaseRecord",
        entity_id=case.id,
        details={"version": case.version, "practitioner": req.practitioner_name}
    )
    db.add(audit)
    db.commit()

    return {
        "status": "confirmed",
        "case_id": case.id,
        "version": case.version,
        "confirmed_by": case.confirmed_by
    }
