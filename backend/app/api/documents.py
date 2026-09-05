import os
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.config.settings import settings
from app.models.database import get_db
from app.models.entities import DocumentRecord, CaseRecord
from app.documents.ocr import document_processor

router = APIRouter(prefix="/documents", tags=["Documents & OCR"])

@router.post("/upload")
async def upload_document(
    session_id: str = Form(...),
    doc_type: str = Form("prescription"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(settings.UPLOAD_DIR, f"{session_id}_{file.filename}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Process Document with OCR
    ocr_result = document_processor.process_document(file_path, doc_type)

    doc_record = DocumentRecord(
        session_id=session_id,
        patient_id="PATIENT-SESSION",
        filename=file.filename,
        file_path=file_path,
        doc_type=ocr_result.get("doc_type", doc_type),
        extracted_text=ocr_result.get("extracted_text", ""),
        extracted_entities=ocr_result.get("extracted_entities", {})
    )
    db.add(doc_record)

    # Attach to case record timeline
    case = db.query(CaseRecord).filter(CaseRecord.session_id == session_id).first()
    if case:
        current_timeline = case.payload.get("document_timeline", [])
        current_timeline.append({
            "doc_id": doc_record.id,
            "filename": file.filename,
            "doc_type": doc_record.doc_type,
            "entities": doc_record.extracted_entities
        })
        case.payload["document_timeline"] = current_timeline

    db.commit()
    db.refresh(doc_record)

    return {
        "status": "uploaded_and_processed",
        "doc_id": doc_record.id,
        "doc_type": doc_record.doc_type,
        "extracted_entities": doc_record.extracted_entities
    }

@router.get("/{session_id}/list")
def list_documents(session_id: str, db: Session = Depends(get_db)):
    docs = db.query(DocumentRecord).filter(DocumentRecord.session_id == session_id).all()
    return [{
        "id": d.id,
        "filename": d.filename,
        "doc_type": d.doc_type,
        "extracted_entities": d.extracted_entities,
        "created_at": d.created_at
    } for d in docs]
