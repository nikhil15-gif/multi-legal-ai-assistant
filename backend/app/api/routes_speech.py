"""Speech transcription API."""

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

import os
from typing import Optional

from app.services.gemini_speech_service import gemini_speech_service
from app.services.speech_service import MAX_AUDIO_BYTES, speech_service
from app.services.groq_speech_service import groq_speech_service
from app.utils.logger import logger

router = APIRouter(prefix="/api/speech", tags=["Voice"])


@router.get("/providers")
async def list_speech_providers():
    """List all supported voice input providers and their live availability."""
    return {
        "providers": [
            {
                "id": "fast-browser",
                "name": "Fast Browser Live Speech",
                "badge": "Instant (~50ms)",
                "type": "client",
                "available": True,
                "description": "Zero-latency real-time voice typing directly in your browser. No server upload required.",
            },
            {
                "id": "gemini",
                "name": "Gemini Multilingual Audio",
                "badge": "Cloud AI (2-4s)",
                "type": "cloud",
                "available": gemini_speech_service.is_configured(),
                "description": "Google Gemini multimodal audio processing with native script preservation.",
            },
            {
                "id": "local-whisper",
                "name": "Local Whisper AI",
                "badge": "Offline Neural (5-15s)",
                "type": "local",
                "available": True,
                "description": "Offline faster-whisper neural transcription running locally on your hardware.",
            },
            {
                "id": "groq",
                "name": "Groq Fast Whisper",
                "badge": "Ultra-Fast Cloud (~300ms)",
                "type": "cloud",
                "available": groq_speech_service.is_configured(),
                "description": "Sub-second Whisper Large V3 running on Groq LPUs.",
            },
        ],
        "default": "fast-browser",
    }


class SpeechSynthesisRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=7000)
    language: str = Field("en", pattern="^(en|hi|kn)$")


@router.post("/synthesize")
async def synthesize_speech(request: SpeechSynthesisRequest):
    """Create read-aloud audio when the browser has no matching voice."""
    try:
        audio = await run_in_threadpool(
            gemini_speech_service.synthesize,
            request.text,
            request.language,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Speech generation failed")
        raise HTTPException(
            status_code=503,
            detail="Voice playback could not be prepared. Please try again.",
        ) from exc
    return Response(
        content=audio,
        media_type="audio/wav",
        headers={"Cache-Control": "no-store"},
    )


@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    language: str = Query("auto", pattern="^(auto|en|hi|kn)$"),
    provider: Optional[str] = Query(None, pattern="^(gemini|local-whisper|groq)$"),
):
    """Transcribes a short recording with the configured speech provider."""
    audio = await file.read(MAX_AUDIO_BYTES + 1)
    await file.close()
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio recording is too large. Please keep it under 20 MB.")

    speech_provider = (provider or os.getenv("VOICE_TRANSCRIPTION_PROVIDER", "gemini")).strip().lower()
    if speech_provider == "gemini":
        transcriber = gemini_speech_service.transcribe
        provider_name = "gemini"
    elif speech_provider == "local-whisper":
        transcriber = speech_service.transcribe
        provider_name = "local-whisper"
    elif speech_provider == "groq":
        transcriber = groq_speech_service.transcribe
        provider_name = "groq"
    else:
        raise HTTPException(
            status_code=503,
            detail="Voice transcription provider is not supported. Set provider to gemini, local-whisper, or groq.",
        )

    try:
        text, detected_language = await run_in_threadpool(
            transcriber,
            audio,
            language,
            file.content_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Voice transcription failed using %s", speech_provider)
        raise HTTPException(
            status_code=503,
            detail="Voice recognition could not process this recording. Please try again or type your question.",
        ) from exc

    if not text:
        raise HTTPException(status_code=422, detail="No speech was detected. Please try again.")
    return {"text": text, "language": detected_language, "provider": provider_name}
