"""
Pydantic schemas and data models for LegalSaathi AI.
Enhanced with claim-level citations, jurisdiction tracking, temporal validity,
hybrid retrieval comparison, PII protection, and statutory version registry.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant' or 'system'")
    content: str = Field(..., description="Message text")
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Legal question asked by user")
    language: Optional[str] = Field("auto", description="'en', 'hi', 'kn', or 'auto'")
    history: Optional[List[ChatMessage]] = Field(default_factory=list, description="Recent conversation turns")
    auto_detect: Optional[bool] = True
    jurisdiction_state: Optional[str] = Field("National", description="Indian state or 'National'")
    incident_date: Optional[str] = Field(None, description="ISO date YYYY-MM-DD or textual date of the incident")
    retrieval_mode: Optional[str] = Field("hybrid", description="'hybrid', 'tfidf', or 'semantic'")
    ai_provider: Optional[str] = Field("auto", description="'auto', 'gemini', 'ollama', 'dual', 'claude', or 'openai'")


class ClaimCitation(BaseModel):
    claim_id: int
    claim_text: str
    act_name: str
    section_number: str
    official_source_url: str
    effective_date: str
    applicability: str
    temporal_status: str = "In Force"


class SourceCitation(BaseModel):
    document_id: str
    title: str
    legal_category: str
    act_name: str
    section_number: str
    provision_title: str
    official_source_name: str
    official_source_url: str
    relevant_text: str
    verification_status: str
    score: Optional[float] = None
    statute_version: Optional[str] = "2024.1"
    effective_date: Optional[str] = None
    applicability: Optional[str] = None
    temporal_validity: Optional[str] = "Current Law"
    jurisdiction_match: Optional[str] = "National Applicable"
    state_jurisdiction: Optional[str] = "National"


class EmergencyContact(BaseModel):
    is_emergency: bool = False
    title: Optional[str] = None
    helplines: Optional[Dict[str, str]] = None
    guidance: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    language: str
    detected_language: str
    sources: List[SourceCitation]
    claim_citations: List[ClaimCitation] = Field(default_factory=list)
    follow_up_questions: List[str]
    ai_provider: str
    model_used: str
    disclaimer: str
    emergency_contact: Optional[EmergencyContact] = None
    knowledge_covered: bool = True
    jurisdiction_state: Optional[str] = "National"
    incident_date: Optional[str] = None
    temporal_warning: Optional[str] = None
    retrieval_mode_used: Optional[str] = "hybrid"
    latency_seconds: Optional[float] = None
    cached: Optional[bool] = False
    cache_hit_type: Optional[str] = None
    native_script_query: Optional[str] = None


class AmendmentRecord(BaseModel):
    date: str
    gazette_notification: Optional[str] = None
    description: str


class LegalRecord(BaseModel):
    document_id: str
    title: str
    legal_category: str
    jurisdiction: str
    act_name: str
    section_number: str
    provision_title: str
    simplified_explanation: str
    simplified_explanation_hi: Optional[str] = None
    simplified_explanation_kn: Optional[str] = None
    source_text: str
    official_source_name: str
    official_source_url: str
    effective_date: Optional[str] = None
    last_verified_date: Optional[str] = None
    verification_status: str
    keywords: Optional[List[str]] = []
    statute_version: Optional[str] = "2024.1"
    applicability: Optional[str] = None
    repealed_by_or_replaces: Optional[str] = None
    amendment_history: Optional[List[Dict[str, str]]] = []
    state_jurisdiction: Optional[str] = "National"
    verified_by: Optional[str] = "LegalSaathi Statutory Board"


class LegalSearchResponse(BaseModel):
    results: List[LegalRecord]
    total: int
    query: str
    category: Optional[str] = None


class RetrievalComparisonResult(BaseModel):
    approach: str
    doc_id: str
    title: str
    act_name: str
    section_number: str
    score: float
    rank: int


class RetrievalComparisonResponse(BaseModel):
    query: str
    jurisdiction: str
    tfidf_results: List[RetrievalComparisonResult]
    semantic_results: List[RetrievalComparisonResult]
    hybrid_results: List[RetrievalComparisonResult]
    explanation: str


class DocumentUploadResponse(BaseModel):
    doc_id: str
    filename: str
    file_type: str
    page_count: int
    extracted_length: int
    preview_text: str
    ocr_used: bool
    status: str
    message: str
    pii_redacted: bool = False
    pii_redacted_count: int = 0
    pii_types_detected: List[str] = []
    privacy_notice: str
    retention_ttl_minutes: int = 60


class DocumentAskRequest(BaseModel):
    doc_id: str
    question: str = Field(..., min_length=1)
    language: Optional[str] = "auto"
    purge_after_answer: Optional[bool] = False
    ai_provider: Optional[str] = Field("auto", description="'auto', 'gemini', 'ollama'")


class DocumentAskResponse(BaseModel):
    doc_id: str
    question: str
    answer: str
    language: str
    relevant_excerpts: List[str]
    legal_terms_explained: List[Dict[str, str]] = []
    document_purged: bool = False
    ai_provider: Optional[str] = "ollama"
    model_used: Optional[str] = None


class DocumentSummarizeRequest(BaseModel):
    doc_id: str
    language: Optional[str] = "en"
    purge_after_summary: Optional[bool] = False


class DocumentSummarizeResponse(BaseModel):
    doc_id: str
    summary: str
    document_nature: str
    parties_involved: List[str] = []
    key_obligations: List[str]
    potential_risks_or_cautions: List[str]
    language: str
    document_purged: bool = False


class DocumentDeleteResponse(BaseModel):
    doc_id: str
    success: bool
    message: str


class StatuteSourceEntry(BaseModel):
    statute_id: str
    act_name: str
    short_title: str
    canonical_source_url: str
    official_source_name: str
    current_version: str
    effective_date: str
    last_verified_date: str
    jurisdiction: str
    state_jurisdiction: str
    repealed_predecessors: Optional[str] = None
    amendment_count: int = 0
    verification_status: str
    verified_by: str


class StatuteUpdateAuditRequest(BaseModel):
    statute_id: str
    new_version: str
    effective_date: str
    official_source_url: str
    amendment_note: str
    verified_by: str


class AIStatusResponse(BaseModel):
    provider: str
    ollama_reachable: bool
    target_model_installed: bool
    ollama_models: List[str]
    active_model: str
    is_ready: bool
    message: str
    speech_provider: str
    speech_model: str
    speech_ready: bool
    speech_message: str
    optional_providers: Dict[str, bool]
    gemini_configured: Optional[bool] = False
    gemini_reachable: Optional[bool] = False
    gemini_model: Optional[str] = "gemini-3-flash-preview"
    gemini_latency_ms: Optional[float] = None
    available_providers: Optional[List[str]] = ["ollama", "gemini"]


class LanguageItem(BaseModel):
    code: str
    name: str
    native_name: str


class FeedbackCreateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="Star rating between 1 and 5")
    category: str = Field("General Feedback", description="Category of feedback")
    comment: str = Field(..., min_length=2, max_length=2000, description="Feedback comment")
    user_name: Optional[str] = Field("Anonymous Citizen", max_length=100)
    user_email: Optional[str] = Field(None, max_length=150)
    language: Optional[str] = Field("en")
    provider_used: Optional[str] = Field("auto")


class FeedbackItem(BaseModel):
    id: int
    rating: int
    category: str
    comment: str
    user_name: str
    user_email: Optional[str] = None
    language: str
    provider_used: str
    created_at: str


class FeedbackListResponse(BaseModel):
    reviews: List[FeedbackItem]
    total_reviews: int
    average_rating: float
    rating_distribution: Dict[int, int]


class LawyerItem(BaseModel):
    id: str
    name: str
    title: str
    bar_council_id: str
    state_bar: str
    experience_years: int
    court_of_practice: str
    city: str
    state: str
    specializations: List[str]
    languages: List[str]
    phone: str
    email: str
    office_address: str
    rating: float
    cases_handled: int
    consultation_fee: str
    is_legal_aid: bool
    consultation_modes: List[str]
    bio: str
    availability: str


class LawyerListResponse(BaseModel):
    lawyers: List[LawyerItem]
    total: int
    available_cities: List[str]
    available_specializations: List[str]
