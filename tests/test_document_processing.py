"""Unit tests for PDF extraction and document chunking."""

import os
from pathlib import Path
from app.services.rag.chunker import DocumentChunker
from app.services.rag.pdf_extractor import PDFExtractor

BASE_DIR = Path(__file__).resolve().parent.parent


def test_pdf_extraction_and_chunking():
    """Verify PyMuPDF extraction and chunking on demo PDF."""
    pdf_path = str(BASE_DIR / "data" / "advertisements" / "advt_212_junior_clerk_2026.pdf")
    assert os.path.exists(pdf_path), f"File {pdf_path} must exist"

    extractor = PDFExtractor()
    extracted_doc = extractor.extract(pdf_path)

    assert extracted_doc.total_pages >= 1
    assert len(extracted_doc.pages) >= 1
    page1_text = extracted_doc.pages[0].cleaned_text

    assert "212/2025-26" in page1_text
    assert "2,600" in page1_text or "Junior Clerk" in page1_text

    chunker = DocumentChunker(chunk_size=400, chunk_overlap=80)
    chunks = chunker.chunk_document(
        document=extracted_doc,
        document_id="test-doc-212",
        advertisement_number="212/2025-26",
        category="ADVERTISEMENT",
        is_demo_data=True,
    )

    assert len(chunks) > 0
    assert chunks[0].metadata["advertisement_number"] == "212/2025-26"
    assert chunks[0].metadata["is_demo_data"] is True
    assert chunks[0].page_number == 1
