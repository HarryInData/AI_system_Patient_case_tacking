# MediKiosk — Product Requirements Document (PRD)

## 1. Objective
Provide a patient-facing multilingual kiosk platform for Indian OPDs & AYUSH hospitals to capture structured clinical history, digitize existing medical papers, perform automated gap/contradiction audits, and present a verified 10-second case summary to the doctor before consultation.

## 2. Core Users
* **Patient / Caregiver:** Interacts with touch + voice kiosk in Hindi/English.
* **Doctor / AYUSH Practitioner:** Reviews, edits, and finalizes structured clinical summaries in the consultation room.
* **Triage Staff:** Receives instant emergency alerts when red flags are elicited.
* **Hospital Admin:** Monitors throughput and compliance.

## 3. Scope & Priorities
* **P0 (Core MVP):**
  - Hindi & English language support.
  - Step-by-step guided interview (Chief Complaint, HPI, Meds, Allergies, Family, Lifestyle).
  - RAG-driven approved question selection.
  - Pydantic-validated entity extraction (No unstated diagnoses).
  - Completeness & Contradiction detection.
  - Provenance tagging (`patient_reported`, `document_ocr`, `practitioner_confirmed`).
  - Doctor Dashboard with 1-click edit & versioned append-only signing.
* **P1 (Advanced Input):**
  - Web Speech voice I/O + audio prompts.
  - Medical document upload & OCR extraction.
  - AYUSH Dashavidha Pariksha module.
* **P2 (Ecosystem):**
  - ABDM ABHA ID & FHIR resource export adapters.
