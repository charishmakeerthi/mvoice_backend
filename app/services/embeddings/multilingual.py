"""Multilingual Sentence-Transformers and dense embedding service."""

from typing import List, Optional
import numpy as np
from app.core.config import settings
from app.core.logging import get_logger
from app.services.embeddings.base import BaseEmbeddingService

logger = get_logger("gsssb.embeddings")


class MultilingualEmbeddingService(BaseEmbeddingService):
    """Generates cross-lingual dense vector embeddings for Gujarati, Hindi, and English."""

    _instance: Optional["MultilingualEmbeddingService"] = None

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.EMBEDDING_MODEL_NAME
        self._dimension = 384
        self._model = None
        self._init_model()

    def _init_model(self):
        """Lazy load the sentence-transformer model."""
        try:
            logger.info(f"Loading multilingual embedding model: {self.model_name}...")
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
            self._dimension = self._model.get_sentence_embedding_dimension()
            logger.info(f"Multilingual embedding model loaded successfully. Dim: {self._dimension}")
        except Exception as e:
            logger.warning(f"Failed to load sentence-transformer ({e}). Using semantic character-ngram fallback...")
            self._model = None

    @property
    def dimension(self) -> int:
        return self._dimension

    def _normalize(self, vectors: np.ndarray) -> np.ndarray:
        """L2 normalize vectors for cosine similarity via inner product."""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1e-10
        return (vectors / norms).astype(np.float32)

    def _fallback_embed(self, texts: List[str]) -> np.ndarray:
        """Deterministic multilingual feature hashing fallback."""
        num_texts = len(texts)
        embeddings = np.zeros((num_texts, self._dimension), dtype=np.float32)
        for i, text in enumerate(texts):
            # Generate deterministic hash embedding from tokens and character n-grams
            words = text.lower().split()
            for word in words:
                h = hash(word) % self._dimension
                embeddings[i, h] += 1.0
            # 3-grams
            for j in range(len(text) - 2):
                tri = text[j : j + 3]
                h = hash(tri) % self._dimension
                embeddings[i, h] += 0.5
        return self._normalize(embeddings)

    def embed_documents(self, texts: List[str]) -> np.ndarray:
        """Embed list of document texts."""
        if not texts:
            return np.empty((0, self._dimension), dtype=np.float32)

        if self._model is not None:
            try:
                embeddings = self._model.encode(
                    texts,
                    convert_to_numpy=True,
                    normalize_embeddings=True,
                    show_progress_bar=False,
                )
                return embeddings.astype(np.float32)
            except Exception as e:
                logger.error(f"SentenceTransformer encoding error: {e}")
                return self._fallback_embed(texts)

        return self._fallback_embed(texts)

    def embed_query(self, text: str) -> np.ndarray:
        """Embed a single search query."""
        res = self.embed_documents([text])
        return res[0]


_embedding_singleton: Optional[MultilingualEmbeddingService] = None


def get_embedding_service() -> MultilingualEmbeddingService:
    """Singleton provider for embedding service."""
    global _embedding_singleton
    if _embedding_singleton is None:
        _embedding_singleton = MultilingualEmbeddingService()
    return _embedding_singleton
