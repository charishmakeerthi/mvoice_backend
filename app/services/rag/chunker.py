"""Document text chunker with semantic section awareness and metadata preservation."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from app.services.rag.pdf_extractor import ExtractedDocument, ExtractedPage


@dataclass
class TextChunk:
    """A semantic text chunk with metadata."""

    chunk_index: int
    page_number: int
    section_title: Optional[str]
    chunk_text: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class DocumentChunker:
    """Splits extracted document pages into semantic chunks with metadata."""

    def __init__(
        self,
        chunk_size: int = 600,  # approximate character count
        chunk_overlap: int = 100,
        min_chunk_size: int = 50,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

    def chunk_document(
        self,
        document: ExtractedDocument,
        document_id: str,
        advertisement_number: Optional[str] = None,
        category: str = "ADVERTISEMENT",
        is_demo_data: bool = False,
    ) -> List[TextChunk]:
        """Split document pages into contextual chunks."""
        chunks: List[TextChunk] = []
        global_chunk_idx = 0

        for page in document.pages:
            text = page.cleaned_text
            if not text or len(text.strip()) < self.min_chunk_size:
                continue

            page_section = page.headings[0] if page.headings else f"Page {page.page_number}"

            # Split paragraphs
            paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
            current_chunk_text = ""
            current_section = page_section

            for para in paragraphs:
                # Check if paragraph is a section header
                for h in page.headings:
                    if h in para:
                        current_section = h
                        break

                if len(current_chunk_text) + len(para) > self.chunk_size and len(current_chunk_text) >= self.min_chunk_size:
                    # Save current chunk
                    chunks.append(
                        TextChunk(
                            chunk_index=global_chunk_idx,
                            page_number=page.page_number,
                            section_title=current_section,
                            chunk_text=current_chunk_text.strip(),
                            metadata={
                                "document_id": document_id,
                                "advertisement_number": advertisement_number,
                                "category": category,
                                "page_number": page.page_number,
                                "section": current_section,
                                "is_demo_data": is_demo_data,
                            },
                        )
                    )
                    global_chunk_idx += 1
                    # Start new chunk with overlap
                    overlap_text = current_chunk_text[-self.chunk_overlap :] if len(current_chunk_text) > self.chunk_overlap else ""
                    current_chunk_text = overlap_text + " " + para
                else:
                    if current_chunk_text:
                        current_chunk_text += "\n" + para
                    else:
                        current_chunk_text = para

            # Add remaining text from page
            if current_chunk_text and len(current_chunk_text.strip()) >= self.min_chunk_size:
                chunks.append(
                    TextChunk(
                        chunk_index=global_chunk_idx,
                        page_number=page.page_number,
                        section_title=current_section,
                        chunk_text=current_chunk_text.strip(),
                        metadata={
                            "document_id": document_id,
                            "advertisement_number": advertisement_number,
                            "category": category,
                            "page_number": page.page_number,
                            "section": current_section,
                            "is_demo_data": is_demo_data,
                        },
                    )
                )
                global_chunk_idx += 1

        return chunks
