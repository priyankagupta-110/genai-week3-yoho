# Integrated AI Assistant (Week 4 - Day 5)

Full-stack GenAI customer support and operations assistant combining Document Q&A (RAG), live CRM and Order tool execution, strict refusal guardrails, structured Pydantic email drafting, automated end-to-end testing, and an interactive web frontend.

---

## 1. Visual Architecture & Project Structure

### System Architecture & Workflow Diagram
```mermaid
flowchart LR
    UI["🖥️ Frontend UI\n(task_4/index.html)"] <-->|"HTTP / JSON\n(CORS Protected)"| API["⚡ FastAPI Backend\n(app/main.py)"]

    subgraph Core Engine & Data Layer
        API <-->|"Semantic Search\n(/documents & /chat)"| VS[("📚 Vector Store\n(Document Chunks)")]
        API <-->|"Function Calling\n(app/tools.py)"| TOOLS["🛠️ CRM & Order Tools\n(ID Normalization & Lookup)"]
        TOOLS <-->|"SQL Queries"| PG[("🐘 PostgreSQL\n(CRM, Orders & Sessions)")]
        API <-->|"Pydantic JSON\n(/draft-email)"| LLM["🧠 LLM Engine\n(Structured Email Draft)"]
    end
```

### Directory Layout
```text
day_05/
│
├── ⚡ FastAPI Backend & Tools (app/)
│   ├── __init__.py
│   ├── main.py                      # FastAPI entrypoint, router registration, & CORS middleware
│   ├── tools.py                     # Document search, CRM tool, Order tool, & session history
│   └── routers/
│       ├── __init__.py
│       ├── documents.py             # POST /documents — Knowledge file upload & chunking
│       ├── chat.py                  # POST /chat — Intent routing, RAG, tool calls, & refusals
│       └── email_draft.py           # POST /draft-email — Pydantic structured email summary
│
├── 🧪 End-to-End & Unit Testing (task_1/)
│   ├── __init__.py
│   ├── task_1_e2e.py                # Automated 10-scenario end-to-end test script
│   ├── task_1_unit_tests.py         # Isolated unit tests with unittest.mock.patch (pytest)
│   └── task_1_report.md             # Scenario results table, 2 bug fixes, & secrets report
│
├── 📐 Architecture Documentation (task_2/)
│   └── architecture.md              # Standalone Mermaid system architecture diagram
│
├── ✉️ Email Draft Verification (task_3/)
│   └── task_3_test.py               # Multi-conversation verification (formal & friendly tones)
│
├── 🖥️ Web Frontend UI (task_4/)
│   └── index.html                   # HTML/JS UI (Chat, Upload, Sources, & Email Draft)
│
└── ⚙️ Project Files & Configuration
    ├── sample_policy.txt            # Sample document for file upload & Document Q&A testing
    ├── README.md                    # Complete project documentation
    ├── .env                         # Local secrets (excluded via .gitignore)
    └── .gitignore                   # Ignores .env, __pycache__, and .pytest_cache
```

---

## 2. Task Breakdown & Concepts Used

### Task 1: End-to-End Testing, Mocking & Secrets Hygiene
* **Goal:** Validate the assistant across 10 real-world scenarios, fix discovered bugs, mock external tool calls, and verify zero leaked credentials.
* **Concepts Used:** Automated scenario testing (3 Document Q&A, 2 Unanswerable, 2 CRM, 2 Order, 1 Email Draft), latency measurement (`time.perf_counter`), isolated unit testing via `unittest.mock.patch`, and `.gitignore` secrets hygiene.
* **Results:** Achieved **10/10 PASS** on `task_1_e2e.py` and **2/2 PASSED** on `task_1_unit_tests.py` after fixing case-sensitive ID lookups and intent routing collisions (documented in `task_1/task_1_report.md`).

### Task 2: Documentation, Architecture Diagram & Git Workflow
* **Goal:** Document setup instructions, visualize system components, merge changes via Pull Request, and prepare a 5-minute demo.
* **Concepts Used:** Technical documentation, Mermaid system architecture modeling (`UI ↔ FastAPI ↔ Vector Store / CRM Tool / PostgreSQL`), feature-branch Pull Request review, and live demo walkthroughs.

### Task 3: Structured Email Draft Feature (`POST /draft-email`)
* **Goal:** Summarize session conversation history into a polite email draft without ever sending an email automatically.
* **Concepts Used:** Session history retrieval, Pydantic schema validation (`DraftEmailRequest` & `DraftEmailResponse`), tone parameterization (`formal` vs. `friendly`), and draft-only safety guardrails.

### Task 4: Interactive Frontend & CORS Configuration (`task_4/index.html`)
* **Goal:** Build a responsive web UI connected to FastAPI with proper Cross-Origin Resource Sharing (CORS).
* **Concepts Used:** Fetch API (`FormData` file upload & JSON `POST` requests), dynamic DOM rendering, source citations, collapsible tool-call inspection (*"How I got this"*), loading/error states, and explicit `CORSMiddleware` origin whitelisting.

---

## 3. API Endpoints

| Method | Endpoint | Description | Request Payload |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Health check endpoint | None |
| `POST` | `/documents` | Upload a document for Q&A retrieval | `multipart/form-data` (`file`) |
| `POST` | `/chat` | Ask document, CRM, order, or general questions | `{"session_id": "...", "message": "..."}` |
| `POST` | `/draft-email` | Generate a structured JSON email summary | `{"session_id": "...", "tone": "formal \| friendly"}` |

---

## 4. System Requirements & Setup

### Prerequisites
* **Python 3.10+**
* **Dependencies:** `fastapi`, `uvicorn`, `python-multipart`, `requests`, `pytest`, `pydantic`

### Installation
```powershell
git clone <your-repository-url>
cd day_05
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn python-multipart requests pytest pydantic
```

---

## 5. How to Run

### Step 1: Start the FastAPI Backend
```powershell
python -m uvicorn app.main:app --reload
```
* **Swagger Interactive UI:** `http://localhost:8000/docs`
* **Health Check:** `http://localhost:8000/`

### Step 2: Launch the Frontend UI
In a second terminal inside `day_05`, run:
```powershell
python -m http.server 5500
```
Open **`http://localhost:5500/task_4/index.html`** in your browser.

### Step 3: Run Automated Tests
```powershell
# Run 10-scenario End-to-End test script
python task_1/task_1_e2e.py

# Run mocked unit tests for CRM and Order tools
python -m pytest task_1/task_1_unit_tests.py -v

# Run Email Draft tone verification
python task_3/task_3_test.py
```

---

## 6. Example Questions to Try
* **Document Q&A:** `"What is the company return policy window?"`
* **CRM Tool Lookup:** `"Look up customer profile for Rahul Sharma."`
* **Order Tool Lookup:** `"What is the status of order ORD-5001?"`
* **Guardrail Refusal:** `"Who won the 1998 FIFA World Cup?"`
