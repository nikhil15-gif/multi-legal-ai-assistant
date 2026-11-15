"""
Document Upload, OCR, and Document QA API Router for LegalSaathi AI.
Upgraded with local PII redaction, immediate and automatic deletion controls,
and local privacy guarantee.
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.models.schemas import (
    DocumentUploadResponse,
    DocumentAskRequest,
    DocumentAskResponse,
    DocumentSummarizeRequest,
    DocumentSummarizeResponse,
    DocumentDeleteResponse
)
from app.services.document_service import document_service
from app.utils.logger import logger

router = APIRouter(prefix="/api/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    redact_pii: bool = Form(True)
):
    """
    Accepts PDF, TXT, PNG, JPG, or JPEG file.
    1. Extracts text via PyMuPDF or Tesseract OCR.
    2. Sanitizes against prompt injections.
    3. Redacts Indian & international PII (Aadhaar, PAN, phone, email, bank details) locally in RAM.
    4. Indexes text in-memory with automatic 60-minute TTL expiration.
    5. Returns preview and local privacy processing notice.
    """
    try:
        content = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read uploaded file: {str(e)}")

    result = document_service.process_upload(
        filename=file.filename,
        content=content,
        redact_sensitive_pii=redact_pii
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Document processing failed."))

    return DocumentUploadResponse(
        doc_id=result["doc_id"],
        filename=result["filename"],
        file_type=result["file_type"],
        page_count=result["page_count"],
        extracted_length=result["extracted_length"],
        preview_text=result["preview_text"],
        ocr_used=result["ocr_used"],
        status="ready",
        message=result["message"],
        pii_redacted=result.get("pii_redacted", True),
        pii_redacted_count=result.get("pii_redacted_count", 0),
        pii_types_detected=result.get("pii_types_detected", []),
        privacy_notice=result.get("privacy_notice", ""),
        retention_ttl_minutes=result.get("retention_ttl_minutes", 60)
    )


@router.post("/ask", response_model=DocumentAskResponse)
async def ask_document_question(request: DocumentAskRequest):
    """
    Answers a question strictly grounded in the uploaded document.
    Optional purge_after_answer=True immediately destroys document from memory after answering.
    """
    result = document_service.ask_document(
        doc_id=request.doc_id,
        question=request.question,
        language=request.language or "auto",
        purge_after=request.purge_after_answer or False,
        provider=request.ai_provider or "auto"
    )

    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("error", "Question processing failed."))

    return DocumentAskResponse(
        doc_id=result["doc_id"],
        question=result["question"],
        answer=result["answer"],
        language=result["language"],
        relevant_excerpts=result["relevant_excerpts"],
        legal_terms_explained=result["legal_terms_explained"],
        document_purged=result.get("document_purged", False),
        ai_provider=result.get("ai_provider", "ollama"),
        model_used=result.get("model_used")
    )


@router.post("/summarize", response_model=DocumentSummarizeResponse)
async def summarize_document(request: DocumentSummarizeRequest):
    """
    Generates plain-language legal contract summary, key obligations, and cautions.
    Optional purge_after_summary=True immediately destroys document from memory.
    """
    result = document_service.summarize_document(
        doc_id=request.doc_id,
        language=request.language or "en",
        purge_after=request.purge_after_summary or False
    )

    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("error", "Summarization failed."))

    return DocumentSummarizeResponse(
        doc_id=result["doc_id"],
        summary=result["summary"],
        document_nature=result["document_nature"],
        parties_involved=result.get("parties_involved", []),
        key_obligations=result["key_obligations"],
        potential_risks_or_cautions=result["potential_risks_or_cautions"],
        language=result["language"],
        document_purged=result.get("document_purged", False)
    )


@router.delete("/{doc_id}", response_model=DocumentDeleteResponse)
async def delete_document(doc_id: str):
    """
    Explicitly and permanently purges an uploaded document from memory.
    """
    deleted = document_service.delete_document(doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Document '{doc_id}' not found or already purged.")

    return DocumentDeleteResponse(
        doc_id=doc_id,
        success=True,
        message=f"Document '{doc_id}' has been permanently purged from server memory."
    )
