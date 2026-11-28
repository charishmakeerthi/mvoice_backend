"""Grounded LLM and anti-hallucination verification tests."""

from app.schemas.chat import RetrievedSource
from app.services.llm.grounded_llm import get_llm_service


def test_grounded_response_gujarati():
    """Test grounded answer synthesis in Gujarati for Advt 212."""
    llm = get_llm_service()
    sources = [
        RetrievedSource(
            document_id="doc-212",
            document_name="GSSSB Advt 212/2025-26",
            advertisement_number="212/2025-26",
            page_number=1,
            section="Age Limit",
            chunk_text="A candidate must have attained the age of 20 years and must not be more than 35 years of age on 28-02-2026.",
            relevance_score=0.88,
        )
    ]
    resp = llm.generate_grounded_response("ઉંમરની મર્યાદા શું છે?", sources, language="gu")
    assert resp.is_grounded is True
    assert "20" in resp.response_text or "35" in resp.response_text
    assert resp.target_language == "gu"


def test_grounded_response_hindi():
    """Test grounded answer synthesis in Hindi for Syllabus."""
    llm = get_llm_service()
    sources = [
        RetrievedSource(
            document_id="doc-cce",
            document_name="CCE Exam Pattern",
            advertisement_number="CCE-2026",
            page_number=1,
            section="Preliminary Examination Pattern",
            chunk_text="100 multiple-choice questions for 100 marks with a duration of 60 minutes. Negative marking of 0.25 marks.",
            relevance_score=0.92,
        )
    ]
    resp = llm.generate_grounded_response("परीक्षा का पैटर्न क्या है?", sources, language="hi")
    assert resp.is_grounded is True
    assert "100" in resp.response_text or "पैटर्न" in resp.response_text
    assert resp.target_language == "hi"


def test_no_evidence_escalation_trigger():
    """Test that absent evidence triggers anti-hallucination guard and escalation."""
    llm = get_llm_service()
    resp = llm.generate_grounded_response("Can I get transfer to New York branch?", [], language="en")
    assert resp.is_grounded is False
    assert resp.requires_escalation is True
    assert "Human support agent" in resp.response_text or "information" in resp.response_text
