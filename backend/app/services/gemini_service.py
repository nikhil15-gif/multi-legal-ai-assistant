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
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
        self.fallback_model = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.1-flash-lite-preview").strip()
        self.timeout_seconds = int(os.getenv("GEMINI_TIMEOUT_SECONDS", "12"))
        self._health_cache = None
        self._health_cache_time = 0
        self._health_cache_ttl = 30  # Cache health check for 30s to prevent rate limiting
        self._unhealthy_models = set()
        self._cooldown_until: Dict[str, float] = {}

    def is_configured(self) -> bool:
        """Returns True if a valid Gemini API key is configured."""
        return bool(self.api_key)

    def check_health(self, force: bool = False) -> Dict[str, Any]:
        """
        Fast health check using the Google AI Models metadata endpoint.
        Uses in-memory caching to prevent latency spikes and API rate limiting on background polling.
        """
        if not self.is_configured():
            return {
                "reachable": False,
                "configured": False,
                "model": self.model,
                "latency_ms": None,
                "error": "GEMINI_API_KEY is not configured in backend/.env"
            }

        if not force and self._health_cache and (time.time() - self._health_cache_time < self._health_cache_ttl):
            return self._health_cache

        t0 = time.time()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}"
        try:
            resp = requests.get(
                url,
                headers={"x-goog-api-key": self.api_key},
                timeout=7
            )
            latency_ms = round((time.time() - t0) * 1000, 1)
            if resp.status_code == 200:
                result = {
                    "reachable": True,
                    "configured": True,
                    "model": self.model,
                    "latency_ms": latency_ms,
                    "error": None
                }
                self._health_cache = result
                self._health_cache_time = time.time()
                return result

            # Try fallback model
            fb_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.fallback_model}"
            fb_resp = requests.get(fb_url, headers={"x-goog-api-key": self.api_key}, timeout=7)
            fb_latency = round((time.time() - t0) * 1000, 1)
            if fb_resp.status_code == 200:
                result = {
                    "reachable": True,
                    "configured": True,
                    "model": self.fallback_model,
                    "latency_ms": fb_latency,
                    "error": None
                }
                self._health_cache = result
                self._health_cache_time = time.time()
                return result

            result = {
                "reachable": False,
                "configured": True,
                "model": self.model,
                "latency_ms": latency_ms,
                "error": f"Gemini API returned status {resp.status_code}"
            }
            self._health_cache = result
            self._health_cache_time = time.time()
            return result
        except Exception as e:
            # If a prior cache exists that was reachable, don't flap to False on temporary read timeout
            if self._health_cache and self._health_cache.get("reachable"):
                return self._health_cache
            result = {
                "reachable": False,
                "configured": True,
                "model": self.model,
                "latency_ms": None,
                "error": f"Failed to reach Gemini: {str(e)[:100]}"
            }
            self._health_cache = result
            self._health_cache_time = time.time()
            return result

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

        now = time.time()
        models_to_try = []
        for m in (self.fallback_model, "gemini-flash-latest", "gemini-3-flash-preview", "gemini-3.7-flash", "gemini-3.5-flash-lite", self.model):
            if m and m not in models_to_try and m not in self._unhealthy_models and self._cooldown_until.get(m, 0) <= now:
                models_to_try.append(m)
        if not models_to_try:
            models_to_try = ["gemini-3.1-flash-lite-preview", "gemini-flash-latest", "gemini-3-flash-preview"]
        last_error = None
        req_timeout = max(self.timeout_seconds, 18)

        for model_name in models_to_try:
            t0 = time.time()
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
            try:
                req_payload = payload
                if model_name not in ("gemini-3.1-flash-lite-preview", "gemini-3-flash-preview"):
                    req_payload = {
                        "contents": payload["contents"],
                        "generationConfig": {"temperature": 0.15, "maxOutputTokens": 1200},
                    }
                    if "systemInstruction" in payload:
                        req_payload["systemInstruction"] = payload["systemInstruction"]
                resp = requests.post(
                    url,
                    headers={
                        "x-goog-api-key": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json=req_payload,
                    timeout=req_timeout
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

                if resp.status_code == 429:
                    self._cooldown_until[model_name] = time.time() + (1800.0 if "per day" in resp.text.lower() else 15.0)
                elif resp.status_code == 503:
                    self._cooldown_until[model_name] = time.time() + 15.0
                elif resp.status_code in {400, 404}:
                    self._unhealthy_models.add(model_name)
                last_error = f"Gemini ({model_name}) HTTP {resp.status_code}: {resp.text[:120]}"
                logger.warning("Gemini model %s returned status %s. Trying alternate model...", model_name, resp.status_code)
            except Exception as exc:
                self._cooldown_until[model_name] = time.time() + 15.0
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
