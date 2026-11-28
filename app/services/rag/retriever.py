"""RAG retrieval service with cross-lingual query enhancement and relevance ranking."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from app.core.logging import get_logger
from app.schemas.chat import RetrievedSource
from app.services.rag.vector_store import SearchResult, get_vector_store

logger = get_logger("gsssb.retriever")


class RAGRetriever:
    """Retrieves relevant official knowledge-base chunks for applicant queries."""

    # Cross-lingual expansion keywords for common Gujarati/Hindi recruitment concepts
    KEYWORD_MAPPINGS = {
        "વય": ["age", "limit", "relaxation", "વયમર્યાદા", "ઉંમર"],
        "ઉંમર": ["age", "limit", "relaxation", "વયમર્યાદા"],
        "લાયકાત": ["qualification", "degree", "educational", "લાયકાત"],
        "પરીક્ષા": ["exam", "examination", "date", "cbt", "પરીક્ષા"],
        "તારીખ": ["date", "deadline", "last date", "schedule", "તારીખ"],
        "સિલેબસ": ["syllabus", "exam pattern", "marks", "સિલેબસ"],
        "અભ્યાસક્રમ": ["syllabus", "curriculum", "topics"],
        "ફી": ["fee", "application fee", "payment", "ચલણ"],
        "અનામત": ["reservation", "category", "relaxation", "sebc", "sc", "st", "ews"],
        "કોલલેટર": ["admit card", "call letter", "download", "ojas"],
        "પરિણામ": ["result", "cut off", "merit", "marks"],
        "મેરિટ": ["cut off", "qualifying marks", "merit"],
    }

    def __init__(self):
        self.vector_store = get_vector_store()

    def _expand_query(self, query: str) -> str:
        """Enhance query with English / Hindi / Gujarati synonyms for higher semantic recall."""
        expanded_terms = []
        for key, synonyms in self.KEYWORD_MAPPINGS.items():
            if key in query:
                expanded_terms.extend(synonyms[:2])

        if expanded_terms:
            return f"{query} {' '.join(set(expanded_terms))}"
        return query

    def retrieve(
        self,
        query: str,
        top_k: int = 4,
        min_score: float = 0.10,
        advertisement_number: Optional[str] = None,
        category: Optional[str] = None,
    ) -> List[RetrievedSource]:
        """Search vector database and return structured source citations."""
        enhanced_query = self._expand_query(query)
        logger.info(f"RAG search query: '{query}' (Enhanced: '{enhanced_query}')")

        search_results = self.vector_store.search(
            query=enhanced_query,
            top_k=top_k,
            min_score=min_score,
            advertisement_number=advertisement_number,
            category=category,
        )

        sources: List[RetrievedSource] = []
        for r in search_results:
            doc_title = r.metadata.get("document_title") or f"Document {r.document_id}"
            sources.append(
                RetrievedSource(
                    document_id=r.document_id,
                    document_name=doc_title,
                    advertisement_number=r.advertisement_number,
                    page_number=r.page_number,
                    section=r.section,
                    chunk_text=r.chunk_text,
                    relevance_score=r.relevance_score,
                    is_demo_data=r.is_demo_data,
                )
            )

        logger.info(f"Retrieved {len(sources)} relevant chunks from knowledge base.")
        return sources

    def format_context_for_llm(self, sources: List[RetrievedSource]) -> str:
        """Format retrieved chunks into structured context block for LLM prompt."""
        if not sources:
            return "NO OFFICIAL RECRUITMENT DOCUMENTS FOUND FOR THIS QUERY."

        context_blocks = []
        for idx, s in enumerate(sources, 1):
            advt_str = f" | Advt: {s.advertisement_number}" if s.advertisement_number else ""
            sec_str = f" | Section: {s.section}" if s.section else ""
            demo_tag = " [DEMO DATA]" if s.is_demo_data else ""
            block = (
                f"--- EVIDENCE CHUNK {idx}{demo_tag} ---\n"
                f"Document: {s.document_name}{advt_str} (Page {s.page_number}{sec_str})\n"
                f"Content:\n{s.chunk_text}\n"
            )
            context_blocks.append(block)

        return "\n".join(context_blocks)


_retriever_singleton: Optional[RAGRetriever] = None


def get_rag_retriever() -> RAGRetriever:
    """Singleton provider for RAGRetriever."""
    global _retriever_singleton
    if _retriever_singleton is None:
        _retriever_singleton = RAGRetriever()
    return _retriever_singleton
