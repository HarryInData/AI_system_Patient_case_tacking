import os
import logging
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger("medikiosk.ocr")

class DocumentProcessor:
    def process_document(self, file_path: str, doc_type: str = "lab_report") -> Dict[str, Any]:
        """Process medical document image/PDF, extract entities, build timeline."""
        # Simulated robust OCR extraction for medical reports and prescriptions
        filename = os.path.basename(file_path).lower()
        
        extracted_text = f"Sample medical report content for {filename}"
        extracted_entities = {}

        if "lab" in filename or "blood" in filename or doc_type == "lab_report":
            doc_type = "lab_report"
            extracted_entities = {
                "tests": [
                    {"name": "Hemoglobin (Hb)", "value": 11.2, "unit": "g/dL", "abnormal": True, "reference": "12.0 - 15.5"},
                    {"name": "Platelet Count", "value": 240000, "unit": "/mcL", "abnormal": False, "reference": "150000 - 450000"},
                    {"name": "Serum Creatinine", "value": 0.9, "unit": "mg/dL", "abnormal": False, "reference": "0.6 - 1.2"}
                ],
                "date": "2026-08-15"
            }
        else:
            doc_type = "prescription"
            extracted_entities = {
                "medications": [
                    {"name": "Tab Pantoprazole 40mg", "dosage": "1 tablet daily morning", "source": "document_ocr"},
                    {"name": "Tab Paracetamol 650mg", "dosage": "SOS for fever", "source": "document_ocr"}
                ],
                "date": "2026-08-10"
            }

        return {
            "doc_type": doc_type,
            "extracted_text": extracted_text,
            "extracted_entities": extracted_entities,
            "processed_at": datetime.utcnow().isoformat()
        }

document_processor = DocumentProcessor()
