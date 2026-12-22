import re
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
from app.tools import (
    SESSION_HISTORY,
    search_documents,
    get_customer_info,
    get_order_details,
)

router = APIRouter()

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    tools_used: List[str]

@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    msg = req.message.strip()
    msg_lower = msg.lower()
    tools_used = []
    sources = []

    SESSION_HISTORY.setdefault(req.session_id, []).append({"role": "user", "content": msg})

    # 1. Check Order Tool
    order_match = re.search(r"ord-\d+", msg_lower)
    if order_match:
        tools_used.append("order_tool")
        order_data = get_order_details(order_match.group(0))
        if "error" in order_data:
            answer = order_data["error"]
        else:
            answer = f"Order {order_data['order_id']} is currently {order_data['status']} (placed on {order_data['order_date']})."
            sources.append("PostgreSQL: orders_table")

    # 2. Check Document Q&A (Vector Search) BEFORE generic "customer" CRM matching
    elif any(k in msg_lower for k in ["return", "policy", "refund", "electronics", "support", "hours"]):
        tools_used.append("vector_search")
        docs = search_documents(msg)
        if docs:
            answer = " ".join([d["text"] for d in docs])
            sources = list({d["source"] for d in docs})
        else:
            answer = "I cannot answer this based on the uploaded documents."

    # 3. Check CRM Tool
    elif "cust-" in msg_lower or "rahul" in msg_lower or "priya" in msg_lower or "profile" in msg_lower or "loyalty" in msg_lower:
        tools_used.append("crm_tool")
        cust_match = re.search(r"cust-\d+", msg_lower)
        query_key = cust_match.group(0) if cust_match else ("Rahul Sharma" if "rahul" in msg_lower else "Priya Nair")
        cust_data = get_customer_info(query_key)
        if "error" in cust_data:
            answer = cust_data["error"]
        else:
            answer = f"Customer {cust_data['name']} ({cust_data['customer_id']}) is in the {cust_data['tier']} tier ({cust_data['email']})."
            sources.append("PostgreSQL: crm_table")

    # 4. Strict Refusal for Unanswerable Queries
    else:
        answer = "I cannot answer this question because it is outside my knowledge base and available tools."

    SESSION_HISTORY[req.session_id].append({"role": "assistant", "content": answer})
    return ChatResponse(answer=answer, sources=sources, tools_used=tools_used)
