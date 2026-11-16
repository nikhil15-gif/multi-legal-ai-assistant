"""
Chat and Legal Q&A API Router for LegalSaathi AI.
Enhanced with claim-level citations, jurisdiction tracking, and temporal validity checks.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse, SourceCitation
from app.services.legal_retrieval import legal_retrieval_service
from app.services.translation_service import translation_service
from app.services.ai_service import ai_service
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

    # 1. Resolve language
    target_lang, detected_lang = translation_service.resolve_language(
        request.language if not request.auto_detect or request.language != "auto" else None,
        sanitized_query
    )

    # 2. Check emergency
    emergency_contact = detect_emergency(sanitized_query)

    # 3. Retrieve relevant legal records with Hybrid + Reranker
    scored_records = legal_retrieval_service.retrieve(
        query=sanitized_query,
        top_k=3,
        retrieval_mode=request.retrieval_mode or "hybrid",
        jurisdiction_state=request.jurisdiction_state or "National",
        incident_date=request.incident_date
    )

    # Cross-lingual retrieval fallback for regional languages (ta, te, bn, mr, etc.)
    if not scored_records and target_lang not in ("en", "auto"):
        translated_query = translation_service.translate_text(sanitized_query, target_lang="en", source_lang=target_lang)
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

    # 4. Generate AI response with claim-level citations
    generation = ai_service.generate_legal_answer(
        query=sanitized_query,
        retrieved_sources=retrieved_records,
        target_lang=target_lang,
        jurisdiction_state=request.jurisdiction_state or "National",
        incident_date=request.incident_date,
        provider=request.ai_provider or "auto"
    )

    # 5. Follow up questions
    follow_ups = translation_service.get_follow_up_questions(target_lang)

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
        latency_seconds=generation.get("latency_seconds")
    )
