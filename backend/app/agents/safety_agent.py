import logging
from typing import List, Dict, Any
from app.rag.retrieval import knowledge_retriever

logger = logging.getLogger("medikiosk.safety_agent")

class SafetyAgent:
    def evaluate(self, patient_text: str) -> List[Dict[str, Any]]:
        """Run deterministic check for acute red-flag emergency symptoms."""
        flags = knowledge_retriever.check_red_flags(patient_text)
        if flags:
            logger.warning(f"RED FLAG TRIGGERED: {flags}")
        return flags

safety_agent = SafetyAgent()
