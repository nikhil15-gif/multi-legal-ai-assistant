"""
Unified AI Orchestration Service for LegalSaathi AI.
Upgraded with:
1. Key claim citation extraction (Act, Section, Source Link, Effective Date, Applicability)
2. Strict No-Coverage reporting when knowledge base has no verified provisions
3. State jurisdiction and incident date temporal alignment
4. Multi-script language adherence (English, Hindi, Kannada)
"""

import os
import re
from datetime import datetime
from typing import Dict, Any, List, Optional
from app.models.schemas import SourceCitation, LegalRecord, ClaimCitation
from app.services.ollama_service import ollama_service
from app.services.claude_service import claude_service
from app.services.openai_service import openai_service
from app.services.gemini_service import gemini_service
from app.services.gemini_speech_service import gemini_speech_service
from app.services.translation_service import translation_service, SUPPORTED_LANGUAGES
from app.utils.logger import logger

LEGAL_SYSTEM_PROMPT = """You are LegalSaathi AI, a professional multilingual Indian Legal Rights Awareness AI Assistant.
Your mission is to help Indian citizens understand their basic legal rights in simple, accessible language.

CRITICAL INSTRUCTIONS:
1. Always be objective, respectful, and crystal clear. Avoid dense archaic legal jargon.
2. Ground your answer strictly in the provided verified Indian legal sources.
3. FOR EVERY KEY CLAIM OR REMEDY, show citations immediately beside the claim, including the Act name, section number, source URL, effective date, and when the provision applies. Format claim citations as:
   `[Act: <Act Name> | Sec: <Section> | In Effect Since: <Effective Date> | Applies To: <Applicability> | Source: <Source URL>]`
4. TEMPORAL & JURISDICTION DATE CHECK:
   - For offences committed BEFORE July 1, 2024, IPC 1860 and CrPC 1973 apply (Section 531 BNSS / Section 358 BNS).
   - For offences committed ON OR AFTER July 1, 2024, BNS 2023 and BNSS 2023 apply.
   - If the user provided an incident date or state, verify whether the statute applies to that date and jurisdiction.
5. NO-COVERAGE MANDATE:
   If the verified legal context is empty or does not cover the question, state CLEARLY and PROMINENTLY:
   "The verified legal knowledge base does not cover this question. No verified statutory provision was matched for this scenario."
   Provide general civic awareness and refer to NALSA 15100. NEVER fabricate non-existent section numbers, acts, or dead URLs.
6. Never claim to be a lawyer, never provide individual legal representation advice, and never guarantee outcomes.
7. LANGUAGE MANDATE: Answer strictly in the requested Target Language (English, Hindi, Kannada, Tamil, Telugu, Bengali, or Marathi). Every explanation, heading, and guidance step MUST be in that language's native script.
"""


