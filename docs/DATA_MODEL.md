# MediKiosk — AI, RAG, Data Model, Security & Deployment

## 1. AI Architecture
* **LLM Engine:** Groq API (`llama-3.3-70b-versatile`) with structured JSON schema responses.
* **Context Builder:** Combines session state, recent dialogue, missing fields, top-k RAG snippets, and safety constraints.
* **Safety Guards:** Deterministic regex & keyword matcher runs concurrently with LLM to identify acute red-flags.

## 2. RAG Architecture
* Curated domain corpus in `knowledge/` (symptoms, general history, AYUSH, safety).
* Metadata filtering on `symptom`, `category`, `language`, `source`.
* Local/pgvector embeddings with cosine similarity.
* Auditable provenance on every retrieved question template.

## 3. Data Model & Provenance
* Core Tables: `patients`, `sessions`, `case_records` (with `version`, `status`, `json_payload`), `documents`, `audit_logs`.
* Every clinical data point includes provenance:
  `{ "value": "...", "source": "patient_reported|document_ocr|practitioner_confirmed", "status": "unverified|confirmed" }`

## 4. Security & Privacy
* DPDP Act 2023 compliant consent record (`consent_id`, timestamp, purpose, language).
* Role-Based Access Control (`PATIENT`, `DOCTOR`, `TRIAGE`, `ADMIN`).
* Audit logging of all doctor modifications and AI event queries.

## 5. Deployment
* Docker & docker-compose orchestration.
* Backend on FastAPI (Uvicorn), Frontend on Next.js/React.
* Compatible with local SQLite and production PostgreSQL + pgvector.
