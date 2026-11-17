"""Speech transcription API."""

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

import os

from app.services.gemini_speech_service import gemini_speech_service
from app.services.speech_service import MAX_AUDIO_BYTES, speech_service
from app.utils.logger import logger

router = APIRouter(prefix="/api/speech", tags=["Voice"])


class SpeechSynthesisRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=7000)
    language: str = Field("en", pattern="^(en|hi|kn|ta|te|bn|mr|gu|ml|pa|or)$")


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
    language: str = Query("auto", pattern="^(auto|en|hi|kn|ta|te|bn|mr|gu|ml|pa|or)$"),
):
    """Transcribes a short recording with the configured speech provider."""
    audio = await file.read(MAX_AUDIO_BYTES + 1)
    await file.close()
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio recording is too large. Please keep it under 20 MB.")

    speech_provider = os.getenv("VOICE_TRANSCRIPTION_PROVIDER", "gemini").strip().lower()
    if speech_provider == "gemini":
        transcriber = gemini_speech_service.transcribe
        provider_name = "gemini"
    elif speech_provider == "local-whisper":
        transcriber = speech_service.transcribe
        provider_name = "local-whisper"
    else:
        raise HTTPException(
            status_code=503,
            detail="Voice transcription provider is not supported. Set VOICE_TRANSCRIPTION_PROVIDER to gemini or local-whisper.",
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
