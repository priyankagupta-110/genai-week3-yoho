from typing import Dict, List, Optional

# In-memory stores (simulating Vector Store, PostgreSQL CRM/Orders, and Chat Sessions)
DOCUMENT_CHUNKS: List[Dict[str, str]] = [
    {"source": "policy.pdf", "text": "Our company return policy window is 30 days from the delivery date."},
    {"source": "policy.pdf", "text": "Opened electronics are eligible for a refund with a 15% restocking fee."},
    {"source": "support_guide.pdf", "text": "Customer support working hours are 9 AM to 6 PM IST, Monday to Friday."}
]

CRM_DB: Dict[str, Dict] = {
    "CUST-102": {"customer_id": "CUST-102", "name": "Rahul Sharma", "tier": "Gold", "email": "rahul@example.com"},
    "CUST-103": {"customer_id": "CUST-103", "name": "Priya Nair", "tier": "Silver", "email": "priya@example.com"}
}

ORDERS_DB: Dict[str, Dict] = {
    "ORD-5001": {"order_id": "ORD-5001", "customer_id": "CUST-102", "status": "Shipped", "order_date": "2026-12-18"},
    "ORD-5002": {"order_id": "ORD-5002", "customer_id": "CUST-102", "status": "Delivered", "order_date": "2026-12-10"}
}

SESSION_HISTORY: Dict[str, List[Dict[str, str]]] = {}

def search_documents(query: str) -> List[Dict[str, str]]:
    query_words = set(query.lower().split())
    matches = []
    for doc in DOCUMENT_CHUNKS:
        doc_words = set(doc["text"].lower().replace(".", "").split())
        if query_words.intersection(doc_words):
            matches.append(doc)
    return matches[:2]

def fetch_customer_from_db(identifier: str) -> Optional[Dict]:
    clean_id = identifier.strip().upper()
    if clean_id in CRM_DB:
        return CRM_DB[clean_id]
    for record in CRM_DB.values():
        if identifier.strip().lower() in record["name"].lower():
            return record
    return None

def get_customer_info(identifier: str) -> Dict:
    clean_id = identifier.strip().upper() if "cust-" in identifier.lower() else identifier.strip()
    record = fetch_customer_from_db(clean_id)
    if not record:
        return {"error": f"Customer '{identifier}' not found."}
    return record

def fetch_order_from_db(order_id: str) -> Optional[Dict]:
    clean_id = order_id.strip().upper()
    return ORDERS_DB.get(clean_id)

def get_order_details(order_id: str) -> Dict:
    clean_id = order_id.strip().upper()
    record = fetch_order_from_db(clean_id)
    if not record:
        return {"error": f"Order '{clean_id}' not found."}
    return record
