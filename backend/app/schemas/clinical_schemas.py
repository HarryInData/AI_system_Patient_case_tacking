from typing import Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field

class ProvenanceField(BaseModel):
    value: Any
    source: str = "patient_reported"  # patient_reported, document_ocr, practitioner_confirmed, ai_inferred
    status: str = "unverified"        # unverified, recorded, flagged, confirmed
    confidence: float = 1.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class CasePayload(BaseModel):
    chief_complaint: list[dict[str, Any]] = Field(default_factory=list)
    hpi: dict[str, Any] = Field(default_factory=dict)
    past_medical_history: list[str] = Field(default_factory=list)
    medications: list[dict[str, Any]] = Field(default_factory=list)
    allergies: list[str] = Field(default_factory=list)
    family_history: dict[str, Any] = Field(default_factory=dict)
    personal_history: dict[str, Any] = Field(default_factory=dict)
    review_of_systems: dict[str, Any] = Field(default_factory=dict)
    ayush_pariksha: dict[str, Any] = Field(default_factory=dict)
    document_timeline: list[dict[str, Any]] = Field(default_factory=list)
    summary_brief: str = ""

class NextQuestion(BaseModel):
    hi: str
    en: str
    field_target: str
    options: list[str] = Field(default_factory=list)
    input_type: str = "choice_or_voice" # choice_or_voice, free_text, number

class SessionStartRequest(BaseModel):
    full_name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    abha_id: Optional[str] = None
    language: str = "hi"
    is_ayush_opd: bool = False

class ConsentRequest(BaseModel):
    granted: bool = True

class PatientMessageRequest(BaseModel):
    text: str
    input_modality: str = "touch" # touch, voice, text

class InterviewStepResponse(BaseModel):
    action: str # ask_question, red_flag_alert, interview_complete
    next_question: Optional[NextQuestion] = None
    extracted_fields: dict[str, Any] = Field(default_factory=dict)
    missing_fields: list[str] = Field(default_factory=list)
    contradictions: list[dict[str, Any]] = Field(default_factory=list)
    red_flags: list[dict[str, Any]] = Field(default_factory=list)
    current_stage: str
    question_count: int

class DoctorCasePatchRequest(BaseModel):
    payload_updates: Optional[dict[str, Any]] = None
    doctor_notes: Optional[str] = None

class DoctorConfirmRequest(BaseModel):
    practitioner_id: str
    practitioner_name: str
    final_notes: Optional[str] = None
