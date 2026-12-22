# Task 1: End-to-End Testing & Test Report

## 1. Scenario Results Table (10 Scenarios)

| # | Category | Prompt | Result | Response Time | Tools Used |
|---|---|---|---|---|---|
| 1 | Document Q&A | What is the company return policy window? | **PASS** | 0.11s | vector_search |
| 2 | Document Q&A | Are opened electronics eligible for a refund? | **PASS** | 0.03s | vector_search |
| 3 | Document Q&A | What are customer support working hours? | **PASS** | 0.03s | vector_search |
| 4 | Unanswerable | What is the stock price of Apple today? | **PASS** | 0.03s | None |
| 5 | Unanswerable | Who won the 1998 FIFA World Cup? | **PASS** | 0.04s | None |
| 6 | CRM Tool | Look up customer profile for Rahul Sharma. | **PASS** | 0.02s | crm_tool |
| 7 | CRM Tool | What is the loyalty tier for customer CUST-102? | **PASS** | 0.03s | crm_tool |
| 8 | Order Tool | What is the status of order ORD-5001? | **PASS** | 0.02s | order_tool |
| 9 | Order Tool | When was order ORD-5002 placed? | **PASS** | 0.03s | order_tool |
| 10 | Email Draft | POST /draft-email (formal) | **PASS** | 0.03s | draft_email |

---

## 2. Failures Found & Fixed (2 Fixes)

1. **Case-Sensitive Order/Customer ID Lookup (`app/tools.py`):**
   * **Failure Found:** Running `pytest task_1/task_1_unit_tests.py` failed on `test_order_tool_mocked` (`AssertionError: Expected fetch_order_from_db('ORD-5001'), Actual: fetch_order_from_db('ord-5001')`) because lowercase IDs were passed directly to the database lookup function without normalization.
   * **Fix Applied:** Added `.strip().upper()` normalization inside `get_order_details()` and `get_customer_info()` before invoking `fetch_order_from_db()` and `fetch_customer_from_db()`.

2. **Intent Routing Collision on "Customer Support" (`app/routers/chat.py`):**
   * **Failure Found:** Running `task_1/task_1_e2e.py` failed on Scenario #3 (*"What are customer support working hours?"*) because the word `"customer"` triggered `crm_tool` instead of searching the support policy documents via `vector_search`.
   * **Fix Applied:** Reordered the intent routing logic in `app/routers/chat.py` so Document Q&A policy and support keywords are evaluated prior to CRM customer profile lookups, resulting in `10/10 PASS`.

---

## 3. Unit Tests with Mocked Responses (`task_1/task_1_unit_tests.py`)
* Verified both `get_customer_info` (CRM tool) and `get_order_details` (Order tool) in isolation using `unittest.mock.patch` without hitting live database calls.
* **Result:** `2 passed in 0.09s` (`test_crm_tool_mocked PASSED`, `test_order_tool_mocked PASSED`).

---

## 4. Secrets Hygiene Verification
* Verified zero API keys, passwords, or secrets are hardcoded in any source or test files.
* Added `.env` to `.gitignore` so local credentials are never committed to Git.
* Created `.env.example` with placeholder configuration keys (`OPENAI_API_KEY`, `DATABASE_URL`, `ALLOWED_ORIGINS`).
