"""
Feedback & Review API Router for LegalSaathi AI.
Provides citizen review submission, retrieval, and statistics backed by persistent SQLite storage.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.models.schemas import (
    FeedbackCreateRequest,
    FeedbackItem,
    FeedbackListResponse
)
from app.services.feedback_db import feedback_db
from app.utils.text_helpers import sanitize_user_text
from app.utils.logger import logger

router = APIRouter(prefix="/api/feedback", tags=["Feedback & Reviews"])

FEEDBACK_CATEGORIES = [
    "General Feedback",
    "Legal Accuracy",
    "Response Speed",
    "Language & Translation",
    "Document Analysis",
    "Privacy & PII Protection",
    "Feature Request",
    "Bug Report"
]


@router.post("", response_model=FeedbackItem)
async def submit_feedback(request: FeedbackCreateRequest):
    """
    Submits a new citizen feedback review and stores it in the persistent SQLite database.
    """
    sanitized_comment = sanitize_user_text(request.comment)
    if not sanitized_comment or len(sanitized_comment) < 2:
        raise HTTPException(status_code=400, detail="Feedback comment cannot be empty.")

    sanitized_name = sanitize_user_text(request.user_name or "Anonymous Citizen")

    review = feedback_db.add_feedback(
        rating=request.rating,
        category=request.category if request.category in FEEDBACK_CATEGORIES else "General Feedback",
        comment=sanitized_comment,
        user_name=sanitized_name,
        user_email=request.user_email,
        language=request.language or "en",
        provider_used=request.provider_used or "auto"
    )

    return FeedbackItem(**review)


@router.get("", response_model=FeedbackListResponse)
async def get_feedback_list(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    category: Optional[str] = Query(None)
):
    """
    Retrieves stored feedback reviews, pagination details, and rating distributions.
    """
    records, total_count, avg_rating = feedback_db.list_feedback(
        limit=limit,
        offset=offset,
        category=category
    )
    stats = feedback_db.get_stats()

    return FeedbackListResponse(
        reviews=[FeedbackItem(**r) for r in records],
        total_reviews=total_count,
        average_rating=avg_rating,
        rating_distribution=stats["rating_distribution"]
    )


@router.get("/categories", response_model=List[str])
async def get_feedback_categories():
    """
    Returns the supported review categories.
    """
    return FEEDBACK_CATEGORIES


@router.delete("/{feedback_id}")
async def delete_feedback_review(feedback_id: int):
    """
    Deletes a feedback review by ID.
    """
    success = feedback_db.delete_feedback(feedback_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Feedback ID {feedback_id} not found.")
    return {"success": True, "message": f"Feedback #{feedback_id} deleted successfully."}
