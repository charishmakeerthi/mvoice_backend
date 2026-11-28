"""RAG vector search and cross-lingual retrieval tests."""

from app.services.rag.retriever import get_rag_retriever


def test_rag_retrieval_gujarati_query():
    """Verify Gujarati query retrieves relevant GSSSB document."""
    retriever = get_rag_retriever()
    query = "જાહેરાત 212 ની વયમર્યાદા અને લાયકાત શું છે?"
    sources = retriever.retrieve(query, top_k=3, advertisement_number="212/2025-26")

    assert len(sources) > 0
    assert sources[0].advertisement_number == "212/2025-26"
    assert "212/2025-26" in sources[0].chunk_text or "Bachelor" in sources[0].chunk_text
    assert sources[0].relevance_score > 0.1


def test_rag_retrieval_hindi_query():
    """Verify Hindi query retrieves relevant syllabus document."""
    retriever = get_rag_retriever()
    query = "सीसीई परीक्षा का सिलेबस और पैटर्न क्या है?"
    sources = retriever.retrieve(query, top_k=3)

    assert len(sources) > 0
    syllabus_source = next((s for s in sources if "Syllabus" in s.document_name or "Syllabus" in s.chunk_text or "Reasoning" in s.chunk_text), None)
    assert syllabus_source is not None


def test_rag_retrieval_english_query():
    """Verify English query retrieves age relaxation rules."""
    retriever = get_rag_retriever()
    query = "What is the upper age relaxation for women and SC ST SEBC candidates?"
    sources = retriever.retrieve(query, top_k=3)

    assert len(sources) > 0
    rule_source = next((s for s in sources if "Relaxation" in s.document_name or "Relaxation" in s.chunk_text or "Years" in s.chunk_text), None)
    assert rule_source is not None


def test_context_formatting_for_llm():
    """Verify context formatting includes citations and demo tags."""
    retriever = get_rag_retriever()
    sources = retriever.retrieve("Junior Clerk vacancies", top_k=2)
    context_str = retriever.format_context_for_llm(sources)

    assert "EVIDENCE CHUNK" in context_str
    assert "Document:" in context_str
    assert "[DEMO DATA]" in context_str
