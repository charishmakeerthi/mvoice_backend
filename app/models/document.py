"""Document and DocumentChunk ORM models for Knowledge Base and RAG."""

from typing import Any, Dict, Optional
from sqlalchemy import Boolean, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, generate_uuid


class Document(Base, TimestampMixin):
    """Uploaded PDF or Knowledge-base document entity."""

    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    title: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    advertisement_number: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)
    category: Mapped[str] = mapped_column(String(50), default="ADVERTISEMENT", nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    total_pages: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="PENDING", nullable=False)  # PENDING, INDEXED, FAILED
    is_demo_data: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    document_date: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    metadata_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan", order_by="DocumentChunk.chunk_index")

    def __repr__(self) -> str:
        return f"<Document {self.id} title={self.title} advt={self.advertisement_number} demo={self.is_demo_data}>"


class DocumentChunk(Base, TimestampMixin):
    """Extracted text chunk from a document for vector embedding and retrieval."""

    __tablename__ = "document_chunks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    section_title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    embedding_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)

    # Relationships
    document = relationship("Document", back_populates="chunks")

    def __repr__(self) -> str:
        return f"<DocumentChunk {self.id} doc={self.document_id} p={self.page_number} idx={self.chunk_index}>"
