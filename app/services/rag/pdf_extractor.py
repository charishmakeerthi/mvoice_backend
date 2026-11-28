"""PDF text extraction and cleaning service using PyMuPDF with pypdf fallback."""

from dataclasses import dataclass
import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional
from app.core.exceptions import ValidationException
from app.core.logging import get_logger

logger = get_logger("gsssb.pdf_extractor")


@dataclass
class ExtractedPage:
    """Extracted page representation."""

    page_number: int
    raw_text: str
    cleaned_text: str
    headings: List[str]


@dataclass
class ExtractedDocument:
    """Full extracted document representation."""

    file_path: str
    total_pages: int
    metadata: Dict[str, Any]
    pages: List[ExtractedPage]


class PDFExtractor:
    """High-fidelity PDF document parser."""

    # Common section header patterns in GSSSB recruitment documents (Gujarati / Hindi / English)
    SECTION_PATTERNS = [
        r"(?:Section|clause|para|paragraph)\s*[\d\.:\-]+",
        r"(?:Eligibility|Qualification|Educational\s+Qualification|Age\s+Limit|Age\s+Relaxation)",
        r"(?:Syllabus|Exam\s+Pattern|Scheme\s+of\s+Examination|Selection\s+Procedure)",
        r"(?:Application\s+Fee|How\s+to\s+Apply|Important\s+Dates|Important\s+Instructions)",
        r"(?:Reservation|Vacancies|Pay\s+Scale|Admit\s+Card|Document\s+Verification)",
        # Gujarati Patterns
        r"(?:લાયકાત|શૈક્ષણિક\s+લાયકાત|વયમર્યાદા|વય\s+છૂટછાટ|અરજી\s+કરવાની\s+રીત)",
        r"(?:પરીક્ષા\s+પદ્ધતિ|સિલેબસ|અભ્યાસક્રમ|પસંદગી\s+પ્રક્રિયા|મહત્વની\s+તારીખો|અનામત\s+જોગવાઈ)",
        r"(?:પરીક્ષા\s+ફી|જરૂરી\s+દસ્તાવેજો|પગાર\s+ધોરણ|કોલલેટર|પરિણામ)",
        # Hindi Patterns
        r"(?:पात्रता|शैक्षणिक\s+योग्यता|आयु\s+सीमा|आवेदन\s+प्रक्रिया|पाठ्यक्रम|परीक्षा\s+पैटर्न|आरक्षण)",
    ]

    def extract(self, file_path: str) -> ExtractedDocument:
        """Extract text and metadata from PDF file."""
        if not os.path.exists(file_path):
            raise ValidationException(f"PDF file not found at path: {file_path}")

        try:
            return self._extract_with_pymupdf(file_path)
        except Exception as e:
            logger.warning(f"PyMuPDF extraction failed ({e}), attempting pypdf fallback...")
            return self._extract_with_pypdf(file_path)

    def _clean_text(self, text: str) -> str:
        """Clean noise, multiple spaces, and normalise linebreaks."""
        if not text:
            return ""

        # Normalize unicode whitespace
        text = re.sub(r"[\r\t\f\v]", " ", text)
        # Fix hyphens at end of lines
        text = re.sub(r"(\w+)-\s*\n\s*(\w+)", r"\1\2", text)
        # Collapse multiple newlines
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Collapse multiple spaces
        text = re.sub(r"[ ]{2,}", " ", text)
        return text.strip()

    def _detect_headings(self, text: str) -> List[str]:
        """Detect section headers in text."""
        headings = []
        for line in text.split("\n"):
            line = line.strip()
            if not line or len(line) > 100:
                continue
            for pattern in self.SECTION_PATTERNS:
                if re.search(pattern, line, re.IGNORECASE):
                    headings.append(line)
                    break
        return headings

    def _extract_with_pymupdf(self, file_path: str) -> ExtractedDocument:
        """Use PyMuPDF (fitz) for extraction."""
        import pymupdf

        doc = pymupdf.open(file_path)
        pages: List[ExtractedPage] = []

        metadata = {
            "title": doc.metadata.get("title", ""),
            "author": doc.metadata.get("author", ""),
            "creationDate": doc.metadata.get("creationDate", ""),
            "page_count": len(doc),
        }

        for page_idx, page in enumerate(doc):
            raw_text = page.get_text("text") or ""
            cleaned_text = self._clean_text(raw_text)
            headings = self._detect_headings(cleaned_text)

            pages.append(
                ExtractedPage(
                    page_number=page_idx + 1,
                    raw_text=raw_text,
                    cleaned_text=cleaned_text,
                    headings=headings,
                )
            )

        doc.close()
        return ExtractedDocument(
            file_path=file_path,
            total_pages=len(pages),
            metadata=metadata,
            pages=pages,
        )

    def _extract_with_pypdf(self, file_path: str) -> ExtractedDocument:
        """Fallback extraction using pypdf."""
        import pypdf

        reader = pypdf.PdfReader(file_path)
        pages: List[ExtractedPage] = []

        meta = reader.metadata or {}
        metadata = {
            "title": str(meta.get("/Title", "")),
            "author": str(meta.get("/Author", "")),
            "page_count": len(reader.pages),
        }

        for idx, page in enumerate(reader.pages):
            raw_text = page.extract_text() or ""
            cleaned_text = self._clean_text(raw_text)
            headings = self._detect_headings(cleaned_text)

            pages.append(
                ExtractedPage(
                    page_number=idx + 1,
                    raw_text=raw_text,
                    cleaned_text=cleaned_text,
                    headings=headings,
                )
            )

        return ExtractedDocument(
            file_path=file_path,
            total_pages=len(pages),
            metadata=metadata,
            pages=pages,
        )
