import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Boolean, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.models.database import Base

class Patient(Base):
    __tablename__ = "patients"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    abha_id = Column(String(50), nullable=True, index=True)
    hospital_reg_no = Column(String(50), nullable=True, index=True)
    full_name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=True)
    gender = Column(String(20), nullable=True)
    phone = Column(String(20), nullable=True)
    preferred_language = Column(String(10), default="hi")
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("KioskSession", back_populates="patient")
    cases = relationship("CaseRecord", back_populates="patient")

class KioskSession(Base):
    __tablename__ = "kiosk_sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id = Column(String(36), ForeignKey("patients.id"), nullable=False)
    language = Column(String(10), default="hi")
    stage = Column(String(50), default="INIT")  # INIT, CONSENT, CHIEF_COMPLAINT, HPI, PAST_HISTORY, MEDS, ALLERGY, AYUSH, DOCS, COMPLETE
    status = Column(String(30), default="active") # active, completed, escalated
    question_count = Column(Integer, default=0)
    history_events = Column(JSON, default=list) # [{speaker: patient/kiosk, text: ..., timestamp: ...}]
    state_payload = Column(JSON, default=dict)  # extracted fields snapshot
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    patient = relationship("Patient", back_populates="sessions")
    consent = relationship("ConsentRecord", back_populates="session", uselist=False)
    case_record = relationship("CaseRecord", back_populates="session", uselist=False)

class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("kiosk_sessions.id"), nullable=False)
    granted = Column(Boolean, default=True)
    purpose = Column(String(100), default="clinical_intake_and_doctor_summary")
    dpdp_compliant = Column(Boolean, default=True)
    language = Column(String(10), default="hi")
    timestamp = Column(DateTime, default=datetime.utcnow)

    session = relationship("KioskSession", back_populates="consent")

class CaseRecord(Base):
    __tablename__ = "case_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id = Column(String(36), ForeignKey("patients.id"), nullable=False)
    session_id = Column(String(36), ForeignKey("kiosk_sessions.id"), nullable=False)
    version = Column(Integer, default=1)
    status = Column(String(30), default="draft")  # draft, confirmed, escalated
    is_red_flag = Column(Boolean, default=False)
    triage_priority = Column(String(20), default="ROUTINE") # ROUTINE, URGENT, EMERGENCY
    
    payload = Column(JSON, default=dict) # full canonical structured clinical record
    missing_fields = Column(JSON, default=list)
    contradictions = Column(JSON, default=list)
    red_flags = Column(JSON, default=list)
    doctor_notes = Column(Text, nullable=True)
    confirmed_by = Column(String(100), nullable=True)
    confirmed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="cases")
    session = relationship("KioskSession", back_populates="case_record")

class DocumentRecord(Base):
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), nullable=False)
    patient_id = Column(String(36), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    doc_type = Column(String(50), default="prescription") # prescription, lab_report, discharge_summary
    extracted_text = Column(Text, nullable=True)
    extracted_entities = Column(JSON, default=dict) # metrics, medications, dates
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    action = Column(String(50), nullable=False)
    actor_id = Column(String(100), nullable=False)
    actor_role = Column(String(30), nullable=False) # patient, doctor, triage, system
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(36), nullable=False)
    details = Column(JSON, default=dict)
    timestamp = Column(DateTime, default=datetime.utcnow)
