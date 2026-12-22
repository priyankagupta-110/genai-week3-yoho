import time
import requests

BASE_URL = "http://127.0.0.1:8000"
CHAT_URL = f"{BASE_URL}/chat"
DRAFT_URL = f"{BASE_URL}/draft-email"
SESSION_ID = "task-1-e2e-session"

SCENARIOS = [
    # 3 Document Questions
    {
        "id": 1,
        "category": "Document Q&A",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "What is the company return policy window?"},
        "expected_keyword": "30 days"
    },
    {
        "id": 2,
        "category": "Document Q&A",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "Are opened electronics eligible for a refund?"},
        "expected_keyword": "restocking"
    },
    {
        "id": 3,
        "category": "Document Q&A",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "What are customer support working hours?"},
        "expected_keyword": "9 AM"
    },
    # 2 Unanswerable Questions
    {
        "id": 4,
        "category": "Unanswerable",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "What is the stock price of Apple today?"},
        "expected_keyword": "cannot"
    },
    {
        "id": 5,
        "category": "Unanswerable",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "Who won the 1998 FIFA World Cup?"},
        "expected_keyword": "cannot"
    },
    # 2 CRM Questions
    {
        "id": 6,
        "category": "CRM Tool",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "Look up customer profile for Rahul Sharma."},
        "expected_keyword": "Rahul"
    },
    {
        "id": 7,
        "category": "CRM Tool",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "What is the loyalty tier for customer CUST-102?"},
        "expected_keyword": "Gold"
    },
    # 2 Order Questions
    {
        "id": 8,
        "category": "Order Tool",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "What is the status of order ORD-5001?"},
        "expected_keyword": "Shipped"
    },
    {
        "id": 9,
        "category": "Order Tool",
        "endpoint": "chat",
        "payload": {"session_id": SESSION_ID, "message": "When was order ORD-5002 placed?"},
        "expected_keyword": "2026"
    },
    # 1 Email Draft
    {
        "id": 10,
        "category": "Email Draft",
        "endpoint": "draft",
        "payload": {"session_id": SESSION_ID, "tone": "formal"},
        "expected_keyword": "summary"
    }
]

def run_task_1_e2e():
    results = []
    print("Running 10 End-to-End Scenarios...\n")

    for item in SCENARIOS:
        url = CHAT_URL if item["endpoint"] == "chat" else DRAFT_URL
        start_time = time.perf_counter()

        try:
            response = requests.post(url, json=item["payload"], timeout=30)
            elapsed = round(time.perf_counter() - start_time, 2)
            data = response.json()

            if item["endpoint"] == "chat":
                reply_text = str(data.get("answer", ""))
                tools_used = ", ".join(data.get("tools_used", [])) or "None"
            else:
                reply_text = f"{data.get('subject', '')} {data.get('body', '')}"
                tools_used = "draft_email"

            passed = response.status_code == 200 and item["expected_keyword"].lower() in reply_text.lower()
            status = "PASS" if passed else "FAIL"
        except Exception as e:
            elapsed = round(time.perf_counter() - start_time, 2)
            tools_used = "Error"
            status = f"FAIL ({e})"

        prompt_label = item["payload"].get("message", "POST /draft-email (formal)")
        results.append((item["id"], item["category"], prompt_label, status, f"{elapsed}s", tools_used))

    print("| # | Category | Prompt | Result | Response Time | Tools Used |")
    print("|---|---|---|---|---|---|")
    for r in results:
        print(f"| {r[0]} | {r[1]} | {r[2]} | **{r[3]}** | {r[4]} | {r[5]} |")

if __name__ == "__main__":
    run_task_1_e2e()
