# Integrated AI Assistant — Week 3, Day 4

This folder contains the complete implementation of an **Integrated Multi-Capability AI Assistant** built with **FastAPI**, **ChromaDB**, **Google Gemini (`google-genai`)**, a **Mock CRM REST API**, and **PostgreSQL**. The assistant combines Retrieval-Augmented Generation (RAG) over uploaded PDF/DOCX documents, conversational session memory, external REST API tool calling, and secure read-only SQL database tool calling within a unified `/chat` flow.

---

## 📁 Folder Structure & File Descriptions

```text
day_04/
├── app/
│   ├── __init__.py                   # Marks app as a Python package
│   ├── config.py                     # Loads environment variables (.env) using Pydantic BaseSettings
│   ├── main.py                       # Main FastAPI application entry point uniting Task 1 & Task 2 routers
│   ├── models/
│   │   ├── __init__.py               # Marks models as a Python package
│   │   └── schemas.py                # Pydantic request & response validation models (Documents, Chat, Sources)
│   ├── routers/
│   │   ├── __init__.py               # Marks routers as a Python package
│   │   ├── task1_documents.py        # Task 1 REST endpoints: POST /documents and GET /documents
│   │   └── task2_chat.py             # Task 2 REST endpoints: POST /chat and POST /chat/stream (SSE)
│   └── services/
│       ├── __init__.py               # Marks services as a Python package
│       ├── task1_ingestion.py        # PDF (PyMuPDF) & DOCX (python-docx) extraction, chunking, and ChromaDB indexing
│       ├── task2_rag.py              # Hybrid RAG + Tool-Calling orchestrator with 5-message session memory
│       ├── task3_crm_tool.py         # REST client (requests + HTTPAdapter Retry) calling Mock CRM API
│       └── task4_order_tool.py       # Parameterised PostgreSQL query tools with read-only access & ownership checks
├── db/
│   └── setup.sql                     # PostgreSQL schema (orders, order_items), 20 sample orders, and read-only user setup
├── mock_crm/
│   └── crm_api.py                    # Standalone FastAPI Mock CRM microservice running on port 8001
├── api_test_swaggar/                 # Exported Swagger UI test responses (.json, .txt, and .pdf) for Tasks 1–4
├── policy.pdf                        # Sample company leave, remote work, and travel expense policy document
├── requirements.txt                  # Python dependencies required to run the project
├── .gitignore                        # Excludes venv/, .env, __pycache__/, and chroma_db/ from Git
└── README.md                         # Project documentation, setup guide, and task-by-task breakdown
```

---

## ⚙️ Setup & Installation

### 1. Create & Activate Virtual Environment
```powershell
cd day_04
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file inside `day_04/` (excluded from Git via `.gitignore`):
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite

CRM_API_URL=http://127.0.0.1:8001

DB_HOST=localhost
DB_PORT=5432
DB_NAME=assistant_db
DB_USER=assistant_readonly
DB_PASSWORD=readonly_pass
```

### 4. Set Up PostgreSQL Database
Create the `assistant_db` database and execute `db/setup.sql` to create tables, insert 20 sample orders, and configure the `assistant_readonly` user:
```powershell
psql -U postgres -c "CREATE DATABASE assistant_db;"
psql -U postgres -d assistant_db -f db\setup.sql
```

### 5. Run Both FastAPI Servers
Open **two terminals** with `venv` activated:

* **Terminal 1 — Main Integrated Assistant (Port 8000):**
  ```powershell
  uvicorn app.main:app --reload
  ```
* **Terminal 2 — Mock CRM Microservice (Port 8001):**
  ```powershell
  uvicorn mock_crm.crm_api:app --port 8001 --reload
  ```

Interactive API documentation (Swagger UI) is available at **`http://127.0.0`**.

---

## 📋 Task-by-Task Breakdown & Implementation

### Task 1: Document Upload & Ingestion (`task1_documents.py`, `task1_ingestion.py`)
* **Goal:** Ingest `.pdf` and `.docx` files, split text into overlapping chunks with page metadata, embed into ChromaDB, and reject unsupported file formats.
* **Endpoints:**
  * `POST /documents`: Validates file extension (`.pdf`, `.docx`), returns **`415 Unsupported Media Type`** for invalid files (e.g., `.png`, `.txt`), extracts page-wise text using **PyMuPDF (`pymupdf`)** and **python-docx**, chunks with overlap (`chunk_size=500`, `overlap=100`), stores vectors in `./chroma_db`, and returns **`201 Created`** (`{"id": "d1", "chunks": 2}`).
  * `GET /documents`: Returns all indexed documents (`[{"id": "d1", "name": "policy.pdf"}]`).

