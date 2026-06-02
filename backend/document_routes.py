"""
document_routes.py
───────────────────
Admin endpoints for uploading, listing, and deleting HR policy PDFs.
"""

import os
import logging
import shutil
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.database.connection import get_db
from backend.database.models import Document, User
from backend.auth.security import get_current_user, RoleChecker
from backend.config import settings
from rag.document_processor import process_and_index_pdf

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["Document Management"])

admin_or_hr = RoleChecker(["Admin", "HR"])


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_hr),
):
    """Upload and index a PDF document (Admin/HR only)."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)

    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Process & index
    result = process_and_index_pdf(file_path, file.filename)

    # Save to DB
    doc = Document(
        file_name=file.filename,
        file_path=file_path,
        uploaded_by=current_user.email,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "message": f"Document '{file.filename}' uploaded and indexed successfully.",
        "document_id": doc.id,
        "chunks_indexed": result.get("chunks", 0),
    }


@router.get("/", response_model=List[dict])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all uploaded documents."""
    docs = db.query(Document).all()
    return [
        {
            "id": d.id,
            "file_name": d.file_name,
            "upload_date": d.upload_date.isoformat(),
            "uploaded_by": d.uploaded_by,
        }
        for d in docs
    ]


@router.delete("/{doc_id}", status_code=status.HTTP_200_OK)
def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_hr),
):
    """Delete a document record and its file (Admin/HR only)."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Remove physical file
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)

    db.delete(doc)
    db.commit()
    return {"message": f"Document '{doc.file_name}' deleted successfully."}
