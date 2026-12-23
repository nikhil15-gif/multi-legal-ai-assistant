"""
Chat and Legal Q&A API Router for LegalSaathi AI.
Enhanced with claim-level citations, jurisdiction tracking, and temporal validity checks.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse, SourceCitation, ClaimCitation
from app.services.legal_retrieval import legal_retrieval_service
from app.services.translation_service import translation_service
from app.services.ai_service import ai_service
from app.services.cache_service import cache_service
from app.utils.emergency import detect_emergency
from app.utils.text_helpers import sanitize_user_text
from app.utils.logger import logger

router = APIRouter(prefix="/api", tags=["Chat"])

LEGAL_DISCLAIMER = (
    "This AI assistant provides general statutory legal information for citizen awareness and educational purposes only. "
    "It is not a lawyer and does not provide formal legal advice or individual court representation. "
    "Statutory applications depend on incident dates and state jurisdictions. "
    "Consult a qualified advocate or the National Legal Services Authority (NALSA 24x7 Helpline: 15100) for personal legal advice."
)


@router.post("/chat", response_model=ChatResponse)
async def process_chat(request: ChatRequest):
    """
    Main conversational endpoint:
    1. Sanitizes user input
    2. Resolves language (en / hi / kn)
    3. Scans for urgent emergencies (112, 1091, 1930)
    4. Retrieves verified legal citations via Upgraded Hybrid RAG (State & Date aware)
    5. Checks whether knowledge base covers the query (strict no-coverage detection)
    6. Generates AI answer with inline citations beside each key claim
    7. Returns response with structured citations, claims, warnings, and disclaimer
    """
    sanitized_query = sanitize_user_text(request.query)
    if not sanitized_query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    # 1. Resolve language (honors user preference when selected, auto-detects if 'auto' or when input is in Indic script)
    user_lang_pref = request.language if request.language and request.language.lower() not in ("auto", "none") else None
    target_lang, detected_lang = translation_service.resolve_language(
        user_lang_pref,
        sanitized_query
    )

    # 2. Check emergency
    emergency_contact = detect_emergency(sanitized_query)

    # 3. Cache lookup (Check exact or semantic match before RAG / AI generation)
    cached_entry = cache_service.get(
        query=sanitized_query,
        language=target_lang,
        jurisdiction=request.jurisdiction_state or "National",
        incident_date=request.incident_date
    )
    if cached_entry:
        sources_list = [
            SourceCitation(**s) if isinstance(s, dict) else s
            for s in cached_entry.get("sources", [])
        ]
        claims_list = [
            ClaimCitation(**c) if isinstance(c, dict) else c
            for c in cached_entry.get("claim_citations", [])
        ]
        return ChatResponse(
            answer=cached_entry.get("answer", ""),
            language=target_lang,
            detected_language=detected_lang,
            sources=sources_list,
            claim_citations=claims_list,
            follow_up_questions=cached_entry.get("follow_up_questions") or translation_service.get_follow_up_questions(target_lang),
            ai_provider=cached_entry.get("ai_provider", "cache"),
            model_used=f"{cached_entry.get('model_used', 'AI Engine')} (Cached)",
            disclaimer=LEGAL_DISCLAIMER,
            emergency_contact=emergency_contact,
            knowledge_covered=cached_entry.get("knowledge_covered", True),
            jurisdiction_state=request.jurisdiction_state or "National",
            incident_date=request.incident_date,
            temporal_warning=cached_entry.get("temporal_warning"),
            retrieval_mode_used=request.retrieval_mode or "hybrid",
            latency_seconds=cached_entry.get("latency_seconds", 0.001),
            cached=True,
            cache_hit_type=cached_entry.get("hit_type", "exact")
        )

    # 4. Retrieve relevant legal records with Hybrid + Reranker
    scored_records = legal_retrieval_service.retrieve(
        query=sanitized_query,
        top_k=3,
        retrieval_mode=request.retrieval_mode or "hybrid",
        jurisdiction_state=request.jurisdiction_state or "National",
        incident_date=request.incident_date
    )

    # Cross-lingual retrieval fallback: if direct query returned no records, translate to English for statutory RAG
    if not scored_records:
        translated_query = translation_service.translate_to_english(sanitized_query)
        if translated_query and translated_query.strip().lower() != sanitized_query.strip().lower():
            scored_records = legal_retrieval_service.retrieve(
                query=translated_query,
                top_k=3,
                retrieval_mode=request.retrieval_mode or "hybrid",
                jurisdiction_state=request.jurisdiction_state or "National",
                incident_date=request.incident_date
            )
    retrieved_records = [rec for rec, _ in scored_records]
    citations = legal_retrieval_service.build_citations(
        scored_records=scored_records,
        incident_date=request.incident_date,
        jurisdiction_state=request.jurisdiction_state
    )

    # 5. Generate AI response with claim-level citations
    generation = ai_service.generate_legal_answer(
        query=sanitized_query,
        retrieved_sources=retrieved_records,
        target_lang=target_lang,
        jurisdiction_state=request.jurisdiction_state or "National",
        incident_date=request.incident_date,
        provider=request.ai_provider or "auto"
    )

    # 6. Follow up questions
    follow_ups = translation_service.get_follow_up_questions(target_lang)

    # 7. Save to Cache Memory only when answer is grounded with retrieved citations
    if generation.get("answer") and citations:
        cache_service.set(
            query=sanitized_query,
            language=target_lang,
            jurisdiction=request.jurisdiction_state or "National",
            incident_date=request.incident_date,
            response_data={
                "answer": generation["answer"],
                "sources": [s.dict() if hasattr(s, "dict") else s for s in citations],
                "claim_citations": generation.get("claim_citations", []),
                "follow_up_questions": follow_ups,
                "ai_provider": generation["provider"],
                "model_used": generation["model"],
                "knowledge_covered": generation.get("knowledge_covered", bool(retrieved_records)),
                "temporal_warning": generation.get("temporal_warning"),
            }
        )

    # 8. Transliterate Romanized speech into native script if spoken in an Indian language
    native_script_query = None
    if detected_lang in ("hi", "kn", "ta", "te", "bn", "mr", "gu", "ml", "pa", "or"):
        if not translation_service.has_native_script(sanitized_query, detected_lang):
            try:
                converted = translation_service.translate_text(
                    sanitized_query, target_lang=detected_lang, source_lang="auto"
                )
                if converted and translation_service.has_native_script(converted, detected_lang):
                    native_script_query = converted
            except Exception as e:
                logger.debug("Script normalization notice: %s", e)

    return ChatResponse(
        answer=generation["answer"],
        language=target_lang,
        detected_language=detected_lang,
        sources=citations,
        claim_citations=generation.get("claim_citations", []),
        follow_up_questions=follow_ups,
        ai_provider=generation["provider"],
        model_used=generation["model"],
        disclaimer=LEGAL_DISCLAIMER,
        emergency_contact=emergency_contact,
        knowledge_covered=generation.get("knowledge_covered", bool(retrieved_records)),
        jurisdiction_state=request.jurisdiction_state or "National",
        incident_date=request.incident_date,
        temporal_warning=generation.get("temporal_warning"),
        retrieval_mode_used=request.retrieval_mode or "hybrid",
        latency_seconds=generation.get("latency_seconds"),
        cached=False,
        cache_hit_type=None,
        native_script_query=native_script_query
    )
