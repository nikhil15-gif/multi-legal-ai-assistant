"""
Test Suite for LegalSaathi AI Grounding, Retrieval, and Document Protection Enhancements.
Tests:
1. PII Redaction for Indian and international identifiers
2. Document deletion controls and privacy notices
3. Jurisdiction & incident date tracking in chat
4. Explicit no-coverage on ungrounded queries
5. Statute source registry & version updates
6. Retrieval engine comparison endpoint
"""

import sys
import os
import pytest

backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from app.utils.text_helpers import redact_pii
from app.services.legal_retrieval import legal_retrieval_service
from app.services.source_registry import source_registry_service
from app.services.ai_service import ai_service
from app.services.document_service import document_service
from app.models.schemas import StatuteUpdateAuditRequest


def test_pii_redaction_patterns():
    sample_text = (
        "My name is Ramesh Kumar. My Aadhaar number is 5421 9876 1234, "
        "and my PAN card is ABCDE1234F. You can reach me at +91 9876543210 or ramesh.kumar@example.com. "
        "My bank account is A/C 9876543210123 with IFSC HDFC0001234."
    )
    redacted, count, types = redact_pii(sample_text)

    assert count >= 5
    assert "5421 9876 1234" not in redacted
    assert "[REDACTED AADHAAR]" in redacted
    assert "ABCDE1234F" not in redacted
    assert "[REDACTED PAN]" in redacted
    assert "9876543210" not in redacted
    assert "[REDACTED PHONE]" in redacted
    assert "ramesh.kumar@example.com" not in redacted
    assert "[REDACTED EMAIL]" in redacted
    assert "HDFC0001234" not in redacted
    assert "[REDACTED IFSC]" in redacted


def test_retrieval_with_jurisdiction_and_incident_date():
    query = "Can police refuse to file an FIR for theft?"
    results = legal_retrieval_service.retrieve(
        query=query,
        top_k=2,
        retrieval_mode="hybrid",
        jurisdiction_state="Karnataka",
        incident_date="2024-08-10"
    )
    assert len(results) > 0
    top_doc = results[0][0]
    assert "Bharatiya Nagarik Suraksha Sanhita" in top_doc.act_name

    citations = legal_retrieval_service.build_citations(
        scored_records=results,
        incident_date="2024-08-10",
        jurisdiction_state="Karnataka"
    )
    assert len(citations) > 0
    first_cit = citations[0]
    assert first_cit.effective_date == "2024-07-01"
    assert "In force at time of incident" in first_cit.temporal_validity
    assert "National Applicable" in first_cit.jurisdiction_match or "Karnataka" in first_cit.jurisdiction_match


def test_temporal_transition_warning():
    query = "What are my rights regarding FIR for an incident in February 2024?"
    results = legal_retrieval_service.retrieve(
        query=query,
        top_k=2,
        incident_date="2024-02-15"
    )
    gen = ai_service.generate_legal_answer(
        query=query,
        retrieved_sources=[r for r, _ in results],
        target_lang="en",
        incident_date="2024-02-15"
    )
    assert gen["temporal_warning"] is not None
    assert "BEFORE July 1, 2024" in gen["temporal_warning"]
    assert "Indian Penal Code" in gen["temporal_warning"] or "IPC" in gen["temporal_warning"]


def test_explicit_no_coverage_on_ungrounded_query():
    query = "How do I register a commercial asteroid mining claim on the planet Mars?"
    results = legal_retrieval_service.retrieve(query=query, top_k=2)
    assert len(results) == 0

    gen = ai_service.generate_legal_answer(
        query=query,
        retrieved_sources=[],
        target_lang="en"
    )
    assert gen["knowledge_covered"] is False
    assert "does not contain a specific statutory record" in gen["answer"] or "Topic Not Covered" in gen["answer"]
    assert "15100" in gen["answer"]  # Refers to NALSA official helpline


def test_statute_source_registry_and_update():
    statutes = source_registry_service.get_registered_statutes()
    assert len(statutes) >= 15
    first = statutes[0]
    assert first.act_name is not None
    assert first.current_version is not None
    assert first.effective_date is not None
    assert first.canonical_source_url.startswith("http")

    # Test updating a statute
    test_update = StatuteUpdateAuditRequest(
        statute_id="CR-001",
        new_version="2024.3 - Audit Test",
        effective_date="2020-07-20",
        official_source_url="https://www.indiacode.nic.in/handle/123456789/15256",
        amendment_note="Automated test amendment record.",
        verified_by="QA Audit System"
    )
    res = source_registry_service.update_statute_source(test_update)
    assert res["success"] is True
    assert res["records_updated"] >= 1


def test_retrieval_comparison():
    comp = legal_retrieval_service.compare_approaches(
        query="unpaid salary wages",
        jurisdiction_state="National",
        top_k=2
    )
    assert comp.query == "unpaid salary wages"
    assert len(comp.tfidf_results) > 0
    assert len(comp.hybrid_results) > 0
    assert "Wages" in comp.hybrid_results[0].act_name


def test_document_upload_with_pii_redaction_and_deletion():
    doc_content = (
        b"RESIDENTIAL LEASE AGREEMENT\n"
        b"Between Landlord Ramesh (Aadhaar: 1234 5678 9012, Phone: 9876543210) "
        b"and Tenant Suresh (PAN: ABCDE5678F).\n"
        b"The tenant shall pay Rs 25,000 rent per month on the 5th of each month."
    )
    # 1. Upload with PII redaction
    res = document_service.process_upload("lease_test.txt", doc_content, redact_sensitive_pii=True)
    assert res["success"] is True
    doc_id = res["doc_id"]
    assert res["pii_redacted"] is True
    assert res["pii_redacted_count"] >= 3
    assert "Local In-Memory" in res["privacy_notice"]
    assert "1234 5678 9012" not in res["preview_text"]

    # 2. Ask question
    ask_res = document_service.ask_document(doc_id, "What is the monthly rent amount?")
    assert ask_res["success"] is True
    assert "25,000" in ask_res["answer"]

    # 3. Secure delete
    deleted = document_service.delete_document(doc_id)
    assert deleted is True

    # 4. Verify document is permanently purged
    ask_after_del = document_service.ask_document(doc_id, "What is the rent?")
    assert ask_after_del["success"] is False
    assert "not found" in ask_after_del["error"].lower()


def test_multi_provider_speech_coexistence():
    """Verify that multiple input providers (fast-browser, gemini, local-whisper, groq) coexist."""
    from app.services.gemini_speech_service import gemini_speech_service
    from app.services.speech_service import speech_service
    from app.services.groq_speech_service import groq_speech_service

    # All services are instantiable and coexist
    assert hasattr(gemini_speech_service, "transcribe")
    assert hasattr(speech_service, "transcribe")
    assert hasattr(groq_speech_service, "transcribe")

    # Verify AI service optional providers includes groq
    status = ai_service.get_status()
    assert "groq" in status["optional_providers"]
    assert "openai" in status["optional_providers"]
    assert "claude" in status["optional_providers"]
