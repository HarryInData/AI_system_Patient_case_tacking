# MediKiosk: AI Clinical History Taking Platform for Indian OPDs & AYUSH
## Master Technical Specification & Implementation Guide

---

## 1. Executive Summary & Problem Context
* **Setting:** Indian Public & Tertiary Hospital Outpatient Departments (OPDs) handling 4,000–10,000 patients/day with average doctor consultation times of 2–5 minutes (BMJ Open 2017).
* **AYUSH Specifics:** Ayurvedic clinical intake requires comprehensive Dashavidha/Ashtavidha Pariksha (Prakriti, Vikriti, Agni, Koshtha, Ahara-Vihara, etc.), which is infeasible within 2-minute OPD slots.
* **First-Mile Bottleneck:** Lack of point-of-entry digitization for physical records (handwritten scripts, lab tests) and structured clinical intake before entering the doctor's cabin.
* **Core Philosophy:** **AI collects, transcribes, structures, and detects gaps; it NEVER autonomously diagnoses.** The doctor remains the final verification and signing authority.

---

## 2. Product Requirements Document (PRD)

### 2.1 User Personas & Roles
1. **Patient (Kiosk User):** Rural/urban, elderly, low-literacy to tech-savvy. Requires large tactile buttons, audio prompts (Hindi/English/Regional), speech-to-text, and simple document scanning.
2. **Doctor / Practitioner:** Needs a 10-second structured brief (Chief complaint, HPI, Past/Drug/Allergy history, AYUSH factors, red-flags, missing info) with 1-click edit/confirmation before creating the digital prescription.
3. **Triage Nurse:** Receives instant priority alerts for emergency "Red Flag" symptoms (chest pain, severe dyspnea, acute neurological deficit).
4. **Hospital Admin:** Monitors kiosk throughput, latency, RAG usage audit logs, and compliance logs.

### 2.2 Functional Requirements Matrix
| Priority | Feature | Description |
|---|---|---|
| **P0** | Bilingual Patient Kiosk | Hindi & English dual voice + touch UI with step-by-step audio guidance. |
| **P0** | Adaptive AI Clinical Interview | Dynamic branching based on chief complaint using standardized clinical ontologies (e.g., SOCRATES). |
| **P0** | RAG-Guided Questioning | Constrained question templates retrieved from auditable medical/AYUSH knowledge bases. |
| **P0** | Structured Entity Extraction | Mapping conversational text to canonical medical JSON (no hallucinated diagnoses). |
| **P0** | Completeness & Contradiction Agent | Detects missing critical fields and conflicting patient statements with clarification prompts. |
| **P0** | Provenance & Source Labeling | Tagging every data point (`patient_reported`, `document_ocr`, `practitioner_confirmed`). |
| **P0** | Doctor Dashboard & Versioned Confirm | View AI Case Brief, edit fields, resolve contradictions, and save append-only confirmed record. |
| **P1** | Multilingual Voice I/O | Web Speech API / Bhashini / Whisper STT + browser TTS audio playback. |
| **P1** | Document OCR & Timeline | Upload/scan lab reports & prescriptions; extract metrics and sort chronologically. |
| **P1** | AYUSH Dashavidha Module | Dedicated mode for Prakriti/Vikriti/Ahara-Vihara clinical intake. |
| **P2** | ABDM / FHIR Interoperability | Mock / API-ready export for ABHA Health Information Exchange. |

---

## 3. End-to-End User Flows

### 3.1 Patient Kiosk Journey
```mermaid
graph TD
    A[Start Kiosk] --> B[Select Language: Hindi / English]
    B --> C[Identification: ABHA ID / Hospital Reg / Walk-in]
    C --> D[Audio-Guided Consent DPDP Act 2023]
    D --> E[Chief Complaint Input: Voice / Touch]
    E --> F{Red Flag Check}
    F -- Yes Emergency --> G[Trigger Priority Nurse Triage Alert]
    F -- Normal --> H[Adaptive HPI & Systems Review]
    H --> I[AYUSH Pariksha Module Optional]
    I --> J[Upload/Scan Prior Medical Documents]
    J --> K[Completeness & Contradiction Check]
    K --> L[Patient Final Review & Audio Confirmation]
    L --> M[Push Structured Case to HIS / Queue]
```

### 3.2 Doctor Dashboard Journey
```mermaid
graph TD
    A[Doctor Opens Patient Queue] --> B[Select Patient Token]
    B --> C[View AI Case Brief: CC, HPI, Meds, Labs, Timeline]
    C --> D[Inspect Flags: Missing Info & Contradictions]
    D --> E[Examine Patient & Edit/Annotate Fields]
    E --> F[Click 'Confirm & Sign Case']
    F --> G[Save Immutable Append-Only Version 2+ Record]
    G --> H[Export to HIS / FHIR / ABDM]
```

