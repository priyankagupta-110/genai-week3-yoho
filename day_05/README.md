# Integrated AI Assistant (Week 4 - Day 5)

## 1. Purpose
An end-to-end **Integrated AI Assistant** built with FastAPI that combines document Q&A (RAG), live CRM and order status tool lookups, strict refusal handling for out-of-scope queries, structured email drafting, and a lightweight web frontend.

## 2. Architecture Sketch
```mermaid
flowchart LR
    UI["Frontend UI (HTML/JS)"] <-->|REST API + CORS| API["FastAPI Backend"]
    API <--> VS[("Vector Store")]
    API <--> CRM["CRM & Order Tools"]
    CRM <--> PG[("PostgreSQL")]
    API <--> LLM["LLM (Pydantic Structured Output)"]
```

## 3. Setup Steps
1. **Clone the repository and navigate to the project directory:**
   ```bash
   git clone <your-repo-url>
   cd day_05
   ```
2. **Create and activate a virtual environment (optional):**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn python-multipart requests pytest pydantic
   ```
4. **Configure environment variables:**
   Copy `.env.example` to `.env` and fill in your values.

## 4. Environment Variables

| Variable | Description | Example Value |
|---|---|---|
| `OPENAI_API_KEY` | API key for the LLM provider | `sk-...` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost:5432/assistant_db` |
| `ALLOWED_ORIGINS` | Comma-separated allowed frontend origins for CORS | `http://127.0.0.1:5500` |

## 5. How to Run
1. **Start the FastAPI backend:**
   ```bash
   python -m uvicorn app.main:app --reload
   ```
2. **Open API documentation:** Visit `http://127.0.0`
3. **Open the Frontend UI:** Open `task_4/index.html` using VS Code Live Server (`http://127.0.0`).
4. **Run End-to-End & Unit Tests:**
   ```bash
   python task_1/task_1_e2e.py
   python -m pytest task_1/task_1_unit_tests.py -v
   ```

## 6. Example Questions
* **Document Q&A:** *"What is the company return policy window?"*
* **CRM Lookup:** *"Look up customer profile for Rahul Sharma."* or *"What is the loyalty tier for customer CUST-102?"*
* **Order Lookup:** *"What is the status of order ORD-5001?"*
* **Refusal Test:** *"Who won the 1998 FIFA World Cup?"* (Politely refuses out-of-scope questions)
