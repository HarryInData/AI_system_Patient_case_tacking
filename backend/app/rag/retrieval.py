import os
import json
import logging
from typing import List, Dict, Any

logger = logging.getLogger("medikiosk.rag")

# Resolve knowledge directory relative to repository root
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DEFAULT_KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge")

class ClinicalKnowledgeRetriever:
    def __init__(self, knowledge_dir: str = DEFAULT_KNOWLEDGE_DIR):
        self.knowledge_dir = knowledge_dir
        self.general_intake = self._load_json(os.path.join(knowledge_dir, "general", "history_intake.json"))
        self.red_flags = self._load_json(os.path.join(knowledge_dir, "safety", "red_flags.json"))
        self.ayush_pariksha = self._load_json(os.path.join(knowledge_dir, "ayush", "dashavidha_pariksha.json"))
        self.symptoms_map = self._load_symptoms()

    def _load_json(self, path: str) -> Dict[str, Any]:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading knowledge file {path}: {e}")
        return {}

    def _load_symptoms(self) -> Dict[str, Any]:
        symptoms = {}
        symptoms_dir = os.path.join(self.knowledge_dir, "symptoms")
        if os.path.exists(symptoms_dir):
            for file in os.listdir(symptoms_dir):
                if file.endswith(".json"):
                    data = self._load_json(os.path.join(symptoms_dir, file))
                    if "symptom" in data:
                        symptoms[data["symptom"]] = data
        return symptoms

    def get_question_for_stage(self, stage: str, chief_complaint: str = "", language: str = "hi") -> Dict[str, Any]:
        """Retrieve approved questionnaire template according to stage."""
        if stage == "CHIEF_COMPLAINT":
            for q in self.general_intake.get("questions", []):
                if q.get("field") == "chief_complaint":
                    return q

        elif stage == "HPI":
            norm_cc = chief_complaint.lower()
            if "pet" in norm_cc or "abdom" in norm_cc or "stomach" in norm_cc:
                templates = self.symptoms_map.get("abdominal_pain", {}).get("question_templates", [])
                if templates:
                    return templates[0]

            return {
                "field": "duration",
                "hi": "Aapko ye pareshani kab se shuru hui hai?",
                "en": "Since when have you been having this symptom?",
                "options": ["1-2 din se", "1 hafte se", "10 din ya zyada", "Kafi samay se"]
            }

        elif stage == "PAST_HISTORY":
            for q in self.general_intake.get("questions", []):
                if q.get("field") == "past_medical_history":
                    return q

        elif stage == "MEDICATIONS":
            for q in self.general_intake.get("questions", []):
                if q.get("field") == "medications":
                    return q

        elif stage == "ALLERGIES":
            for q in self.general_intake.get("questions", []):
                if q.get("field") == "allergies":
                    return q

        elif stage == "AYUSH":
            categories = self.ayush_pariksha.get("categories", [])
            if categories:
                return categories[0]

        return {
            "field": "general_check",
            "hi": "Kya aapko iske alawa koi aur takleef ya jankari deni hai?",
            "en": "Is there anything else you would like to tell the doctor?",
            "options": ["Nahi / That is all", "Haan / Yes"]
        }

    def check_red_flags(self, text: str) -> List[Dict[str, Any]]:
        """Scan text against deterministic emergency red-flag rules."""
        matched = []
        lowered = text.lower()
        rules = self.red_flags.get("red_flag_rules", [])
        for rule in rules:
            for kw in rule.get("keywords", []):
                if kw.lower() in lowered:
                    matched.append(rule)
                    break
        return matched

knowledge_retriever = ClinicalKnowledgeRetriever()