### Task 2: Question Answering RAG Endpoint (`task2_chat.py`, `task2_rag.py`)
* **Goal:** Answer user questions strictly grounded in uploaded documents with source citations, maintain session memory, and avoid hallucinations.
* **Key Features:**
  * `POST /chat`: Validates input via Pydantic (`ChatRequest`), retrieves top matching chunks from ChromaDB, and constructs a strict grounding prompt returning `{"answer": "...", "sources": [{"file": "...", "page": 1}]}`.
  * **Session Memory:** Stores the **last 5 messages** per `session_id` in memory to support multi-turn follow-up questions.
  * **Hallucination Guardrail:** Returns `"I don't know"` with `sources: []` when no relevant context exists in the vector store.
  * **Bonus — SSE Streaming (`POST /chat/stream`):** Streams real-time responses using Server-Sent Events (`text/event-stream`).

### Task 3: Mock CRM Tool Integration (`mock_crm/crm_api.py`, `task3_crm_tool.py`)
* **Goal:** Enable the LLM to autonomously fetch live customer profile data from an external REST service within the same `/chat` flow.
* **Key Features:**
  * **Mock CRM Service (`mock_crm/crm_api.py`):** Exposes `GET /customers/{customer_id}` returning `name`, `plan`, `email`, and `city` for 5 sample customers (and `404` for unknown IDs).
  * **Resilient HTTP Tool (`get_customer_details`):** Uses `requests.Session()` configured with `urllib3.util.retry.Retry` (3 retries with exponential backoff) and graceful handling for `404` and network timeouts.

### Task 4: PostgreSQL Order Database Tools (`db/setup.sql`, `task4_order_tool.py`)
* **Goal:** Query structured order data safely using parameterised SQL queries and a least-privilege read-only database user.
* **Key Features:**
  * **Database & Security (`db/setup.sql`):** Creates `orders` (20 rows) and `order_items` (21 rows), creates role `assistant_readonly`, and grants strictly `SELECT` privileges while revoking `INSERT`, `UPDATE`, `DELETE`, and `TRUNCATE`.
  * **Parameterised Tools (`get_order_status`, `get_customer_orders`):** Executes parameterised SQL (`%s`) via `psycopg2` so the LLM never writes raw SQL.
  * **Bonus — Customer Ownership Authorization:** When `logged_in_customer_id` is passed in `POST /chat`, the tools verify ownership and deny access if a user attempts to query another customer's orders.

---

## 🧪 Sample Test Queries (`POST /chat`)

| Test Scenario | Request Payload (`POST /chat`) | Expected Behavior |
| :--- | :--- | :--- |
| **RAG Document Query** | `{"message": "How many days of paid annual leave do employees receive?", "session_id": "s1"}` | Returns `24 days` with `sources: [{"file": "policy.pdf", "page": 1}]` |
| **Follow-up (Memory)** | `{"message": "How many of those unused days can be carried forward?", "session_id": "s1"}` | Uses session history to answer `10 days` from `policy.pdf` page 1 |
| **Out-of-Scope Fallback** | `{"message": "What is the company dress code policy?", "session_id": "s1"}` | Returns `{"answer": "I don't know", "sources": []}` |
| **CRM Lookup** | `{"message": "What plan and city is customer 1 in?", "session_id": "s2"}` | Calls `get_customer_details(1)` -> Aarav Sharma, Enterprise, Bengaluru |
| **CRM 404 Handling** | `{"message": "Get details for customer 99", "session_id": "s2"}` | Cleanly reports customer 99 was not found in CRM |
| **Order Status Lookup** | `{"message": "What is the status and items of order 101?", "session_id": "s3"}` | Calls `get_order_status(101)` -> Delivered, Wireless Mechanical Keyboard & USB-C Hub |
| **Combined CRM + SQL** | `{"message": "What is customer 1's name, city, and what orders have they placed?", "session_id": "s3"}` | Chains `get_customer_details(1)` + `get_customer_orders(1)` |
| **Bonus Auth Check** | `{"message": "Show all orders for customer 2.", "session_id": "s3", "logged_in_customer_id": 1}` | Denies access because order belongs to customer 2, not logged-in customer 1 |

