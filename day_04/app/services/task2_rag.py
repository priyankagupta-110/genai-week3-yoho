from google import genai
from google.genai import types
from typing import List, Dict, Tuple, Optional
from app.config import settings
from app.services.task1_ingestion import collection
from app.services.task3_crm_tool import get_customer_details
from app.services.task4_order_tool import make_order_tools

client = genai.Client(api_key=settings.GEMINI_API_KEY)

session_memory: Dict[str, List[Dict[str, str]]] = {}

def get_session_history(session_id: str) -> List[Dict[str, str]]:
    return session_memory.get(session_id, [])

def update_session_memory(session_id: str, user_msg: str, assistant_msg: str):
    history = session_memory.setdefault(session_id, [])
    history.append({"role": "user", "text": user_msg})
    history.append({"role": "model", "text": assistant_msg})
    if len(history) > 5:
        session_memory[session_id] = history[-5:]

def retrieve_relevant_chunks(query: str, top_k: int = 3) -> Tuple[str, List[Dict]]:
    if collection.count() == 0:
        return "", []

    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    relevant_contexts = []
    sources = []
    seen_sources = set()

    for doc, meta, dist in zip(docs, metas, distances):
        if dist is not None and dist < 1.6:
            file_name = meta.get("file", "unknown")
            page_num = int(meta.get("page", 1))
            relevant_contexts.append(f"[Source: {file_name}, Page {page_num}]\n{doc}")
            key = (file_name, page_num)
            if key not in seen_sources:
                seen_sources.add(key)
                sources.append({"file": file_name, "page": page_num})

    return "\n\n---\n\n".join(relevant_contexts), sources

def answer_with_rag(
    message: str,
    session_id: str,
    logged_in_customer_id: Optional[int] = None,
) -> Dict:
    history = get_session_history(session_id)
    recent_user_queries = [m["text"] for m in history if m["role"] == "user"]
    search_query = f"{' '.join(recent_user_queries[-2:])} {message}".strip()

    context_text, sources = retrieve_relevant_chunks(search_query)
    order_tools = make_order_tools(logged_in_customer_id)

    auth_note = ""
    if logged_in_customer_id is not None:
        auth_note = f"\nCurrently logged-in customer ID is {logged_in_customer_id}."

    system_instruction = (
        "You are an integrated AI assistant with access to:\n"
        "1. Uploaded company documents (provided in the context below).\n"
        "2. CRM tool (get_customer_details) for customer profile info (name, plan, email, city).\n"
        "3. Order database tools (get_order_status, get_customer_orders) for order status, totals, dates, and items.\n"
        f"{auth_note}\n\n"
        "Rules:\n"
        "- If the user asks about a customer's profile (name, plan, email, city), call get_customer_details.\n"
        "- If the user asks about a specific order ID, call get_order_status.\n"
        "- If the user asks about a customer's orders (or 'my orders' when logged_in_customer_id is known), call get_customer_orders.\n"
        "- If a tool returns an error or access denied message, politely report that exact message to the user.\n"
        "- If the user asks about company policies or uploaded documents, answer ONLY using the provided document excerpts.\n"
        "- Only if the question is unrelated to tools and not in the documents, reply strictly with: I don't know\n"
        "- Never make up data."
    )

    contents = []
    for msg in history:
        contents.append(
            types.Content(
                role=msg["role"],
                parts=[types.Part.from_text(text=msg["text"])],
            )
        )

    doc_section = context_text if context_text else "No matching document excerpts found."
    grounded_user_prompt = (
        f"Context from uploaded documents:\n{doc_section}\n\n"
        f"User Question: {message}"
    )
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=grounded_user_prompt)],
        )
    )

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[get_customer_details, *order_tools],
            temperature=0.1,
        ),
    )

    used_tool = False
    if response.automatic_function_calling_history:
        for entry in response.automatic_function_calling_history:
            for part in entry.parts or []:
                if part.function_call:
                    used_tool = True

    answer = (response.text or "").strip()
    if used_tool:
        sources = []
    elif not answer or "i don't know" in answer.lower():
        answer = "I don't know"
        sources = []

    update_session_memory(session_id, message, answer)
    return {"answer": answer, "sources": sources}

def stream_answer_with_rag(
    message: str,
    session_id: str,
    logged_in_customer_id: Optional[int] = None,
):
    result = answer_with_rag(message, session_id, logged_in_customer_id)
    yield f"data: {result['answer']}\n\n"
    if result["sources"]:
        yield f"data: [SOURCES] {result['sources']}\n\n"
    yield "data: [DONE]\n\n"