---

## 4. System Architecture & Logical Agents

```
                        ┌──────────────────────────────┐
                        │      PATIENT KIOSK (UI)      │
                        │   Touchscreen + Voice (STT)  │
                        └──────────────┬───────────────┘
                                       │
                                       ▼
                        ┌──────────────────────────────┐
                        │    FASTAPI BACKEND CORE      │
                        │    /session /interview /case │
                        └──────────────┬───────────────┘
                                       │
                             [ Intake Orchestrator ]
                                       │
         ┌──────────────────┬──────────┴──────────┬──────────────────┐
         ▼                  ▼                     ▼                  ▼
  [Context Agent]   [Extraction Agent]   [Validation Agent]   [Safety / Red Flags]
         │                  │                     │                  │
    (RAG Corpus)            │             (Completeness &     (Deterministic Rules)
         │                  │              Contradiction)            │
         └──────────┬───────┴─────────────────────┘                  │
                    ▼                                                │
         [ LLM Structured Output ]                                   │
                    │                                                │
                    ▼                                                │
            [ Structured Case ] ◄────────────────────────────────────┘
                    │
         ┌──────────┴──────────┐
         ▼                     ▼
  [Document AI & OCR]   [Summary Agent]
  (Timeline Extraction)        │
         │                     ▼
         └──────────────► [ Doctor Dashboard ]
                               │
                        (Review / Edit / Sign)
                               │
                               ▼
                    [ PostgreSQL + pgvector ]
                    (Append-Only Versioned Records)
```

### The 6 Logical AI Agents
1. **Intake Orchestrator:** Manages session state machine, current stage (CC, HPI, Meds, Allergies, AYUSH), and question budget (max 8–12 questions).
2. **Context & Question Agent (RAG):** Retrieves approved questionnaire templates from `knowledge/` based on symptom category and constructs next target question.
3. **Information Extraction Agent:** Converts raw conversational answers into strict JSON schemas with provenance tags.
4. **Validation Agent (Completeness & Contradiction):** Asserts required fields against symptom schema and flags conflicting temporal/severity claims.
5. **Document AI Agent:** Parses uploaded prescription/lab images, normalizes dates, extracts lab values and builds patient medical timeline.
6. **Case Summary Agent:** Synthesizes extracted interview and document timeline into a 10-second physician brief.

---

## 5. Canonical Data Models & Schemas

### 5.1 Provenance-Wrapped Field Structure
Every clinical field MUST record its origin and status:
```json
{
  "field_name": "hypertension",
  "value": true,
  "source": "patient_reported | document_ocr | practitioner_confirmed",
  "status": "unverified | verified | flagged",
  "confidence": 0.95,
  "timestamp": "2026-09-04T12:00:00Z"
}
```

### 5.2 Central Case Record Schema (`case_records`)
```json
{
  "case_id": "CASE-9021",
  "patient_id": "P-101",
  "session_id": "SESS-443",
  "language": "hi",
  "version": 1,
  "status": "draft | confirmed | escalated",
  "chief_complaint": [
    { "complaint": "Abdominal Pain", "duration": "10 days", "source": "patient_reported" }
  ],
  "hpi": {
    "onset": "gradual",
    "pattern": "intermittent",
    "aggravating_factors": ["after oily meals"],
    "relieving_factors": ["antacids"],
    "associated_symptoms": ["nausea", "bloating"]
  },
  "past_medical_history": [],
  "medications": [
    { "name": "Pantoprazole", "dosage": "40mg", "source": "document_ocr" }
  ],
  "allergies": [],
  "ayush_pariksha": {
    "prakriti": "Pitta-Kapha",
    "agni": "Manda",
    "koshtha": "Krura",
    "ahara_vihara": "Irregular meal timings, spicy diet"
  },
  "documents": [
    {
      "id": "DOC-1",
      "type": "lab_report",
      "date": "2026-08-20",
      "findings": [{ "test": "Hemoglobin", "value": 10.2, "unit": "g/dL", "abnormal": true }]
    }
  ],
  "missing_fields": ["surgical_history", "family_history_diabetes"],
  "contradictions": [],
  "red_flags": [],
  "doctor_notes": "",
  "confirmed_by": null,
  "confirmed_at": null
}
```

---

## 6. Monorepo Directory Structure

