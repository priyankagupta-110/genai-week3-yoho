from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Literal
from app.tools import SESSION_HISTORY

router = APIRouter()

class DraftEmailRequest(BaseModel):
    session_id: str
    tone: Literal["formal", "friendly"] = "formal"

class DraftEmailResponse(BaseModel):
    subject: str = Field(description="Concise email subject")
    body: str = Field(description="Polite summary email body")

@router.post("/draft-email", response_model=DraftEmailResponse)
def draft_email(req: DraftEmailRequest):
    history = SESSION_HISTORY.get(req.session_id, [])
    assistant_points = [m["content"] for m in history if m["role"] == "assistant"]
    summary_text = "\n- ".join(assistant_points) if assistant_points else "We reviewed your recent inquiry."

    if req.tone == "friendly":
        greeting = "Hi Rahul,"
        closing = "Best wishes,\nCustomer Support Team"
    else:
        greeting = "Dear Rahul,"
        closing = "Sincerely,\nCustomer Support Team"

    body = (
        f"{greeting}\n\n"
        f"Here is a summary of our conversation:\n- {summary_text}\n\n"
        f"Next Steps: Please reply to this email if you need any further assistance.\n\n"
        f"{closing}"
    )

    return DraftEmailResponse(
        subject="Summary of your order query",
        body=body
    )
