"""
Google Gemini AI Service for LegalSaathi AI.
Provides ultra-fast text generation, legal consultation, and document Q&A
with native multilingual support (English, Hindi, and Kannada).
"""

import os
import time
import requests
from typing import Dict, Any, Optional
from app.utils.logger import logger


class GeminiService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        # Fast, responsive models
        self.model = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview").strip()
        self.fallback_model = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.1-flash-lite-preview").strip()
        self.timeout_seconds = int(os.getenv("GEMINI_TIMEOUT_SECONDS", "12"))

    def is_configured(self) -> bool:
        """Returns True if a valid Gemini API key is configured."""
        return bool(self.api_key)

    def check_health(self) -> Dict[str, Any]:
        """
        Fast health check using the Google AI Models metadata endpoint (<500ms).
        Verifies API key validity, network connectivity, and model availability.
        """
        if not self.is_configured():
            return {
                "reachable": False,
                "configured": False,
                "model": self.model,
                "latency_ms": None,
                "error": "GEMINI_API_KEY is not configured in backend/.env"
            }

        t0 = time.time()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}"
        try:
            resp = requests.get(
                url,
                headers={"x-goog-api-key": self.api_key},
                timeout=4
            )
            latency_ms = round((time.time() - t0) * 1000, 1)
            if resp.status_code == 200:
                return {
                    "reachable": True,
                    "configured": True,
                    "model": self.model,
                    "latency_ms": latency_ms,
                    "error": None
                }
            return {
                "reachable": False,
                "configured": True,
                "model": self.model,
                "latency_ms": latency_ms,
                "error": f"Gemini API returned status {resp.status_code}"
            }
        except Exception as e:
            return {
                "reachable": False,
                "configured": True,
                "model": self.model,
                "latency_ms": None,
                "error": f"Failed to reach Gemini: {str(e)[:100]}"
            }

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Generates text using Google Gemini Flash with minimal thinking for ultra-fast latency (~1.5s).
        Automatically falls back to secondary flash model if primary encounters an issue.
        """
        if not self.is_configured():
            return {
                "success": False,
                "response": None,
                "model": self.model,
                "error": "Gemini API key is not configured.",
                "suggestion": "Set GEMINI_API_KEY in backend/.env"
            }

        payload: Dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.15,
                "maxOutputTokens": 1200,
                "thinkingConfig": {"thinkingLevel": "minimal"}
            }
        }
        if system_prompt:
            payload["systemInstruction"] = {
                "parts": [{"text": system_prompt}]
            }

        models_to_try = [self.model, self.fallback_model]
        last_error = None

        for model_name in models_to_try:
            t0 = time.time()
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
            try:
                resp = requests.post(
                    url,
                    headers={
                        "x-goog-api-key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=self.timeout_seconds
                )
                dur = round(time.time() - t0, 3)

                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = (candidates[0].get("content") or {}).get("parts", [])
                        text = "".join(part.get("text", "") for part in parts if "text" in part)
                        if text.strip():
                            logger.info("Gemini (%s) generated legal response in %.2fs", model_name, dur)
                            return {
                                "success": True,
                                "response": text.strip(),
                                "model": model_name,
                                "latency_seconds": dur,
                                "error": None
                            }

                last_error = f"Gemini ({model_name}) HTTP {resp.status_code}: {resp.text[:120]}"
                logger.warning("Gemini model %s returned status %s. Trying alternate model...", model_name, resp.status_code)
            except Exception as exc:
                last_error = f"Gemini connection error: {str(exc)[:120]}"
                logger.warning("Gemini exception on %s: %s", model_name, exc)

        return {
            "success": False,
            "response": None,
            "model": self.model,
            "error": last_error or "Unknown Gemini generation error",
            "suggestion": "Check Gemini API key, quotas, or internet connection."
        }


gemini_service = GeminiService()
