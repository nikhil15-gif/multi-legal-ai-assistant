"""
Legal Knowledge Base API Router for LegalSaathi AI.
Enhanced with statute source version registry, dynamic source update process,
and retrieval comparison endpoint.
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query
from app.models.schemas import (
    LegalRecord,
    LegalSearchResponse,
    StatuteSourceEntry,
    StatuteUpdateAuditRequest,
    RetrievalComparisonResponse
)
from app.services.legal_retrieval import legal_retrieval_service
from app.services.source_registry import source_registry_service

router = APIRouter(prefix="/api/legal", tags=["Legal Knowledge"])


@router.get("/categories", response_model=List[str])
async def get_legal_categories():
    """Returns available legal categories in the curated knowledge base."""
    return legal_retrieval_service.get_all_categories()


@router.get("/search", response_model=LegalSearchResponse)
async def search_legal_knowledge(
    q: Optional[str] = Query(None, description="Search query"),
    category: Optional[str] = Query(None, description="Category filter"),
    jurisdiction: Optional[str] = Query("National", description="Jurisdiction filter")
):
    """Searches the Indian legal knowledge base using hybrid retrieval."""
    if category and not q:
        records = legal_retrieval_service.search_by_category(category)
        return LegalSearchResponse(results=records, total=len(records), query="", category=category)

    if q:
        scored = legal_retrieval_service.retrieve(
            query=q,
            top_k=10,
            min_score=0.01,
            retrieval_mode="hybrid",
            jurisdiction_state=jurisdiction
        )
        records = [rec for rec, _ in scored]
        if category:
            records = [r for r in records if r.legal_category.lower() == category.lower()]
        return LegalSearchResponse(results=records, total=len(records), query=q, category=category)

    # Return all records
    records = legal_retrieval_service.records
    return LegalSearchResponse(results=records, total=len(records), query="", category=None)


@router.get("/retrieval/compare", response_model=RetrievalComparisonResponse)
async def compare_retrieval_approaches(
    q: str = Query(..., description="Query to compare across retrieval engines"),
    jurisdiction: Optional[str] = Query("National", description="Target jurisdiction state"),
    incident_date: Optional[str] = Query(None, description="Incident date (YYYY-MM-DD)")
):
    """
    Compares TF-IDF Keyword, Dense Multilingual Semantic, and Upgraded Hybrid + Reranker
    side-by-side to benchmark retrieval accuracy and scores.
    """
    comparison = legal_retrieval_service.compare_approaches(
        query=q,
        jurisdiction_state=jurisdiction,
        incident_date=incident_date,
        top_k=3
    )
    return comparison


@router.get("/sources/registry", response_model=List[StatuteSourceEntry])
async def get_statute_sources_registry():
    """
    Returns the complete registry of all verified statutes with their version,
    effective date, official source URL, and amendment counts.
    """
    return source_registry_service.get_registered_statutes()


@router.post("/sources/update")
async def update_statute_source(request: StatuteUpdateAuditRequest):
    """
    Records a source update for a statute (version bump, new amendment, revised source URL,
    or effective date) with an immutable audit entry and reindexes the knowledge base.
    """
    result = source_registry_service.update_statute_source(request)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to update statute."))
    return result


@router.get("/provisions/{document_id}", response_model=LegalRecord)
async def get_legal_provision(document_id: str):
    """Retrieves full details of a specific legal provision by ID."""
    rec = legal_retrieval_service.get_record_by_id(document_id)
    if not rec:
        raise HTTPException(status_code=404, detail=f"Legal record '{document_id}' not found.")
    return rec


@router.get("/sources/{document_id}")
async def get_source_metadata(document_id: str):
    """Returns official source metadata and verification details for a citation."""
    rec = legal_retrieval_service.get_record_by_id(document_id)
    if not rec:
        raise HTTPException(status_code=404, detail=f"Source '{document_id}' not found.")
    return {
        "document_id": rec.document_id,
        "title": rec.title,
        "act_name": rec.act_name,
        "section_number": rec.section_number,
        "official_source_name": rec.official_source_name,
        "official_source_url": rec.official_source_url,
        "verification_status": rec.verification_status,
        "effective_date": rec.effective_date,
        "statute_version": rec.statute_version,
        "applicability": rec.applicability,
        "amendment_history": rec.amendment_history,
        "last_verified_date": rec.last_verified_date
    }
