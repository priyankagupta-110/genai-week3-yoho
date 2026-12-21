from fastapi import APIRouter, UploadFile, File, HTTPException, status
from typing import List
from app.models.schemas import DocumentUploadResponse, DocumentItem
from app.services.task1_ingestion import ingest_document, list_documents

router = APIRouter(prefix="/documents", tags=["Task 1 - Documents"])

ALLOWED_EXTENSIONS = (".pdf", ".docx")

@router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported media type. Only .pdf and .docx files are allowed."
        )
    
    file_bytes = await file.read()
    result = ingest_document(file.filename, file_bytes)
    return result

@router.get("", response_model=List[DocumentItem])
async def get_documents():
    return list_documents()
