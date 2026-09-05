import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict

logger = logging.getLogger("medikiosk.ai")

class LLMProvider(ABC):
    @abstractmethod
    def generate_json(self, prompt: str, system_prompt: str) -> Dict[str, Any]:
        """Generate structured JSON response from LLM."""
        pass
