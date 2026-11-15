"""Groq AI orchestration service for ultra-fast Indian legal rights consultation."""

import os
from typing import Dict, Any, List, Optional
import requests
from app.utils.logger import logger


class GroqService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
        self.endpoint = "https://api.groq.com/openai/v1/chat/completions"

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate_response(
        self,
        prompt: str,
        system_prompt: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.2,
    ) -> str:
        """Generate response via Groq high-speed cloud inference."""
        if not self.is_configured():
            raise RuntimeError("GROQ_API_KEY is not configured in backend/.env")

        messages = [{"role": "system", "content": system_prompt}]
        if conversation_history:
            for msg in conversation_history:
                role = "assistant" if msg.get("role") == "assistant" else "user"
                content = msg.get("content", "").strip()
                if content:
                    messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 1500,
        }
        try:
            response = requests.post(self.endpoint, headers=headers, json=payload, timeout=45)
            if not response.ok:
                raise RuntimeError(f"Groq API error ({response.status_code}): {response.text}")
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as exc:
            logger.exception("Groq chat request failed")
            raise RuntimeError(f"Could not reach Groq API: {exc}") from exc


groq_service = GroqService()
