"""Abstract base class for text embedding models."""

from abc import ABC, abstractmethod
from typing import List
import numpy as np


class BaseEmbeddingService(ABC):
    """Abstract interface for generating vector embeddings."""

    @abstractmethod
    def embed_query(self, text: str) -> np.ndarray:
        """Embed a single query string into a 1D float32 numpy vector."""
        pass

    @abstractmethod
    def embed_documents(self, texts: List[str]) -> np.ndarray:
        """Embed a list of document strings into a 2D (N, D) float32 numpy matrix."""
        pass

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Return the vector dimensionality."""
        pass
