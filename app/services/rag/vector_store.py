"""FAISS vector database manager with metadata persistence and filtering."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import faiss
import numpy as np

from app.core.config import settings
from app.core.logging import get_logger
from app.services.embeddings.multilingual import get_embedding_service

logger = get_logger("gsssb.vector_store")


@dataclass
class SearchResult:
    """Retrieved search result with chunk text, score, and metadata."""

    chunk_id: str
    document_id: str
    advertisement_number: Optional[str]
    page_number: int
    section: Optional[str]
    chunk_text: str
    relevance_score: float
    is_demo_data: bool
    metadata: Dict[str, Any]


class FAISSVectorStore:
    """In-memory and on-disk FAISS vector store with JSON metadata store."""

    _instance: Optional["FAISSVectorStore"] = None

    def __init__(self, index_dir: Optional[Path] = None):
        self.index_dir = index_dir or settings.VECTOR_STORE_DIR
        self.index_dir.mkdir(parents=True, exist_ok=True)

        self.index_file = self.index_dir / "gsssb_index.faiss"
        self.metadata_file = self.index_dir / "gsssb_metadata.json"

        self.embedding_service = get_embedding_service()
        self.dimension = self.embedding_service.dimension

        self.index: Optional[faiss.Index] = None
        self.metadata_store: List[Dict[str, Any]] = []

        self._load_or_create()

    def _load_or_create(self):
        """Load index from disk if available, otherwise initialize new IndexFlatIP."""
        if self.index_file.exists() and self.metadata_file.exists():
            try:
                logger.info(f"Loading FAISS index from {self.index_file}...")
                self.index = faiss.read_index(str(self.index_file))
                with open(self.metadata_file, "r", encoding="utf-8") as f:
                    self.metadata_store = json.load(f)
                logger.info(f"FAISS index loaded. Total vectors: {self.index.ntotal}")
                return
            except Exception as e:
                logger.error(f"Error loading FAISS index ({e}). Rebuilding new index.")

        # Initialize new IndexFlatIP (Inner Product for normalized vectors = cosine similarity)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata_store = []
        logger.info(f"Initialized new FAISS IndexFlatIP (Dimension: {self.dimension}).")

    def save(self):
        """Save FAISS index and metadata store to disk."""
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_file))
            with open(self.metadata_file, "w", encoding="utf-8") as f:
                json.dump(self.metadata_store, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved FAISS index ({self.index.ntotal} vectors) to disk.")

    def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]]) -> List[int]:
        """Generate embeddings and insert into FAISS index."""
        if not texts:
            return []

        embeddings = self.embedding_service.embed_documents(texts)
        start_idx = self.index.ntotal

        # Add to FAISS index
        self.index.add(embeddings)

        # Store metadata
        indices = []
        for i, meta in enumerate(metadatas):
            idx = start_idx + i
            meta_copy = dict(meta)
            meta_copy["embedding_index"] = idx
            meta_copy["chunk_text"] = texts[i]
            self.metadata_store.append(meta_copy)
            indices.append(idx)

        self.save()
        logger.info(f"Added {len(texts)} chunks to FAISS index. Total: {self.index.ntotal}")
        return indices

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.20,
        advertisement_number: Optional[str] = None,
        category: Optional[str] = None,
    ) -> List[SearchResult]:
        """Perform semantic vector search with optional metadata filtering."""
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Search called on empty FAISS index.")
            return []

        query_vector = self.embedding_service.embed_query(query).reshape(1, -1)

        # Search top_k * 3 to allow post-filtering
        k_search = min(self.index.ntotal, max(top_k * 3, 10))
        scores, indices = self.index.search(query_vector, k_search)

        results: List[SearchResult] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata_store):
                continue

            float_score = float(score)
            if float_score < min_score:
                continue

            meta = self.metadata_store[idx]

            # Filter by advertisement number if specified
            if advertisement_number and meta.get("advertisement_number"):
                # Normalized check
                target_clean = advertisement_number.replace("/", "").replace("-", "").strip()
                doc_clean = str(meta.get("advertisement_number")).replace("/", "").replace("-", "").strip()
                if target_clean not in doc_clean and doc_clean not in target_clean:
                    continue

            # Filter by category if specified
            if category and meta.get("category") and meta.get("category") != category.upper():
                continue

            results.append(
                SearchResult(
                    chunk_id=meta.get("id", f"chunk-{idx}"),
                    document_id=meta.get("document_id", ""),
                    advertisement_number=meta.get("advertisement_number"),
                    page_number=meta.get("page_number", 1),
                    section=meta.get("section"),
                    chunk_text=meta.get("chunk_text", ""),
                    relevance_score=round(float_score, 4),
                    is_demo_data=meta.get("is_demo_data", True),
                    metadata=meta,
                )
            )

            if len(results) >= top_k:
                break

        return results

    def clear(self):
        """Reset index and metadata."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata_store = []
        self.save()


_vector_store_singleton: Optional[FAISSVectorStore] = None


def get_vector_store() -> FAISSVectorStore:
    """Singleton provider for FAISS vector store."""
    global _vector_store_singleton
    if _vector_store_singleton is None:
        _vector_store_singleton = FAISSVectorStore()
    return _vector_store_singleton
