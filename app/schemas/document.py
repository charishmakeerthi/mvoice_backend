"""Knowledge-base document and chunk Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class DocumentChunkResponse(BaseModel):
    """Document chunk metadata and text."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    chunk_index: int
    page_number: int
    section_title: Optional[str] = None
    chunk_text: str
    chunk_metadata: Dict[str, Any] = {}


class DocumentResponse(BaseModel):
    """Document metadata response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    advertisement_number: Optional[str] = None
    category: str
    file_path: str
    total_pages: int
    file_hash: str
    status: str
    is_demo_data: bool
    document_date: Optional[str] = None
    metadata_json: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime


class DocumentDetailResponse(DocumentResponse):
    """Document metadata with extracted chunks."""

    chunks: List[DocumentChunkResponse] = []


class DocumentIndexStatus(BaseModel):
    """Indexing task progress status."""

    document_id: str
    status: str
    total_chunks: int
    indexed_chunks: int
    message: str


class DocumentStatusUpdate(BaseModel):
    """Document status update schema."""

    status: str

