"""Voice symptom submission: receive audio, transcribe, then run symptom pipeline."""
import io
import os
import tempfile
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from pydantic import BaseModel

from backend.schemas.symptoms import SymptomInput, SymptomResult
from backend.services.symptom_service import analyze_symptoms
from backend.utils.safety import is_emergency_content, get_emergency_message
from backend.api.deps import get_current_user_optional
from backend.models.user import User

router = APIRouter(prefix="/voice", tags=["voice"])


def _transcribe_audio(audio_bytes: bytes, content_type: str) -> str:
    """Speech-to-text: Whisper (local), then SpeechRecognition (Google), then placeholder."""
    # 1) Try Whisper
    try:
        import whisper
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            path = f.name
        try:
            model = whisper.load_model("base")
            result = model.transcribe(path)
            return (result.get("text") or "").strip()
        finally:
            try:
                os.unlink(path)
            except Exception:
                pass
    except Exception:
        pass
    # 2) Try SpeechRecognition (Google)
    try:
        import speech_recognition as sr
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            path = f.name
        try:
            r = sr.Recognizer()
            with sr.AudioFile(path) as source:
                audio = r.record(source)
            return (r.recognize_google(audio) or "").strip()
        finally:
            try:
                os.unlink(path)
            except Exception:
                pass
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not transcribe audio. Install speech recognition or use text input. ({str(e)[:80]})",
        )


class VoiceAnalyzeResponse(BaseModel):
    transcript: str
    result: SymptomResult


@router.post("/analyze", response_model=VoiceAnalyzeResponse)
async def voice_analyze(
    file: UploadFile = File(...),
    user: User | None = Depends(get_current_user_optional),
):
    # Max ~20s at 16kHz mono 16bit -> ~640KB; allow 2MB
    content = await file.read()
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Audio file too large (max 2MB).")
    if not file.content_type or not any(
        x in file.content_type for x in ["audio", "ogg", "webm", "wav"]
    ):
        raise HTTPException(status_code=400, detail="Please upload an audio file (WAV/WebM/OGG).")

    transcript = _transcribe_audio(content, file.content_type or "")
    if not transcript or len(transcript.strip()) < 5:
        raise HTTPException(
            status_code=400,
            detail="Could not understand speech. Please speak clearly or use text input.",
        )
    if is_emergency_content(transcript):
        raise HTTPException(status_code=400, detail=get_emergency_message())

    input_data = SymptomInput(symptom_text=transcript.strip())
    result = analyze_symptoms(input_data)
    return VoiceAnalyzeResponse(transcript=transcript, result=result)