```
medikiosk/
├── apps/
│   ├── patient-kiosk/              # Next.js / React (Patient Touch & Voice UI)
│   │   ├── src/
│   │   │   ├── components/         # Large-touch buttons, AudioRecorder, Progress, Summary
│   │   │   ├── hooks/              # useSpeechRecognition, useAudioPlayer, useKioskSession
│   │   │   ├── pages/              # / (Language), /identify, /consent, /interview, /scan, /done
│   │   │   └── styles/
│   │   └── package.json
│   │
│   └── doctor-dashboard/           # Next.js / React (Doctor Case Review & Confirm UI)
│       ├── src/
│       │   ├── components/         # CaseBrief, FlagAlerts, DocumentTimeline, CaseEditor
│       │   ├── pages/              # / (Queue), /case/[id]
│       │   └── styles/
│       └── package.json
│
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application entrypoint & middleware
│   │   ├── api/                    # REST API routes
│   │   │   ├── sessions.py         # Kiosk session & consent endpoints
│   │   │   ├── interview.py        # Question-Answer interaction loop
│   │   │   ├── cases.py            # Case retrieval, doctor patch & confirmation
│   │   │   └── documents.py        # OCR scan and document upload
│   │   ├── agents/                 # Logical AI pipeline
│   │   │   ├── orchestrator.py     # State machine & dialogue controller
│   │   │   ├── question_agent.py   # RAG-guided next question selector
│   │   │   ├── extraction_agent.py # NLP/LLM JSON entity extractor
│   │   │   ├── validation_agent.py # Completeness & contradiction auditor
│   │   │   ├── document_agent.py   # OCR parsing and timeline builder
│   │   │   └── summary_agent.py    # Doctor case brief generator
│   │   ├── rag/                    # RAG retrieval & knowledge engine
│   │   │   ├── vector_store.py     # pgvector / sqlite-vec similarity search
│   │   │   └── ingestion.py        # Knowledge document chunker & loader
│   │   ├── models/                 # SQLAlchemy DB models (append-only)
│   │   ├── schemas/                # Pydantic validation schemas
│   │   └── core/                   # Config, security, database session
│   └── tests/
│
├── knowledge/                      # Curated, auditable RAG clinical corpus
│   ├── general_history/            # Standard medical intake guidelines
│   ├── symptoms/                   # Abdominal pain, headache, fever, chest pain, cough
│   ├── ayush/                      # Dashavidha, Prakriti, Vikriti, Agni assessments
│   └── safety/                     # Deterministic red-flag keyword rules
│
├── data/                           # Demo mock documents and seed data
├── docker-compose.yml
└── README.md
```

---

## 7. Step-by-Step Implementation Procedure

### Step 1: Core Foundation & Deterministic Workflow
1. Initialize monorepo with `apps/patient-kiosk`, `apps/doctor-dashboard`, and `backend/`.
2. Define SQLAlchemy models: `Patient`, `Session`, `Consent`, `CaseRecord` (with version number and JSON payload), `AuditLog`.
3. Implement deterministic state machine in `orchestrator.py` (Consent → Chief Complaint → HPI → Medical History → Medications → Allergies → Review).

### Step 2: RAG Knowledge Base & pgvector Integration
1. Populate `knowledge/symptoms/` with structured JSON/Markdown clinical templates.
2. Ingest templates with embeddings into `pgvector` / local vector index with metadata tagging (`symptom`, `language`, `category`).
3. Wire `question_agent.py` to retrieve top-k question templates based on patient-declared complaint.

### Step 3: LLM Extraction & Validation Pipeline
1. Connect LLM provider (Gemini / OpenAI / Local Ollama) using strict Pydantic output parsing.
2. Run extraction after every patient response without adding unstated diagnoses.
3. Apply `validation_agent.py` to check against `REQUIRED_FIELDS` and evaluate contradictory statements across session turns.

### Step 4: Frontend Development
1. **Patient Kiosk:** Implement high-contrast, large-button UI with bilingual audio prompts, real-time Web Speech recognition, and touch fallback.
2. **Doctor Dashboard:** Implement high-density, 10-second readable case summary with provenance badges, expandable document timeline, and 1-click confirm/edit.

### Step 5: Document AI & OCR
1. Setup document upload endpoint supporting images and PDFs.
2. Use Tesseract OCR / Vision API to extract text and parse lab metrics into chronological timelines.

### Step 6: Safety, Auditing & Doctor Verification
1. Implement deterministic regex + LLM red-flag detection for immediate triage alerts.
2. Ensure doctor confirmation creates a new `version = 2` record and logs the confirming practitioner ID in `audit_logs`.
