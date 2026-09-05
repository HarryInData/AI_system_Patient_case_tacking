# 🏥 MediKiosk — AI Clinical Intake Platform for Indian OPDs & AYUSH

MediKiosk is an AI-powered, patient-facing multimodal clinical intake platform designed for high-throughput Indian hospital outpatient departments (OPDs) and AYUSH institutions.

---

## 🌟 Key Architecture Principles
1. **Clinical AI Safety First:** AI extracts, structures, and identifies contradictions & gaps; it **NEVER autonomously diagnoses or prescribes**.
2. **Mandatory Doctor Verification:** Every record is drafted by AI and requires 1-click verification & signing by the consulting physician.
3. **End-to-End Provenance:** Every single clinical entity is labeled with its origin (`patient_reported`, `document_ocr`, `practitioner_confirmed`).
4. **Append-Only Versioning:** Finalized records increment versions (`v1 -> v2`) and are immutable.
5. **Curated RAG Knowledge:** Constrained to auditable medical & AYUSH (Dashavidha Pariksha) intake templates.

---

## 📁 Monorepo Project Structure

```
medikiosk/
├── apps/
│   ├── patient-kiosk/           # Next.js Bilingual Touch & Voice Patient Kiosk (Port 3000)
│   └── doctor-dashboard/        # Next.js Doctor Consultation & Signing Dashboard (Port 3001)
├── backend/
│   ├── app/
│   │   ├── api/                 # REST API endpoints (/sessions, /interviews, /cases, /documents)
│   │   ├── agents/              # 6 Logical AI Agents (Orchestrator, Question, Extraction, Validation, Summary, Safety)
│   │   ├── ai/                  # Groq API LLM Client & Context Builder
│   │   ├── rag/                 # Knowledge Base Retrieval Engine
│   │   ├── documents/           # OCR Document Processor & Timeline Builder
│   │   ├── voice/               # Speech-to-Text & Text-to-Speech Adapters
│   │   ├── models/              # SQLAlchemy Append-Only Entities
│   │   └── schemas/             # Strict Pydantic Data Contracts
│   └── tests/                   # Agent, Extraction, Validation, & Safety Tests
├── knowledge/                   # Curated RAG Clinical Corpus (Symptoms, AYUSH, Safety)
├── docs/                        # PRD, Architecture, User Flow, API, Security Docs
├── scripts/                     # Seed & Demo Data Generators
├── docker-compose.yml           # Multi-container Production Orchestration
└── package.json                 # Monorepo Workspace Scripts
```

---

## 🚀 Quickstart Guide

### 1. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python app/main.py
```
* API Server will start at `http://localhost:8000`
* Interactive Swagger Docs available at `http://localhost:8000/docs`

### 2. Run Tests & Seed Demo Patient
```bash
# Run AI Agent Unit Tests:
python backend/tests/unit/test_agents.py

# Seed Demo Patient & Contradiction Case:
python scripts/create_demo_patient.py
```

### 3. Patient Kiosk Frontend
```bash
cd apps/patient-kiosk
npm install
npm run dev
```
* Accessible at `http://localhost:3000`

### 4. Doctor Dashboard Frontend
```bash
cd apps/doctor-dashboard
npm install
npm run dev
```
* Accessible at `http://localhost:3001`

### 5. Docker Deployment
```bash
docker-compose up --build
```
