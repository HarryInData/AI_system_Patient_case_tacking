from fastapi import APIRouter
from app.voice.stt import voice_service

router = APIRouter(prefix="/voice", tags=["Voice"])

@router.post("/stt")
def transcribe_audio():
    return voice_service.speech_to_text(b"")

@router.post("/tts")
def synthesize_speech(text: str, language: str = "hi"):
    return voice_service.text_to_speech(text, language)
