# MediKiosk — REST API Specification (`/api/v1`)

## Endpoints

### 1. Sessions & Authentication
* `POST /api/v1/sessions/start` - Start new patient kiosk session.
* `POST /api/v1/sessions/{id}/consent` - Record patient consent.
* `GET /api/v1/sessions/{id}` - Retrieve current session state.

### 2. Clinical Interview & AI
* `POST /api/v1/interviews/{session_id}/message` - Process patient answer, run extraction, return next question.
* `POST /api/v1/interviews/{session_id}/complete` - Finish interview and compile draft case.

### 3. Doctor Dashboard & Cases
* `GET /api/v1/cases` - List all cases (with filter by status: draft/confirmed/escalated).
* `GET /api/v1/cases/{id}` - Get full case details, history, provenance, missing fields.
* `PATCH /api/v1/cases/{id}` - Doctor updates fields or adds notes.
* `POST /api/v1/cases/{id}/confirm` - Doctor signs off, creates version 2+ immutable record.

### 4. Documents & OCR
* `POST /api/v1/documents/upload` - Upload image/PDF of medical record.
* `POST /api/v1/documents/{id}/process` - Run OCR extraction & timeline placement.
* `GET /api/v1/documents/{session_id}/list` - List documents for session.

### 5. Health & Voice
* `GET /api/v1/health` - Backend and database health status.
* `POST /api/v1/voice/stt` - Server-side STT fallback.
* `POST /api/v1/voice/tts` - Server-side TTS fallback.
