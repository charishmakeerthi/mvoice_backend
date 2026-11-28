"""Document indexing pipeline extracting text, saving chunks to DB, and updating FAISS."""

import os
from typing import Optional
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.models.document import Document, DocumentChunk
from app.services.rag.chunker import DocumentChunker
from app.services.rag.pdf_extractor import PDFExtractor
from app.services.rag.vector_store import get_vector_store

logger = get_logger("gsssb.indexer")


class DocumentIndexer:
    """Orchestrates PDF ingestion, chunking, database persistence, and vector indexing."""

    def __init__(self):
        self.extractor = PDFExtractor()
        self.chunker = DocumentChunker(chunk_size=500, chunk_overlap=80)
        self.vector_store = get_vector_store()

    def index_document(self, document_id: str, db: Session) -> int:
        """Process and index a document by its ID."""
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise AppException(status_code=404, detail=f"Document '{document_id}' not found.", error_code="NOT_FOUND")

        if not os.path.exists(doc.file_path):
            doc.status = "FAILED"
            db.commit()
            raise AppException(status_code=400, detail=f"File not found on disk: {doc.file_path}", error_code="FILE_MISSING")

        try:
            logger.info(f"Extracting PDF: {doc.file_path}")
            extracted = self.extractor.extract(doc.file_path)
            doc.total_pages = extracted.total_pages

            # Clear old chunks if any
            db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
            db.commit()

            # Generate chunks
            chunks = self.chunker.chunk_document(
                document=extracted,
                document_id=doc.id,
                advertisement_number=doc.advertisement_number,
                category=doc.category,
                is_demo_data=doc.is_demo_data,
            )

            if not chunks:
                logger.warning(f"No text extracted from document {doc.title}")
                doc.status = "EMPTY"
                db.commit()
                return 0

            # Prepare text and metadata for FAISS
            texts = [c.chunk_text for c in chunks]
            metadatas = [
                {
                    "id": f"{doc.id}-chk-{c.chunk_index}",
                    "document_id": doc.id,
                    "document_title": doc.title,
                    "advertisement_number": doc.advertisement_number,
                    "category": doc.category,
                    "page_number": c.page_number,
                    "section": c.section_title,
                    "is_demo_data": doc.is_demo_data,
                }
                for c in chunks
            ]

            # Add to FAISS index
            embedding_indices = self.vector_store.add_documents(texts, metadatas)

            # Save chunks in SQLite database
            db_chunks = []
            for i, c in enumerate(chunks):
                db_chunk = DocumentChunk(
                    document_id=doc.id,
                    chunk_index=c.chunk_index,
                    page_number=c.page_number,
                    section_title=c.section_title,
                    chunk_text=c.chunk_text,
                    chunk_metadata=metadatas[i],
                    embedding_index=embedding_indices[i] if i < len(embedding_indices) else None,
                )
                db_chunks.append(db_chunk)

            db.add_all(db_chunks)
            doc.status = "INDEXED"
            db.commit()

            logger.info(f"Successfully indexed document '{doc.title}' with {len(db_chunks)} chunks.")
            return len(db_chunks)

        except Exception as e:
            logger.error(f"Failed to index document '{doc.title}': {e}", exc_info=True)
            doc.status = "FAILED"
            db.commit()
            raise AppException(status_code=500, detail=f"Indexing failed: {str(e)}", error_code="INDEXING_FAILED")


_indexer_singleton: Optional[DocumentIndexer] = None


def get_document_indexer() -> DocumentIndexer:
    """Singleton provider for DocumentIndexer."""
    global _indexer_singleton
    if _indexer_singleton is None:
        _indexer_singleton = DocumentIndexer()
    return _indexer_singleton
