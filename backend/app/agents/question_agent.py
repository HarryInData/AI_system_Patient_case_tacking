import logging
from typing import Dict, Any
from app.rag.retrieval import knowledge_retriever

logger = logging.getLogger("medikiosk.question_agent")

class QuestionAgent:
    def get_next_question(self, stage: str, chief_complaint: str, language: str = "hi") -> Dict[str, Any]:
        """Retrieve and format approved RAG question template."""
        template = knowledge_retriever.get_question_for_stage(stage, chief_complaint, language)
        return {
            "hi": template.get("hi", ""),
            "en": template.get("en", ""),
            "field_target": template.get("field", "general"),
            "options": template.get("options", []),
            "input_type": "choice_or_voice" if template.get("options") else "free_text"
        }

question_agent = QuestionAgent()
