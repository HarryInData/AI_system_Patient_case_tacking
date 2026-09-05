# MediKiosk — System Architecture

## Architecture Diagram

```
[ Patient Kiosk UI (Next.js) ] ◄─── (HTTP / REST) ───► [ Doctor Dashboard UI (Next.js) ]
                │                                                       ▲
                ▼                                                       │
   [ FastAPI Orchestration Core ]                                       │
                │                                                       │
   ┌────────────┴─────────────────────────────────────────┐             │
   ▼                                                      ▼             │
[ Intake Orchestrator ]                          [ Doctor Case API ] ───┘
   ├── Context & Question Agent (RAG)                     │
   ├── Extraction Agent (Pydantic / Groq LLM)             ├── Review / Edit
   ├── Validation Agent (Completeness & Contradiction)    └── Versioned Signing
   ├── Document AI (OCR & Timeline)
   ├── Safety Agent (Red Flags)
   └── Case Summary Agent
                │
                ▼
   [ PostgreSQL + pgvector ]
   (Append-only Versioned Case Records)
```

## Logical Agent Responsibilities
1. **Intake Orchestrator:** Controls state machine transitions, stage management, question budgets.
2. **Context & Question Agent:** RAG retrieval of approved clinical question templates.
3. **Extraction Agent:** Extracts canonical medical entities with provenance metadata.
4. **Validation Agent:** Audits mandatory fields and cross-examines temporal contradictions.
5. **Safety Agent:** Immediate deterministic red-flag triage alert generator.
6. **Case Summary Agent:** Synthesizes extracted fields + document timeline into a 10-second physician brief.