class AIService:
    def __init__(self):
        self.default_provider = os.getenv("DEFAULT_AI_PROVIDER", "ollama").lower()

    def get_status(self) -> Dict[str, Any]:
        """Returns the status of all AI providers (Ollama, Gemini Flash, Claude, OpenAI)."""
        ollama_health = ollama_service.check_health()
        model_installed = ollama_health["target_model_installed"]
        ollama_ready = ollama_health["reachable"] and model_installed

        gemini_ready = gemini_service.is_configured()
        gemini_health = gemini_service.check_health() if gemini_ready else {"reachable": False, "latency_ms": None}

        available_providers = []
        if ollama_ready:
            available_providers.append("ollama")
        if gemini_health.get("reachable"):
            available_providers.append("gemini")
        if claude_service.is_configured():
            available_providers.append("claude")
        if openai_service.is_configured():
            available_providers.append("openai")

        is_ready = bool(available_providers)

        if ollama_ready and gemini_health.get("reachable"):
            message = "Both Local Ollama (LLaMA 3.1) and Google Gemini Flash are active and ready."
        elif gemini_health.get("reachable"):
            message = "Google Gemini Flash is active and ready (ultra-fast responses)."
        elif ollama_ready:
            message = "Local Ollama is active and ready (private offline responses)."
        else:
            message = "No local or cloud AI provider connected. Deterministic legal synthesis active."

        speech_provider = os.getenv("VOICE_TRANSCRIPTION_PROVIDER", "gemini").strip().lower()
        speech_ready = (
            gemini_speech_service.is_configured()
            if speech_provider == "gemini"
            else speech_provider == "local-whisper"
        )
        if speech_provider == "gemini":
            speech_message = (
                "Gemini voice transcription is configured."
                if speech_ready
                else "Add GEMINI_API_KEY to backend/.env and restart the backend to enable Gemini voice transcription."
            )
        elif speech_provider == "local-whisper":
            speech_message = "Local Whisper voice transcription is selected."
        else:
            speech_message = "Voice transcription provider is not supported."

        return {
            "provider": self.default_provider,
            "ollama_reachable": ollama_health["reachable"],
            "target_model_installed": model_installed,
            "ollama_models": ollama_health["models"],
            "active_model": ollama_health["active_model"],
            "gemini_configured": gemini_ready,
            "gemini_reachable": bool(gemini_health.get("reachable")),
            "gemini_model": gemini_service.model,
            "gemini_latency_ms": gemini_health.get("latency_ms"),
            "available_providers": available_providers or ["grounded-synthesizer"],
            "is_ready": is_ready,
            "message": message,
            "speech_provider": speech_provider,
            "speech_model": (
                gemini_speech_service.model
                if speech_provider == "gemini"
                else os.getenv("WHISPER_MODEL", "small")
            ),
            "speech_ready": speech_ready,
            "speech_message": speech_message,
            "optional_providers": {
                "gemini": gemini_ready,
                "claude": claude_service.is_configured(),
                "openai": openai_service.is_configured()
            }
        }

    def generate_legal_answer(
        self,
        query: str,
        retrieved_sources: List[LegalRecord],
        target_lang: str = "en",
        jurisdiction_state: Optional[str] = "National",
        incident_date: Optional[str] = None,
        provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generates a grounded legal answer using the active AI provider or fallback synthesis.
        Extracts claim citations and attaches jurisdiction/temporal analysis.
        """
        chosen_provider = (provider or self.default_provider).lower()

        lang_instructions = {
            "en": "MANDATORY RESPONSE LANGUAGE: English. Write every heading, explanation, and next step in clear English.",
            "hi": "अनिवार्य उत्तर भाषा: हिंदी (देवनागरी लिपि)। हर शीर्षक, व्याख्या और अगला कदम सरल हिंदी में ही लिखें। आधिकारिक कानून नाम, धारा संख्या और URL अंग्रेज़ी में रखे जा सकते हैं।",
            "kn": "ಕಡ್ಡಾಯ ಉತ್ತರ ಭಾಷೆ: ಕನ್ನಡ (Kannada script). ಪ್ರತಿಯೊಂದು ಶೀರ್ಷಿಕೆ, ವಿವರಣೆ ಮತ್ತು ಮುಂದಿನ ಹಂತವನ್ನು ಸರಳ ಕನ್ನಡದಲ್ಲೇ ಬರೆಯಿರಿ. ಅಧಿಕೃತ ಕಾನೂನು ಹೆಸರು, ಸೆಕ್ಷನ್ ಸಂಖ್ಯೆ ಮತ್ತು URL ಮಾತ್ರ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಇರಬಹುದು.",
            "ta": "MANDATORY RESPONSE LANGUAGE: Tamil (தமிழ் script). Write every heading, explanation, and next step in clear Tamil. Official Act names, Section numbers, and URLs can be kept in English.",
            "te": "MANDATORY RESPONSE LANGUAGE: Telugu (తెలుగు script). Write every heading, explanation, and next step in clear Telugu. Official Act names, Section numbers, and URLs can be kept in English.",
            "bn": "MANDATORY RESPONSE LANGUAGE: Bengali (বাংলা script). Write every heading, explanation, and next step in clear Bengali. Official Act names, Section numbers, and URLs can be kept in English.",
            "mr": "MANDATORY RESPONSE LANGUAGE: Marathi (मराठी/देवनागरी script). Write every heading, explanation, and next step in clear Marathi. Official Act names, Section numbers, and URLs can be kept in English.",
            "gu": "MANDATORY RESPONSE LANGUAGE: Gujarati (ગુજરાતી script). Write every heading, explanation, and next step in clear Gujarati. Official Act names, Section numbers, and URLs can be kept in English.",
            "ml": "MANDATORY RESPONSE LANGUAGE: Malayalam (മലയാളം script). Write every heading, explanation, and next step in clear Malayalam. Official Act names, Section numbers, and URLs can be kept in English.",
            "pa": "MANDATORY RESPONSE LANGUAGE: Punjabi (ਪੰਜਾਬੀ/ਗੁਰਮੁਖੀ script). Write every heading, explanation, and next step in clear Punjabi. Official Act names, Section numbers, and URLs can be kept in English.",
            "or": "MANDATORY RESPONSE LANGUAGE: Odia (ଓଡ଼ିଆ script). Write every heading, explanation, and next step in clear Odia. Official Act names, Section numbers, and URLs can be kept in English."
        }.get(target_lang, "Respond in simple English.")

        target_lang_meta = SUPPORTED_LANGUAGES.get(target_lang, {})
        target_lang_name = target_lang_meta.get("name", target_lang)
        target_lang_native = target_lang_meta.get("native_name", target_lang)
        dynamic_system_prompt = (
            f"{LEGAL_SYSTEM_PROMPT}\n\n"
            f"CRITICAL LANGUAGE MANDATE:\n"
            f"{lang_instructions}\n"
            f"You MUST write your entire response strictly in {target_lang_name} ({target_lang_native}). "
            f"Every single heading, bullet point, explanation, and next step MUST be in the requested native script. "
            f"Only official Act names, Section numbers, and URLs can be kept in English."
        )

        # 1. Check if knowledge base covers the query
        if not retrieved_sources:
            # If Ollama or Gemini is active, provide comprehensive citizen legal guidance under Indian law!
            uncovered_prompt = f"""User Legal Question:
"{query}"

Jurisdiction: {jurisdiction_state or 'National'}
Incident Date: {incident_date or 'Not specified'}

Instructions:
1. Explain the citizen's legal rights and remedies under relevant Indian statutory laws (such as Bharatiya Nyaya Sanhita 2023, Bharatiya Nagarik Suraksha Sanhita 2023, Specific Relief Act 1963, Consumer Protection Act 2019, State Land Revenue Acts, or Civil/Criminal Procedures).
2. Outline clear, actionable next steps: where to lodge a complaint, which authority to contact (Police, Tahsildar, Consumer Court, NALSA helpline 15100).
3. {lang_instructions}
4. Write clearly, practically, and empathetically for an ordinary Indian citizen.
"""
            llm_result = None
            llm_provider = "ollama"
            if chosen_provider == "ollama":
                llm_result = ollama_service.generate(uncovered_prompt, dynamic_system_prompt)
                llm_provider = "ollama"
            elif chosen_provider == "gemini":
                llm_result = gemini_service.generate(uncovered_prompt, dynamic_system_prompt)
                llm_provider = "gemini"
            else:
                if gemini_service.is_configured():
                    llm_result = gemini_service.generate(uncovered_prompt, dynamic_system_prompt)
                    llm_provider = "gemini"
                if not llm_result or not llm_result.get("success"):
                    llm_result = ollama_service.generate(uncovered_prompt, dynamic_system_prompt)
                    llm_provider = "ollama"

            if llm_result and llm_result.get("success"):
                llm_answer = llm_result["response"]
                script_ok = target_lang == "en" or translation_service.answer_matches_language(llm_answer, target_lang)
                if not script_ok:
                    translated_answer = translation_service.translate_text(llm_answer, target_lang=target_lang)
                    if translation_service.answer_matches_language(translated_answer, target_lang):
                        llm_answer = translated_answer
                        script_ok = True
                if script_ok:
                    if target_lang == "en" and "15100" not in llm_answer:
                        llm_answer += "\n\nFor general Indian legal aid or queries outside this knowledge base, contact NALSA Helpline: **15100**."
                    return {
                        "answer": llm_answer,
                        "provider": llm_provider,
                        "model": llm_result.get("model", "legal-counsel"),
                        "latency_seconds": llm_result.get("latency_seconds"),
                        "knowledge_covered": False,
                        "claim_citations": [],
                        "temporal_warning": None,
                        "fallback_used": False
                    }

            no_coverage_answer = self._synthesize_no_coverage_response(query, target_lang)
            return {
                "answer": no_coverage_answer,
                "provider": "LegalSaathi Knowledge Guard",
                "model": "grounded-kb-synthesizer",
                "knowledge_covered": False,
                "claim_citations": [],
                "temporal_warning": None,
                "fallback_used": True
            }

        # 2. Build temporal analysis warning if incident date is provided
        temporal_warning = self._check_temporal_validity(retrieved_sources, incident_date)

        # 3. Build context blocks from retrieved records
        context_blocks = []
        for idx, rec in enumerate(retrieved_sources, 1):
            explanation = rec.simplified_explanation
            if target_lang == "hi" and rec.simplified_explanation_hi:
                explanation = rec.simplified_explanation_hi
            elif target_lang == "kn" and rec.simplified_explanation_kn:
                explanation = rec.simplified_explanation_kn

            context_blocks.append(
                f"[Source {idx}]\n"
                f"Document ID: {rec.document_id}\n"
                f"Act & Section: {rec.act_name} - {rec.section_number}\n"
                f"Statute Version: {rec.statute_version or '2024.1'}\n"
                f"Effective Date: {rec.effective_date or 'In Force'}\n"
                f"Applicability: {rec.applicability or 'National in force'}\n"
                f"Jurisdiction: {rec.state_jurisdiction or 'National'}\n"
                f"Official Source: {rec.official_source_name} ({rec.official_source_url})\n"
                f"Summary: {explanation}\n"
                f"Statutory Text: {rec.source_text}\n"
            )
        context_str = "\n".join(context_blocks)

        date_prompt_ctx = f"Incident Date: {incident_date}" if incident_date else "Incident Date: Not specified by user"
        state_prompt_ctx = f"State/Jurisdiction: {jurisdiction_state}" if jurisdiction_state else "Jurisdiction: National"

        prompt = f"""User Legal Question:
"{query}"

User Context:
{date_prompt_ctx} | {state_prompt_ctx}

Target Language Instruction:
{lang_instructions}

Verified Indian Legal Context:
{context_str}

Please provide a grounded legal awareness answer with:
1. Direct plain-language answer addressing the rights and remedy.
2. Beside each key claim or entitlement, include the citation: `[Act: <Act Name> | Sec: <Section> | In Effect Since: <Effective Date> | Applies To: <Applicability> | Source: <Source URL>]`.
3. Practical next steps (portal link, toll-free helpline, DLSA/NALSA 15100).
4. State whether any provision changed or if older laws (IPC/CrPC) apply based on the incident date.

MANDATORY OUTPUT REQUIREMENT:
{lang_instructions}
Write your entire answer strictly in the required Target Language script! Do NOT answer in English unless Target Language is English.
"""

        # Provider routing
        result = None
        provider_used = chosen_provider

        if chosen_provider == "gemini":
            if gemini_service.is_configured():
                result = gemini_service.generate(prompt, dynamic_system_prompt)
                provider_used = "gemini"
            if not result or not result.get("success"):
                logger.info("Gemini unavailable or returned error; attempting local Ollama fallback...")
                result = ollama_service.generate(prompt, dynamic_system_prompt)
                provider_used = "ollama (fallback)"

        elif chosen_provider == "ollama":
            result = ollama_service.generate(prompt, dynamic_system_prompt)
            provider_used = "ollama"
            if not result or not result.get("success"):
                if gemini_service.is_configured():
                    logger.info("Ollama unavailable or model missing; attempting Google Gemini Flash fallback...")
                    result = gemini_service.generate(prompt, dynamic_system_prompt)
                    provider_used = "gemini (fallback)"

        elif chosen_provider in ("dual", "balanced", "auto"):
            # Dual / Balanced Equal Mode:
            # Tries ultra-fast Google Gemini Flash first (~1-2s latency).
            # If Gemini is offline, lacks quota, or times out, immediately falls back to Local Ollama.
            if gemini_service.is_configured():
                result = gemini_service.generate(prompt, dynamic_system_prompt)
                provider_used = "gemini"

            if not result or not result.get("success"):
                logger.info("Dual mode: engaging Local Ollama engine...")
                result = ollama_service.generate(prompt, dynamic_system_prompt)
                provider_used = "ollama"

        elif chosen_provider == "claude" and claude_service.is_configured():
            result = claude_service.generate(prompt, dynamic_system_prompt)
            provider_used = "claude"
        elif chosen_provider == "openai" and openai_service.is_configured():
            result = openai_service.generate(prompt, dynamic_system_prompt)
            provider_used = "openai"
        else:
            # Default fallback routing
            if gemini_service.is_configured():
                result = gemini_service.generate(prompt, dynamic_system_prompt)
                provider_used = "gemini"
            if not result or not result.get("success"):
                result = ollama_service.generate(prompt, dynamic_system_prompt)
                provider_used = "ollama"

        if result and result.get("success"):
            answer = result["response"]
            if target_lang != "en" and not translation_service.answer_matches_language(answer, target_lang):
                logger.warning("AI provider did not answer in requested '%s' script; translating output...", target_lang)
                translated_answer = translation_service.translate_text(answer, target_lang=target_lang)
                if translation_service.answer_matches_language(translated_answer, target_lang):
                    answer = translated_answer
                else:
                    logger.warning("Translation fallback failed; using grounded synthesis.")
                    return self._create_fallback_response(query, retrieved_sources, target_lang, temporal_warning, jurisdiction_state, incident_date)

            claim_citations = self._build_claim_citations(retrieved_sources)
            return {
                "answer": answer,
                "provider": provider_used,
                "model": result.get("model", "local"),
                "latency_seconds": result.get("latency_seconds"),
                "knowledge_covered": True,
                "claim_citations": claim_citations,
                "temporal_warning": temporal_warning,
                "fallback_used": False
            }

        # Fallback to grounded knowledge-base synthesis
        return self._create_fallback_response(query, retrieved_sources, target_lang, temporal_warning, jurisdiction_state, incident_date)

    def _check_temporal_validity(self, sources: List[LegalRecord], incident_date: Optional[str]) -> Optional[str]:
        """Detects whether incident date predates statutory transition (e.g. July 1, 2024 for BNS/BNSS)."""
        if not incident_date or not sources:
            return None

        try:
            inc_dt = datetime.strptime(incident_date[:10], "%Y-%m-%d")
        except Exception:
            return None

        bns_transition = datetime(2024, 7, 1)
        for rec in sources:
            if "BNS" in rec.act_name or "BNSS" in rec.act_name:
                if inc_dt < bns_transition:
                    return (
                        f"⚠️ Temporal Jurisdictional Alert: The specified incident date ({incident_date[:10]}) "
                        f"occurred BEFORE July 1, 2024. Under Section 531 BNSS and Section 358 BNS, offences committed "
                        f"prior to July 1, 2024 are prosecuted under the Indian Penal Code (IPC), 1860, not the Bharatiya Nyaya Sanhita (BNS)."
                    )
                else:
                    return (
                        f"✅ Temporal Confirmation: Incident date ({incident_date[:10]}) is on or after July 1, 2024. "
                        f"The modern Bharatiya Nyaya Sanhita (BNS) and Bharatiya Nagarik Suraksha Sanhita (BNSS) 2023 apply."
                    )
        return None

    def _build_claim_citations(self, sources: List[LegalRecord]) -> List[ClaimCitation]:
        """Builds structured claim citations with Act, Section, Source link, and Applicability."""
        citations = []
        for idx, rec in enumerate(sources, 1):
            citations.append(ClaimCitation(
                claim_id=idx,
                claim_text=rec.provision_title,
                act_name=rec.act_name,
                section_number=rec.section_number,
                official_source_url=rec.official_source_url,
                effective_date=rec.effective_date or "In Force",
                applicability=rec.applicability or "National",
                temporal_status="In Force"
            ))
        return citations

    def _synthesize_no_coverage_response(self, query: str, target_lang: str) -> str:
        """Clear, unequivocal no-coverage notice when knowledge base does not cover the question."""
        if target_lang == "hi":
            return (
                "### ⚠️ कानूनी डेटाबेस सूचना: यह विषय डेटाबेस में शामिल नहीं है\n\n"
                "**हमारे सत्यापित कानूनी डेटाबेस में इस विशिष्ट परिस्थिति के लिए कोई वैधानिक प्रावधान उपलब्ध नहीं है।**\n\n"
                "कानूनी गलत सूचना और मनगढ़ंत धाराओं से बचाने के लिए, लीगलसाथी असत्यापित या अनधिकृत कानूनी दावों पर अनुमान नहीं लगाता है।\n\n"
                "**उचित व सत्यापित कदम:**\n"
                "1. **मुफ्त सरकारी कानूनी सहायता:** राष्ट्रीय विधिक सेवा प्राधिकरण (NALSA) की 24x7 हेल्पलाइन **15100** पर संपर्क करें।\n"
                "2. **अधिवक्ता परामर्श:** अपने राज्य/जिले के जिला विधिक सेवा प्राधिकरण (DLSA) या योग्य वकील से परामर्श करें।\n"
                "3. **न्याय विभाग पोर्टल:** आधिकारिक ई-कमेटी व न्याय विभाग की वेबसाइट [doj.gov.in](https://doj.gov.in) पर देखें।"
            )
        elif target_lang == "kn":
            return (
                "### ⚠️ ಕಾನೂನು ಡೇಟಾಬೇಸ್ ಮಾಹಿತಿ: ಈ ವಿಷಯವು ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ಲಭ್ಯವಿಲ್ಲ\n\n"
                "**ನಮ್ಮ ಪರಿಶೀಲಿಸಿದ ಶಾಸನಬದ್ಧ ಡೇಟಾಬೇಸ್‌ನಲ್ಲಿ ಈ ನಿರ್ದಿಷ್ಟ ಪ್ರಶ್ನೆಗೆ ಸಂಬಂಧಿಸಿದ ಯಾವುದೇ ಸೆಕ್ಷನ್ ಅಥವಾ ಕಾಯ್ದೆ ಲಭ್ಯವಿಲ್ಲ.**\n\n"
                "ತಪ್ಪುದಾರಿಯೆಳೆಯುವ ಮಾಹಿತಿಯನ್ನು ತಡೆಗಟ್ಟಲು, ಲೀಗಲ್‌ಸಾಥಿ ಕಾಲ್ಪನಿಕ ಕಾಯ್ದೆ ಅಥವಾ ಸೆಕ್ಷನ್‌ಗಳನ್ನು ಸೃಷ್ಟಿಸುವುದಿಲ್ಲ.\n\n"
                "**ಸೂಕ್ತ ಮತ್ತು ಸುರಕ್ಷಿತ ಕ್ರಮಗಳು:**\n"
                "1. **ಉಚಿತ ಕಾನೂನು ನೆರವು:** ರಾಷ್ಟ್ರೀಯ ಕಾನೂನು ಸೇವೆಗಳ ಪ್ರಾಧಿಕಾರದ (NALSA) ಉಚಿತ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆ **15100** ಗೆ ಕರೆ ಮಾಡಿ.\n"
                "2. **ಅರ್ಹ ವಕೀಲರ ಸಲಹೆ:** ನಿಮ್ಮ ಜಿಲ್ಲಾ ಕಾನೂನು ಸೇವೆಗಳ ಪ್ರಾಧಿಕಾರವನ್ನು (DLSA) ಅಥವಾ ಪರಿಣತ ವಕೀಲರನ್ನು ಸಂಪರ್ಕಿಸಿ.\n"
                "3. **ಅಧಿಕೃತ ಪೋರ್ಟಲ್:** ಕೇಂದ್ರ ನ್ಯಾಯಾಂಗ ಇಲಾಖೆಯ ಅಧಿಕೃತ ಪೋರ್ಟಲ್ [doj.gov.in](https://doj.gov.in) ಪರಿಶೀಲಿಸಿ."
            )
        elif target_lang == "ta":
            return (
                "### ⚠️ சட்டத் தகவல் அறிவிப்பு: இந்த தலைப்பு தகவல் தளத்தில் இல்லை\n\n"
                "**எங்கள் சரிபார்க்கப்பட்ட சட்டத் தரவுத்தளத்தில் இந்த குறிப்பிட்ட கேள்விக்கான நேரடி சட்டப் பிரிவு தற்போது இல்லை.**\n\n"
                "தவறான தகவல்களைத் தவிர்க்க, லீகல்சாதி கற்பனையான சட்டப் பிரிவுகளை உருவாக்காது.\n\n"
                "**பரிந்துரைக்கப்படும் அதிகாரப்பூர்வ அடுத்த படிகள்:**\n"
                "1. **இலவச சட்ட உதவி:** தேசிய சட்ட சேவைகள் ஆணையத்தின் (NALSA) 24x7 இலவச உதவி எண் **15100** ஐ அழைக்கவும்.\n"
                "2. **வழக்கறிஞர் ஆலோசனை:** மாவட்ட சட்ட சேவைகள் ஆணையத்தை (DLSA) அல்லது தகுதியான வழக்கறிஞரை அணுகவும்.\n"
                "3. **அதிகாரப்பூர்வ தளம்:** நீதித் துறையின் அதிகாரப்பூர்வ தளத்தைப் பார்வையிடவும்: [doj.gov.in](https://doj.gov.in)."
            )
        elif target_lang == "te":
            return (
                "### ⚠️ చట్టపరమైన నోటీసు: ఈ అంశం డేటాబేస్‌లో కవర్ కాలేదు\n\n"
                "**మా ధృవీకరించబడిన చట్టపరమైన డేటాబేస్‌లో ఈ ప్రశ్నకు సంబంధించిన నిర్దిష్ట చట్టం లేదా సెక్షన్ అందుబాటులో లేదు.**\n\n"
                "తప్పుదారి పట్టించే సమాచారాన్ని నివారించడానికి లీగల్‌సాథి కల్పిత చట్టాలు లేదా సెక్షన్లను సృష్టించదు.\n\n"
                "**సిఫార్సు చేయబడిన అధికారిక తదుపరి చర్యలు:**\n"
                "1. **ఉచిత న్యాయ సహాయం:** జాతీయ న్యాయ సేవల ప్రాధికార సంస్థ (NALSA) టోల్-ఫ్రీ నంబర్ **15100** ను సంప్రదించండి.\n"
                "2. **న్యాయవాది సలహా:** మీ జిల్లా న్యాయ సేవల ప్రాధికార సంస్థ (DLSA) లేదా అర్హత కలిగిన న్యాయవాదిని సంప్రదించండి.\n"
                "3. **అధికారిక పోర్టల్:** న్యాయ శాఖ అధికారిక వెబ్‌సైట్ [doj.gov.in](https://doj.gov.in) ను సందర్శించండి."
            )
        elif target_lang == "bn":
            return (
                "### ⚠️ আইনি তথ্য বিজ্ঞপ্তি: এই বিষয়টি ডাটাবেসে নেই\n\n"
                "**আমাদের যাচাইকৃত বিধিবদ্ধ ডাটাবেসে এই নির্দিষ্ট প্রশ্নের সাথে সম্পর্কিত কোনো আইন বা ধারা পাওয়া যায়নি।**\n\n"
                "ভুল তথ্য রোধ করতে লিগ্যালসাথী কোনো কাল্পনিক আইন বা ধারা তৈরি করে না।\n\n"
                "**প্রস্তাবিত অফিসিয়াল পদক্ষেপ:**\n"
                "1. **বিনামূল্যে আইনি সহায়তা:** জাতীয় আইনি পরিষেবা কর্তৃপক্ষের (NALSA) টোল-ফ্রি হেল্পলাইন **15100** এ যোগাযোগ করুন।\n"
                "2. **আইনজীবীর পরামর্শ:** নিকটস্থ জেলা আইনি পরিষেবা কর্তৃপক্ষ (DLSA) বা যোগ্য আইনজীবীর পরামর্শ নিন।\n"
                "3. **অফিসিয়াল পোর্টাল:** আইন ও বিচার বিভাগের অফিসিয়াল পোর্টাল [doj.gov.in](https://doj.gov.in) দেখুন।"
            )
        elif target_lang == "mr":
            return (
                "### ⚠️ कायदेशीर माहिती सूचना: हा विषय डेटाबेसमध्ये समाविष्ट नाही\n\n"
                "**आमच्या सत्यापित वैधानिक डेटाबेसमध्ये या विशिष्ट प्रश्नाशी संबंधित कोणताही विशिष्ट कायदा किंवा कलम उपलब्ध नाही.**\n\n"
                "चुकीची माहिती टाळण्यासाठी लीगलसाथी कोणतेही काल्पनिक कलम किंवा कायदे तयार करत नाही.\n\n"
                "**शिफारस केलेली पुढील पावले:**\n"
                "1. **मोफत कायदेशीर मदत:** राष्ट्रीय विधी सेवा प्राधिकरणाच्या (NALSA) २४x७ हेल्पलाइन **15100** वर संपर्क साधा.\n"
                "2. **वकिलांचा सल्ला:** आपल्या जिल्ह्यातील जिल्हा विधी सेवा प्राधिकरण (DLSA) किंवा पात्र वकिलांशी संपर्क साधा.\n"
                "3. **अधिकृत पोर्टल:** न्याय विभागाचे अधिकृत पोर्टल [doj.gov.in](https://doj.gov.in) पहा."
            )
        elif target_lang == "gu":
            return (
                "### ⚠️ કાનૂની માહિતી સૂચના: આ વિષય ડેટાબેઝમાં સામેલ નથી\n\n"
                "**અમારા ચકાસાયેલ કાનૂની ડેટાબેઝમાં આ ચોક્કસ પ્રશ્ન માટે કોઈ કાનૂની કલમ ઉપલબ્ધ નથી.**\n\n"
                "ખોટી માહિતીથી બચવા માટે, લીગલસાથી કાલ્પનિક કલમો કે કાયદાઓ બનાવતું નથી.\n\n"
                "**યોગ્ય અને ચકાસાયેલ પગલાં:**\n"
                "1. **મફત સરકારી કાનૂની સહાય:** રાષ્ટ્રીય કાનૂની સેવા સત્તામંડળ (NALSA) ની 24x7 હેલ્પલાઇન **15100** પર સંપર્ક કરો.\n"
                "2. **વકીલ પરામર્શ:** તમારા જિલ્લા કાનૂની સેવા સત્તામંડળ (DLSA) અથવા યોગ્ય વકીલની સલાહ લો.\n"
                "3. **ન્યાય વિભાગ પોર્ટલ:** સત્તાવાર વેબસાઇટ [doj.gov.in](https://doj.gov.in) ની મુલાકાત લો."
            )
        elif target_lang == "ml":
            return (
                "### ⚠️ നിയമ വിവര അറിയിപ്പ്: ഈ വിഷയം ഡാറ്റാബേസിൽ ലഭ്യമല്ല\n\n"
                "**ഞങ്ങളുടെ പരിശോധിച്ച നിയമപരമായ ഡാറ്റാബേസിൽ ഈ നിർദ്ദിഷ്ട സാഹചര്യത്തിന് പ്രസക്തമായ വകുപ്പുകൾ ലഭ്യമല്ല.**\n\n"
                "തെറ്റായ വിവരങ്ങൾ ഒഴിവാക്കാൻ ലീഗൽസാഥി സാങ്കൽപ്പിക നിയമങ്ങളോ വകുപ്പുകളോ സൃഷ്ടിക്കുന്നില്ല.\n\n"
                "**ശുപാർശ ചെയ്യുന്ന ഔദ്യോഗിക തുടർനടപടികൾ:**\n"
                "1. **സൗജന്യ നിയമസഹായം:** ദേശീയ നിയമ സേവന അതോറിറ്റിയുടെ (NALSA) 24x7 ഹെൽപ്പ് ലൈനായ **15100** ൽ ബന്ധപ്പെടുക.\n"
                "2. **അഭിഭാഷക ഉപദേശം:** ജില്ലാ ലീഗൽ സർവീസസ് അതോറിറ്റിയെയോ (DLSA) യോഗ്യനായ ഒരു അഭിഭാഷകനെയോ സമീപിക്കുക.\n"
                "3. **ഔദ്യോഗിക പോർട്ടൽ:** നിയമ വകുപ്പിന്റെ ഔദ്യോഗിക വെബ്സൈറ്റ് [doj.gov.in](https://doj.gov.in) സന്ദർശിക്കുക."
            )
        elif target_lang == "pa":
            return (
                "### ⚠️ ਕਾਨੂੰਨੀ ਜਾਣਕਾਰੀ ਨੋਟਿਸ: ਇਹ ਵਿਸ਼ਾ ਡੇਟਾਬੇਸ ਵਿੱਚ ਸ਼ਾਮਲ ਨਹੀਂ ਹੈ\n\n"
                "**ਸਾਡੇ ਪ੍ਰਮਾਣਿਤ ਕਾਨੂੰਨੀ ਡੇਟਾਬੇਸ ਵਿੱਚ ਇਸ ਵਿਸ਼ੇਸ਼ ਸਵਾਲ ਲਈ ਕੋਈ ਧਾਰਾ ਉਪਲਬਧ ਨਹੀਂ ਹੈ।**\n\n"
                "ਗਲਤ ਜਾਣਕਾਰੀ ਤੋਂ ਬਚਣ ਲਈ, ਲੀਗਲਸਾਥੀ ਕੋਈ ਮਨਘੜਤ ਧਾਰਾਵਾਂ ਜਾਂ ਕਾਨੂੰਨ ਪੈਦਾ ਨਹੀਂ ਕਰਦਾ।\n\n"
                "**ਸਹੀ ਅਤੇ ਅਧਿਕਾਰਤ ਕਦਮ:**\n"
                "1. **ਮੁਫ਼ਤ ਸਰਕਾਰੀ ਕਾਨੂੰਨੀ ਸਹਾਇਤਾ:** ਰਾਸ਼ਟਰੀ ਕਾਨੂੰਨੀ ਸੇਵਾਵਾਂ ਅਥਾਰਟੀ (NALSA) ਦੀ 24x7 ਹੈਲਪਲਾਈਨ **15100** 'ਤੇ ਸੰਪਰਕ ਕਰੋ।\n"
                "2. **ਵਕੀਲ ਸਲਾਹ:** ਆਪਣੇ ਜ਼ਿਲ੍ਹਾ ਕਾਨੂੰਨੀ ਸੇਵਾਵਾਂ ਅਥਾਰਟੀ (DLSA) ਜਾਂ ਯੋਗ ਵਕੀਲ ਨਾਲ ਸਲਾਹ ਕਰੋ।\n"
                "3. **ਨਿਆਂ ਵਿਭਾਗ ਪੋਰਟਲ:** ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ [doj.gov.in](https://doj.gov.in) ਦੇਖੋ।"
            )
        elif target_lang == "or":
            return (
                "### ⚠️ ଆଇନଗତ ସୂଚନା ନୋଟିସ୍: ଏହି ବିଷୟ ଡାଟାବେସରେ ଅନ୍ତର୍ଭୁକ୍ତ ନୁହେଁ\n\n"
                "**ଆମର ଯାଞ୍ଚ ହୋଇଥିବା ଆଇନଗତ ଡାଟାବେସରେ ଏହି ନିର୍ଦ୍ଦିଷ୍ଟ ପରିସ୍ଥିତି ପାଇଁ କୌଣସି ଧାରା ଉପଲବ୍ଧ ନାହିଁ।**\n\n"
                "ଭୁଲ୍ ସୂଚନା ରୋକିବା ପାଇଁ ଲିଗାଲସାଥୀ କୌଣସି କାଳ୍ପନିକ ଆଇନ ବା ଧାରା ତିଆରି କରେ ନାହିଁ।\n\n"
                "**ସୁପାରିଶ କରାଯାଇଥିବା ସରକାରୀ ପଦକ୍ଷେପ:**\n"
                "1. **ମାଗଣା ଆଇନଗତ ସହାୟତା:** ଜାତୀୟ ଆଇନ ସେବା ପ୍ରାଧିକରଣ (NALSA) ର 24x7 ହେଲ୍ପଲାଇନ୍ **15100** ରେ ଯୋଗାଯୋଗ କରନ୍ତୁ।\n"
                "2. **ଆଇନଜୀବୀ ପରାମର୍ଶ:** ନିକଟସ୍ଥ ଜିଲ୍ଲା ଆଇନ ସେବା ପ୍ରାଧିକରଣ (DLSA) ବା ଯୋଗ୍ୟ ଓକିଲଙ୍କ ପରାମର୍ଶ ନିଅନ୍ତୁ।\n"
                "3. **ଅଫିସିଆଲ୍ ପୋର୍ଟାଲ୍:** ଆଇନ ବିଭାଗର ଅଫିସିଆଲ୍ ପୋର୍ଟାଲ୍ [doj.gov.in](https://doj.gov.in) ପରିଦର୍ଶନ କରନ୍ତୁ।"
            )

        return (
            "### ⚠️ Legal Knowledge Base Notice: Topic Not Covered\n\n"
            "**The verified legal knowledge base does not contain a specific statutory record covering this scenario.**\n\n"
            "To prevent legal hallucinations, LegalSaathi does not invent hypothetical section numbers, fabricated acts, or unverified legal rules.\n\n"
            "**Recommended Official Next Steps:**\n"
            "1. **Free Legal Representation:** Contact the National Legal Services Authority (NALSA) 24x7 National Helpline at **15100** for free advocate assistance under the Legal Services Authorities Act, 1987.\n"
            "2. **District Legal Services Authority (DLSA):** Visit the nearest District Court complex to apply for free legal counsel if eligible.\n"
            "3. **Department of Justice Portal:** Access official central legislations and public portals directly at [indiacode.nic.in](https://www.indiacode.nic.in) or [doj.gov.in](https://doj.gov.in)."
        )

    def _create_fallback_response(
        self,
        query: str,
        retrieved_sources: List[LegalRecord],
        target_lang: str,
        temporal_warning: Optional[str] = None,
        jurisdiction_state: Optional[str] = "National",
        incident_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Creates an authentic grounded explanation with citations beside each claim."""
        top = retrieved_sources[0]
        claim_citations = self._build_claim_citations(retrieved_sources)

        warning_block = f"\n> {temporal_warning}\n\n" if temporal_warning else ""

        if target_lang == "hi":
            explanation = top.simplified_explanation_hi or top.simplified_explanation
            answer = (
                f"### {top.title}\n\n"
                f"{warning_block}"
                f"**लागू कानून व धारा:** {top.act_name} — {top.section_number}\n\n"
                f"**दावा व कानूनी अधिकार:**\n"
                f"{explanation}\n\n"
                f"📌 *सत्यापित संदर्भ:* [{top.act_name}, {top.section_number} | लागू तिथि: {top.effective_date} | स्रोत: {top.official_source_url}]\n\n"
                f"**प्रावधान की प्रयोज्यता (Applicability):**\n"
                f"{top.applicability}\n\n"
                f"**प्रमुख कदम व समाधान:**\n"
                f"1. आधिकारिक स्रोत: **{top.official_source_name}** ([{top.official_source_url}]({top.official_source_url})) पर कानून का आधिकारिक पाठ देखें।\n"
                f"2. आवश्यक सभी साक्ष्य (रसीद, पत्राचार, फोटो) सुरक्षित रखें।\n"
                f"3. आपात स्थिति या मुफ्त विधिक सहायता के लिए **15100** (NALSA) पर संपर्क करें।"
            )
        elif target_lang == "kn":
            explanation = top.simplified_explanation_kn or top.simplified_explanation
            answer = (
                f"### {top.title}\n\n"
                f"{warning_block}"
                f"**ಅನ್ವಯವಾಗುವ ಕಾಯ್ದೆ ಮತ್ತು ಸೆಕ್ಷನ್:** {top.act_name} — {top.section_number}\n\n"
                f"**ಹಕ್ಕು ಮತ್ತು ಪರಿಹಾರ ವಿವರಣೆ:**\n"
                f"{explanation}\n\n"
                f"📌 *ಪರಿಶೀಲಿತ ಉಲ್ಲೇಖ:* [{top.act_name}, {top.section_number} | ಜಾರಿಯಾದ ದಿನಾಂಕ: {top.effective_date} | ಮೂಲ: {top.official_source_url}]\n\n"
                f"**ಕಾಯ್ದೆಯ ಅನ್ವಯಿಸುವಿಕೆ (Applicability):**\n"
                f"{top.applicability}\n\n"
                f"**ಮುಖ್ಯ ಕ್ರಮಗಳು:**\n"
                f"1. ಕಾಯ್ದೆಯ ಅಧಿಕೃತ ಪಠ್ಯವನ್ನು **{top.official_source_name}** ([{top.official_source_url}]({top.official_source_url})) ನಲ್ಲಿ ವೀಕ್ಷಿಸಿ.\n"
                f"2. ಎಲ್ಲಾ ದಾಖಲೆಗಳು, ರಸೀದಿಗಳು ಮತ್ತು ಸಾಕ್ಷ್ಯಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿರಿಸಿಕೊಳ್ಳಿ.\n"
                f"3. ಉಚಿತ ಕಾನೂನು ನೆರವಿಗಾಗಿ ರಾಷ್ಟ್ರೀಯ ಸಹಾಯವಾಣಿ **15100** (NALSA) ಸಂಪರ್ಕಿಸಿ."
            )
        else:
            answer = (
                f"### {top.title}\n\n"
                f"{warning_block}"
                f"**Governing Law & Section:** {top.act_name} — {top.section_number}\n\n"
                f"**Key Rights & Legal Claim:**\n"
                f"{top.simplified_explanation}\n\n"
                f"📌 *Statutory Citation:* [Act: {top.act_name} | Sec: {top.section_number} | In Effect Since: {top.effective_date} | Applies To: {top.applicability} | Source: {top.official_source_url}]\n\n"
                f"**Applicability & Temporal Scope:**\n"
                f"{top.applicability}\n\n"
                f"**Actionable Next Steps:**\n"
                f"1. Review the primary statutory notification at [{top.official_source_name}]({top.official_source_url}).\n"
                f"2. Preserve all transaction records, receipts, written notices, and evidence.\n"
                f"3. For free court representation under the Legal Services Authorities Act, call NALSA Helpline **15100**."
            )
            if target_lang != "en":
                try:
                    translated = translation_service.translate_text(answer, target_lang=target_lang)
                    if translation_service.answer_matches_language(translated, target_lang):
                        answer = translated
                except Exception as e:
                    logger.warning("Failed to translate fallback answer into %s: %s", target_lang, e)

        return {
            "answer": answer,
            "provider": f"{self.default_provider} (Grounded Knowledge Base)",
            "model": "grounded-kb-synthesizer",
            "knowledge_covered": True,
            "claim_citations": claim_citations,
            "temporal_warning": temporal_warning,
            "fallback_used": True
        }


ai_service = AIService()
