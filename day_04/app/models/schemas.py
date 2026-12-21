from pydantic import BaseModel
from typing import List, Optional

class DocumentUploadResponse(BaseModel):
    id: str
    chunks: int

class DocumentItem(BaseModel):
    id: str
    name: str

class ChatRequest(BaseModel):
    message: str
    session_id: str
    logged_in_customer_id: Optional[int] = None

class SourceItem(BaseModel):
    file: str
    page: int

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceItem] = []
