"""
AI Status, Language, and Emergency API Router for LegalSaathi AI.
"""

from typing import List, Dict
from fastapi import APIRouter
from app.models.schemas import AIStatusResponse, LanguageItem
from app.services.ai_service import ai_service
from app.services.translation_service import SUPPORTED_LANGUAGES
from app.utils.emergency import OFFICIAL_HELPLINES

router = APIRouter(prefix="/api", tags=["AI & System"])

@router.get("/ai/status", response_model=AIStatusResponse)
async def get_ai_status():
    """Checks local AI providers and voice transcription configuration."""
    status = ai_service.get_status()
    return AIStatusResponse(
        provider=status["provider"],
        ollama_reachable=status["ollama_reachable"],
        target_model_installed=status["target_model_installed"],
        ollama_models=status["ollama_models"],
        active_model=status["active_model"],
        is_ready=status["is_ready"],
        message=status["message"],
        speech_provider=status["speech_provider"],
        speech_model=status["speech_model"],
        speech_ready=status["speech_ready"],
        speech_message=status["speech_message"],
        optional_providers=status["optional_providers"],
        gemini_configured=status.get("gemini_configured", False),
        gemini_reachable=status.get("gemini_reachable", False),
        gemini_model=status.get("gemini_model", "gemini-3-flash-preview"),
        gemini_latency_ms=status.get("gemini_latency_ms"),
        available_providers=status.get("available_providers", ["ollama", "gemini"])
    )

@router.get("/languages", response_model=List[LanguageItem])
async def get_supported_languages():
    """Returns supported languages: English, Hindi, Kannada."""
    return [
        LanguageItem(code=code, name=meta["name"], native_name=meta["native_name"])
        for code, meta in SUPPORTED_LANGUAGES.items()
    ]

@router.get("/emergency/contacts", response_model=Dict[str, str])
async def get_emergency_contacts():
    """Returns official verified 24x7 government helplines across India."""
    return OFFICIAL_HELPLINES
