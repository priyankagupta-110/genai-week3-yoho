# GenAI Application Development: Week 4 - Day 3 (RAG Pipeline & Failure Analysis)

A beginner-friendly Retrieval-Augmented Generation (RAG) project built with LangChain, ChromaDB, and OpenAI. This project loads a 20-page HR Policy PDF, chunks and embeds the text into a persistent vector database, enforces anti-hallucination prompting with page citations, and evaluates retrieval vs. generation failures.

## 📁 Project Structure
```text
rag-week4-day3/
├── data/
│   └── hr_policy.pdf          # ~20-page source document
├── chroma_db/                 # Local persistent Chroma vector store (auto-generated)
├── .env                       # Environment variables (OPENAI_API_KEY)
├── .gitignore                 # Excludes venv, .env, and chroma_db
├── requirements.txt           # Python dependencies
├── task3_4_pipeline.py        # Loads PDF, tests chunk sizes, embeds & persists to Chroma
├── task1_2_rag_chain.py       # Grounded QA chain, refusal testing & Full-Doc comparison
└── README.md                  # Project documentation
```

## 🛠️ Step-by-Step Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com
cd rag-week4-day3
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install langchain langchain-community langchain-openai langchain-chroma chromadb pypdf python-dotenv
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your API key:
```env
OPENAI_API_KEY=your_api_key_here
```

### 5. Add Your PDF Document
Place any ~20-page PDF (such as a company HR policy) inside the `data/` folder and name it `hr_policy.pdf`.

---

## 🚀 How to Run

### Step 1: Build the Vector Database (Tasks 3 & 4)
Run the ingestion and retrieval pipeline first to chunk the PDF, compare chunk sizes (`256`, `512`, `1024`), and save embeddings to disk:
```bash
python task3_4_pipeline.py
```

### Step 2: Run the Grounded Answer Chain & Benchmark (Tasks 1 & 2)
Run the QA chain to test answerable/unanswerable questions, verify refusal behavior, and compare RAG vs. Full-Document context performance:
```bash
python task1_2_rag_chain.py
```

---

## 🧠 Key Concepts Implemented
* **Document Loading & Recursive Chunking:** Uses `PyPDFLoader` and `RecursiveCharacterTextSplitter` with overlap to prevent context loss across chunk boundaries.
* **Vector Persistence (`Chroma`):** Stores embeddings locally with `source` and `page` metadata so data can be reloaded instantly without re-embedding.
* **Anti-Hallucination Grounding:** Uses `temperature=0` and strict system instructions to ensure answers cite page numbers and refuse out-of-context queries (`"I don't know."`).
* **Failure Taxonomy:** Categorizes errors into **Retrieval Failures** (fixed via chunking/search tweaks) and **Generation Failures** (fixed via prompt engineering).
