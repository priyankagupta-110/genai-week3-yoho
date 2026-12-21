from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.models.schemas import ChatRequest, ChatResponse
from app.services.task2_rag import answer_with_rag, stream_answer_with_rag

router = APIRouter(prefix="/chat", tags=["Task 2 - RAG Chat"])

@router.post("", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    return answer_with_rag(request.message, request.session_id, request.logged_in_customer_id)

@router.post("/stream")
async def chat_stream_endpoint(request: ChatRequest):
    return StreamingResponse(
        stream_answer_with_rag(request.message, request.session_id, request.logged_in_customer_id),
        media_type="text/event-stream",
    )
