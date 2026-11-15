"""Groq speech-to-text service using Whisper Large V3 on ultra-fast LPUs."""

import os
from typing import Tuple, Optional
import requests
from app.utils.logger import logger


class GroqSpeechService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.model = os.getenv("GROQ_AUDIO_MODEL", "whisper-large-v3").strip()
        self.endpoint = "https://api.groq.com/openai/v1/audio/transcriptions"

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def transcribe(
        self,
        audio_bytes: bytes,
        language: str = "auto",
        mime_type: Optional[str] = "audio/webm",
    ) -> Tuple[str, str]:
        """Transcribe audio bytes using Groq ultra-fast Whisper Large V3."""
        if not self.is_configured():
            raise RuntimeError(
                "Groq voice transcription requires GROQ_API_KEY in backend/.env."
            )
        ext = "mp4" if mime_type and "mp4" in mime_type else "webm"
        files = {
            "file": (f"audio.{ext}", audio_bytes, mime_type or "audio/webm"),
        }
        data = {
            "model": self.model,
            "response_format": "json",
        }
        if language and language != "auto":
            data["language"] = language

        headers = {
            "Authorization": f"Bearer {self.api_key}",
        }
        try:
            response = requests.post(
                self.endpoint,
                headers=headers,
                files=files,
                data=data,
                timeout=30,
            )
            if not response.ok:
                logger.error("Groq speech API error: %s", response.text)
                raise RuntimeError(f"Groq speech transcription failed: {response.text}")
            result = response.json()
            text = result.get("text", "").strip()
            return text, language if language != "auto" else "en"
        except requests.exceptions.RequestException as exc:
            logger.exception("Groq speech request failed")
            raise RuntimeError(f"Could not reach Groq speech service: {exc}") from exc


groq_speech_service = GroqSpeechService()
