# System Architecture Diagram

```mermaid
flowchart LR
    UI["Frontend UI\n(HTML/JS or React)"] <-->|HTTP / JSON\nCORS Enabled| API["FastAPI Backend\n(/chat, /documents, /draft-email)"]

    subgraph Backend Services & Storage
        API <-->|Semantic Retrieval| VS[("Vector Store\n(Document Chunks)")]
        API <-->|Function / Tool Calls| CRM["CRM & Order Tools\n(Customer & Order Logic)"]
        CRM <-->|SQL Queries| PG[("PostgreSQL\n(CRM, Orders & Sessions)")]
        API <-->|Structured JSON| LLM["LLM Engine\n(Pydantic Output)"]
    end
```
