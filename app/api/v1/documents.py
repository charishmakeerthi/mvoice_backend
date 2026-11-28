"""Knowledge base document management API endpoints."""

import hashlib
import os
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_db
from app.core.config import settings
from app.core.exceptions import NotFoundException, ResourceConflictException, ValidationException
from app.models.admin import AdminUser
from app.models.audit import AuditLog
from app.models.document import Document
from app.schemas.common import ApiResponse, PaginatedData, PaginatedResponse
from app.schemas.document import DocumentDetailResponse, DocumentResponse

router = APIRouter(prefix="/documents", tags=["Knowledge Base Documents"])


@router.post("/upload", response_model=ApiResponse[DocumentResponse], status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    advertisement_number: Optional[str] = Form(None),
    category: str = Form(default="ADVERTISEMENT"),
    is_demo_data: bool = Form(default=False),
    document_date: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[DocumentResponse]:
    """Upload official or demo recruitment PDF document."""
    if not file.filename.lower().endswith(".pdf"):
        raise ValidationException("Only PDF files are supported.")

    # Read content and compute hash
    content = await file.read()
    if len(content) == 0:
        raise ValidationException("Uploaded file is empty.")

    # Limit to 50MB
    if len(content) > 50 * 1024 * 1024:
        raise ValidationException("File size exceeds 50MB limit.")

    file_hash = hashlib.sha256(content).hexdigest()

    # Check for duplicate
    existing = db.query(Document).filter(Document.file_hash == file_hash).first()
    if existing:
        raise ResourceConflictException(f"Document with exact same content already exists: '{existing.title}'")

    # Determine save directory based on category
    category_folder = settings.DATA_DIR / category.lower()
    category_folder.mkdir(parents=True, exist_ok=True)

    safe_filename = f"{file_hash[:10]}_{Path(file.filename).name}"
    save_path = category_folder / safe_filename

    with open(save_path, "wb") as f:
        f.write(content)

    new_doc = Document(
        title=title,
        advertisement_number=advertisement_number,
        category=category.upper(),
        file_path=str(save_path),
        total_pages=1,  # Full extraction will populate in Phase 2
        file_hash=file_hash,
        status="PENDING",
        is_demo_data=is_demo_data,
        document_date=document_date,
        metadata_json={
            "original_filename": file.filename,
            "file_size_bytes": len(content),
            "uploaded_by": current_user.username,
        },
    )
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    # Automatically index document into FAISS vector store
    from app.services.rag.indexer import get_document_indexer
    indexer = get_document_indexer()
    num_chunks = indexer.index_document(new_doc.id, db)
    db.refresh(new_doc)

    audit = AuditLog(
        admin_id=current_user.id,
        action="DOCUMENT_UPLOAD",
        target_entity="DOCUMENT",
        target_id=new_doc.id,
        details={"title": new_doc.title, "category": new_doc.category, "hash": file_hash, "chunks": num_chunks},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message=f"Document uploaded and indexed ({num_chunks} chunks).",
        data=DocumentResponse.model_validate(new_doc),
    )


@router.post("/{document_id}/index", response_model=ApiResponse[dict])
def reindex_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[dict]:
    """Re-index a document into FAISS vector store."""
    from app.services.rag.indexer import get_document_indexer

    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise NotFoundException(f"Document with ID '{document_id}' not found.")

    indexer = get_document_indexer()
    num_chunks = indexer.index_document(doc.id, db)
    db.refresh(doc)

    audit = AuditLog(
        admin_id=current_user.id,
        action="DOCUMENT_REINDEX",
        target_entity="DOCUMENT",
        target_id=document_id,
        details={"title": doc.title, "indexed_chunks": num_chunks},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message=f"Document '{doc.title}' re-indexed successfully with {num_chunks} chunks.",
        data={"document_id": document_id, "status": doc.status, "chunks_indexed": num_chunks},
    )


@router.patch("/{document_id}/status", response_model=ApiResponse[DocumentResponse])
def update_document_status(
    document_id: str,
    status_update: dict,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[DocumentResponse]:
    """Update document status (ACTIVE, INACTIVE, UPLOADED, etc.)."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise NotFoundException(f"Document with ID '{document_id}' not found.")

    new_status = status_update.get("status", "").upper()
    if not new_status:
        raise ValidationException("Status field is required.")

    doc.status = new_status
    db.commit()
    db.refresh(doc)

    audit = AuditLog(
        admin_id=current_user.id,
        action="DOCUMENT_STATUS_UPDATE",
        target_entity="DOCUMENT",
        target_id=document_id,
        details={"title": doc.title, "new_status": new_status},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message=f"Document status updated to {new_status}.",
        data=DocumentResponse.model_validate(doc),
    )


@router.get("", response_model=PaginatedResponse[DocumentResponse])
def list_documents(
    category: Optional[str] = Query(None),
    is_demo: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> PaginatedResponse[DocumentResponse]:
    """List all knowledge base documents with pagination and filters."""
    query = db.query(Document)
    if category:
        query = query.filter(Document.category == category.upper())
    if is_demo is not None:
        query = query.filter(Document.is_demo_data == is_demo)

    total = query.count()
    items = query.order_by(Document.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    return PaginatedResponse(
        success=True,
        message="Documents retrieved.",
        data=PaginatedData(
            items=[DocumentResponse.model_validate(d) for d in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ),
    )


@router.get("/{document_id}", response_model=ApiResponse[DocumentDetailResponse])
def get_document_detail(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[DocumentDetailResponse]:
    """Retrieve full details and chunks of a document."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise NotFoundException(f"Document with ID '{document_id}' not found.")

    return ApiResponse(
        success=True,
        message="Document details retrieved.",
        data=DocumentDetailResponse.model_validate(doc),
    )


@router.delete("/{document_id}", response_model=ApiResponse[dict])
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_active_admin),
) -> ApiResponse[dict]:
    """Delete a document and its associated chunks from DB and disk."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise NotFoundException(f"Document with ID '{document_id}' not found.")

    # Remove file on disk if exists
    try:
        if os.path.exists(doc.file_path):
            os.remove(doc.file_path)
    except Exception:
        pass

    db.delete(doc)
    db.commit()

    audit = AuditLog(
        admin_id=current_user.id,
        action="DOCUMENT_DELETE",
        target_entity="DOCUMENT",
        target_id=document_id,
        details={"deleted_title": doc.title},
    )
    db.add(audit)
    db.commit()

    return ApiResponse(
        success=True,
        message=f"Document '{doc.title}' deleted successfully.",
        data={"deleted_document_id": document_id},
    )

