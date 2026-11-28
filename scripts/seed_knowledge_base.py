"""Seed script to index all initial demo GSSSB PDFs into the database and FAISS vector index."""

import hashlib
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from sqlalchemy.orm import Session
from app.database.init_db import init_db
from app.database.session import SessionLocal
from app.models.document import Document
from app.services.rag.indexer import get_document_indexer

DATA_DIR = BASE_DIR / "data"

INITIAL_DOCS = [
    {
        "title": "GSSSB Advt 212/2025-26 (Junior Clerk & Assistant)",
        "advertisement_number": "212/2025-26",
        "category": "ADVERTISEMENT",
        "relative_path": "advertisements/advt_212_junior_clerk_2026.pdf",
        "is_demo_data": True,
        "date": "01-02-2026",
    },
    {
        "title": "GSSSB Advt 213/2025-26 (Sub-Accountant / Sub-Auditor)",
        "advertisement_number": "213/2025-26",
        "category": "ADVERTISEMENT",
        "relative_path": "advertisements/advt_213_sub_accountant_2026.pdf",
        "is_demo_data": True,
        "date": "10-02-2026",
    },
    {
        "title": "GSSSB CCE Exam Scheme & Syllabus",
        "advertisement_number": "CCE-2026",
        "category": "SYLLABUS",
        "relative_path": "syllabus/syllabus_cce_combined_exam.pdf",
        "is_demo_data": True,
        "date": "01-01-2026",
    },
    {
        "title": "General Recruitment Rules & Upper Age Relaxation",
        "advertisement_number": "RULES-GEN",
        "category": "RULES",
        "relative_path": "rules/recruitment_rules_age_relaxation.pdf",
        "is_demo_data": True,
        "date": "01-01-2026",
    },
    {
        "title": "GSSSB Recruitment Frequently Asked Questions (FAQ)",
        "advertisement_number": "FAQ-2026",
        "category": "FAQ",
        "relative_path": "faq/recruitment_faq_multilingual.pdf",
        "is_demo_data": True,
        "date": "01-01-2026",
    },
    {
        "title": "Historical Cut-Off Marks & Merit Analysis (CCE 2024-25)",
        "advertisement_number": "RESULT-2025",
        "category": "RESULTS",
        "relative_path": "results/cutoff_previous_year_analysis.pdf",
        "is_demo_data": True,
        "date": "15-12-2025",
    },
]


def seed_knowledge_base():
    """Index all default documents into database and FAISS vector store."""
    db: Session = SessionLocal()
    indexer = get_document_indexer()

    try:
        init_db(db)
        print("=" * 60)
        print("Indexing GSSSB Demo Knowledge Base Documents into FAISS...")
        print("=" * 60)

        for doc_info in INITIAL_DOCS:
            pdf_path = DATA_DIR / doc_info["relative_path"]
            if not pdf_path.exists():
                print(f"[SKIP] PDF not found: {pdf_path}")
                continue

            with open(pdf_path, "rb") as f:
                content = f.read()
            file_hash = hashlib.sha256(content).hexdigest()

            # Check if document already exists
            existing = db.query(Document).filter(Document.file_hash == file_hash).first()
            if existing:
                doc = existing
                print(f"[EXISTS] Re-indexing: {doc.title}")
            else:
                doc = Document(
                    title=doc_info["title"],
                    advertisement_number=doc_info["advertisement_number"],
                    category=doc_info["category"],
                    file_path=str(pdf_path),
                    total_pages=1,
                    file_hash=file_hash,
                    status="PENDING",
                    is_demo_data=doc_info["is_demo_data"],
                    document_date=doc_info["date"],
                    metadata_json={"source": "seed_script", "file_size": len(content)},
                )
                db.add(doc)
                db.commit()
                db.refresh(doc)
                print(f"[CREATED] Document record: {doc.title}")

            # Index document into FAISS
            num_chunks = indexer.index_document(doc.id, db)
            print(f"  --> Indexed {num_chunks} chunks into FAISS vector store.")

        print("=" * 60)
        print("[SUCCESS] All Knowledge Base documents indexed successfully!")
        print("=" * 60)

    finally:
        db.close()


if __name__ == "__main__":
    seed_knowledge_base()
