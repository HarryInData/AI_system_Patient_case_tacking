import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.models.database import SessionLocal, Base, engine
from app.models.entities import Patient, KioskSession, CaseRecord, ConsentRecord

def create_demo_data():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Create Sample Patient (Abdominal Pain & Contradiction)
    patient = Patient(
        full_name="Ramesh Sharma",
        age=52,
        gender="Male",
        phone="9876543210",
        abha_id="91-2345-6789-0123",
        preferred_language="hi"
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)

    # Create Session
    session = KioskSession(
        patient_id=patient.id,
        language="hi",
        stage="COMPLETE",
        status="completed",
        question_count=6,
        history_events=[
            {"speaker": "patient", "text": "Mere pet me 10 din se dard ho raha hai."},
            {"speaker": "patient", "text": "Khane ke baad jalan aur dard badh jata hai."},
            {"speaker": "patient", "text": "Pehle bukhar nahi tha."},
            {"speaker": "patient", "text": "Kal raat 101 bukhar tha."}
        ],
        state_payload={
            "chief_complaint": {"value": "Abdominal pain", "source": "patient_reported", "status": "unverified"},
            "duration": {"value": "10 days", "source": "patient_reported", "status": "unverified"},
            "associated_symptom_fever": {"value": True, "source": "patient_reported", "status": "flagged"},
            "past_history_bp": {"value": True, "source": "patient_reported", "status": "unverified"}
        }
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Consent
    consent = ConsentRecord(
        session_id=session.id,
        granted=True,
        dpdp_compliant=True,
        language="hi"
    )
    db.add(consent)

    # Case Record with Contradiction Flag
    case = CaseRecord(
        patient_id=patient.id,
        session_id=session.id,
        version=1,
        status="draft",
        is_red_flag=False,
        triage_priority="ROUTINE",
        payload={
            "chief_complaint": {"value": "Abdominal pain", "source": "patient_reported"},
            "duration": {"value": "10 days", "source": "patient_reported"},
            "past_medical_history": ["Hypertension"],
            "medications": [{"name": "Tab Pantoprazole 40mg", "source": "document_ocr"}],
            "document_timeline": [
                {
                    "date": "2026-08-20",
                    "doc_type": "lab_report",
                    "entities": {"tests": [{"name": "Hemoglobin", "value": 11.2, "unit": "g/dL", "abnormal": True}]}
                }
            ]
        },
        missing_fields=["allergies", "surgical_history"],
        contradictions=[
            {
                "field": "fever",
                "issue": "Contradictory statement: Patient stated 'no fever' earlier, but later reported '101 fever last night'."
            }
        ],
        red_flags=[],
        doctor_notes="• Chief Complaint: Abdominal pain (Duration: 10 days)\n• Associated: Fever (Contradictory claim)\n• Pre-existing History: Hypertension\n[!] CONTRADICTION DETECTED: 1 inconsistency noted\n[i] Missing Fields: allergies, surgical_history"
    )
    db.add(case)
    db.commit()

    print(f"[OK] Created Demo Patient: {patient.full_name} (ID: {patient.id})")
    print(f"[OK] Created Demo Case: {case.id} (Status: {case.status})")
    db.close()

if __name__ == "__main__":
    create_demo_data()
