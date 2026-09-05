import json
import logging
from typing import Any, Dict, List
from app.config.settings import settings
from app.ai.llm import LLMProvider

logger = logging.getLogger("medikiosk.groq")

class GroqLLMClient(LLMProvider):
    AVAILABLE_MODELS = ["qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.6-27b"]

    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL
        self.client = None
        self._init_client()

    def _init_client(self):
        if self.api_key and "gsk_" in self.api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
                logger.info("Groq API client successfully initialized.")
            except Exception as e:
                logger.error(f"Failed to initialize Groq client: {e}")

    def generate_json(self, prompt: str, system_prompt: str) -> Dict[str, Any]:
        if not self.client and settings.GROQ_API_KEY:
            self.api_key = settings.GROQ_API_KEY
            self._init_client()

        if self.client:
            models_to_try = [self.model] + [m for m in self.AVAILABLE_MODELS if m != self.model]
            for candidate_model in models_to_try:
                try:
                    chat_completion = self.client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": f"{system_prompt}\nIMPORTANT: You must respond in valid JSON format only."},
                            {"role": "user", "content": prompt}
                        ],
                        model=candidate_model,
                        response_format={"type": "json_object"},
                        temperature=0.2
                    )
                    content = chat_completion.choices[0].message.content
                    parsed = json.loads(content)
                    self.model = candidate_model
                    return parsed
                except Exception as e:
                    logger.warning(f"Groq model {candidate_model} call error: {e}, trying next model...")

        return self._heuristic_fallback(prompt)

    def generate_dynamic_followup(
        self,
        conversation_history: List[Dict[str, Any]],
        current_complaint: str,
        current_stage: str,
        question_count: int,
        language: str = "hi"
    ) -> Dict[str, Any]:
        """Generate intelligent clinical follow-up question based on patient's exact response."""
        system_prompt = """
You are MediKiosk AI Clinical Intake Assistant for an Indian OPD hospital kiosk.
Your duty: Conduct an empathetic, clinical history-taking pre-consultation interview.

CRITICAL RULES:
1. HEALTH QUERY RELEVANCE CHECK:
   - Check whether the patient's latest input is related to physical/mental health, illness, pain, bodily discomfort, or medical symptoms.
   - If the input is UNRELATED to health (e.g. asking for mobile recharge, cricket scores, telling jokes, weather, general chit-chat):
     * Set "is_health_related": false
     * Set "hi": "नमस्ते! मैं ओपीडी का AI मेडिकल असिस्टेंट हूँ। कृपया अपनी बीमारी, दर्द या किसी शारीरिक तकलीफ़ के बारे में बताइए ताकि डॉक्टर आपकी सही जाँच कर सकें।"
     * Set "en": "Hello! I am the OPD's AI medical intake assistant. Please describe your health problem, pain, or medical symptoms so the doctor can properly assist you."
     * Set "options": ["पेट में दर्द / Stomach ache", "तेज़ बुखार / High fever", "सिरदर्द / Severe headache", "खाँसी-जुकाम / Cough & Cold"]
     * Set "is_complete": false
     * Set "extracted_summary": "Non-medical query redirected"
     * Return immediately in valid JSON.

2. IF HEALTH-RELATED:
   - Set "is_health_related": true
   - Ask ONE single, clear, caring clinical follow-up question directly addressing what the patient just stated.
   - Clinical probing strategy:
     * If chief complaint just stated: ask onset & duration (kab se shuru hua, kitne din se hai) or exact location.
     * If duration already stated: ask severity (kitna tez hai, 1 se 10 scale) or type of pain (jalan, chubhan, meetha dard).
     * If symptom details known: ask about associated symptoms (e.g. ulti, bukhar, dast, kamzori).
     * If multiple symptoms known: ask if taking any medicines or have BP/diabetes history.
   - NEVER provide a final diagnosis or prescribe medicines.
   - Provide 3-4 short, realistic option chips in both Hindi & English (e.g. ["1-2 din se / 1-2 days", "1 hafte se / 1 week"]).
   - Set "is_complete": true if 4 or more clinical questions have been completed and core history is gathered, else false.

RESPONSE JSON FORMAT:
{
  "is_health_related": true,
  "hi": "Follow-up question in caring Hindi (Devanagari or conversational Hindi)",
  "en": "Follow-up question in clear English",
  "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
  "is_complete": false,
  "extracted_summary": "Brief summary of newly stated clinical symptom",
  "extracted_fields": {
     "chief_complaint": "symptom name",
     "duration": "duration if mentioned",
     "severity": "severity if mentioned"
  }
}
"""
        history_text = "\n".join([f"{h.get('speaker', 'user')}: {h.get('text', '')}" for h in conversation_history[-6:]])
        prompt = f"""
Current Stage: {current_stage}
Questions already completed: {question_count}
Preferred Language: {language}
Conversation History:
{history_text}

Latest patient input: "{current_complaint}"

Evaluate if this is health-related. If yes, generate the next empathetic clinical follow-up question and 3-4 quick touch options.
"""
        res = self.generate_json(prompt, system_prompt)
        return res

    def _heuristic_fallback(self, prompt: str) -> Dict[str, Any]:
        text = prompt.lower()
        extracted: Dict[str, Any] = {}
        is_health = True
        
        non_health_words = ["recharge", "joke", "cricket", "match", "weather", "song", "movie", "modi", "politics"]
        if any(w in text for w in non_health_words):
            is_health = False
            return {
                "is_health_related": False,
                "hi": "नमस्ते! मैं आपका AI मेडिकल असिस्टेंट हूँ। कृपया अपने स्वास्थ्य या शारीरिक समस्या के बारे में बताइए।",
                "en": "Hello! I am your AI medical assistant. Please describe your health problem or symptoms.",
                "options": ["पेट में दर्द / Stomach Pain", "तेज़ बुखार / Fever", "सिरदर्द / Headache", "खाँसी / Cough"],
                "is_complete": False,
                "extracted_summary": "Non-health query redirected"
            }

        if "pet" in text or "stomach" in text or "abdom" in text:
            extracted["chief_complaint"] = "Abdominal Pain / Pet me dard"
        elif "sir" in text or "head" in text:
            extracted["chief_complaint"] = "Headache / Sir dard"
        elif "bukhar" in text or "fever" in text:
            extracted["chief_complaint"] = "Fever / Bukhar"
        else:
            extracted["chief_complaint"] = prompt.strip()

        return {
            "is_health_related": True,
            "hi": "यह तकलीफ़ आपको कब से हो रही है और कितना दर्द महसूस हो रहा है?",
            "en": "Since when have you been having this symptom and how severe is it?",
            "options": ["1-2 din se / 1-2 days", "3-5 din se / 3-5 days", "1 hafte se zyada / Over a week"],
            "is_complete": False,
            "extracted_fields": extracted,
            "extracted_summary": f"Patient reported: {extracted.get('chief_complaint')}"
        }

llm_service = GroqLLMClient()
