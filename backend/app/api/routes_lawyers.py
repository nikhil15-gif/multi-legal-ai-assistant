"""
FastAPI router for Lawyers Directory and Advocate Consultations.
"""

from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services.lawyers_service import (
    list_lawyers,
    get_lawyer_by_id,
    book_consultation
)

router = APIRouter(prefix="/api/lawyers", tags=["Lawyers & Advocates Directory"])


class ConsultationBookingRequest(BaseModel):
    lawyer_id: str = Field(..., description="ID of the lawyer/advocate")
    lawyer_name: Optional[str] = None
    citizen_name: str = Field(..., min_length=2, max_length=100)
    citizen_phone: str = Field(..., min_length=7, max_length=20)
    citizen_email: Optional[str] = None
    preferred_date: str = Field(..., description="YYYY-MM-DD or preferred timeframe")
    preferred_mode: str = Field("Phone Call", description="In-Person / Phone Call / Video Call")
    case_summary: str = Field(..., min_length=5, max_length=2000)
    urgency: str = Field("Normal", description="Normal / Urgent / Emergency")


@router.get("")
def get_lawyers(
    q: Optional[str] = Query(None, description="Search keyword"),
    specialization: Optional[str] = Query(None, description="Specialization filter"),
    city: Optional[str] = Query(None, description="City filter"),
    court: Optional[str] = Query(None, description="Court filter"),
    language: Optional[str] = Query(None, description="Language filter"),
    legal_aid: Optional[bool] = Query(False, description="Filter only NALSA/DLSA legal aid counsels")
):
    """Retrieve verified lawyers directory with optional filters."""
    return list_lawyers(
        query=q,
        specialization=specialization,
        city=city,
        court=court,
        language=language,
        legal_aid_only=bool(legal_aid)
    )


@router.get("/{lawyer_id}")
def get_lawyer_details(lawyer_id: str):
    """Retrieve details for a specific lawyer."""
    lawyer = get_lawyer_by_id(lawyer_id)
    if not lawyer:
        raise HTTPException(status_code=404, detail=f"Lawyer '{lawyer_id}' not found")
    return lawyer


@router.post("/consultation")
def create_consultation(booking: ConsultationBookingRequest):
    """Book a legal consultation appointment with an advocate."""
    try:
        result = book_consultation(booking.dict())
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to book consultation: {str(exc)}")
