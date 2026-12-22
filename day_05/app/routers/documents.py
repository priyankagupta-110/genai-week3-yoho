from fastapi import APIRouter, UploadFile, File
from app.tools import DOCUMENT_CHUNKS

router = APIRouter()

@router.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8", errors="ignore").strip()
    if text:
        DOCUMENT_CHUNKS.append({"source": file.filename, "text": text})
    return {
        "filename": file.filename,
        "status": "uploaded",
        "total_chunks": len(DOCUMENT_CHUNKS)
    }
