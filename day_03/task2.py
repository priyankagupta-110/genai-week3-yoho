import time
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

PDF_PATH = "data/hr_policy.pdf"
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "hr_policy_collection"

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_db = Chroma(
    persist_directory=CHROMA_PATH,
    embedding_function=embeddings,
    collection_name=COLLECTION_NAME
)

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)

PROMPT_TEXT = """You are a careful HR Policy Assistant. Read the entire context thoroughly to find the exact answer.
Answer ONLY from the context below. Say "I don't know." ONLY if the information is completely absent from the context.
When you find the answer, state it clearly and cite the page number at the end as (Source: page X).
When you say "I don't know.", do NOT include a source citation.

Context:
{context}

Question: {question}
Answer:"""

prompt = ChatPromptTemplate.from_template(PROMPT_TEXT)

def main():
    print("=== TASK 2: FULL DOCUMENT vs RAG COMPARISON ===\n")

    pages = PyPDFLoader(PDF_PATH).load()
    full_doc_context = "\n\n".join(
        [f"[Page {p.metadata.get('page', 0) + 1}]: {p.page_content}" for p in pages]
    )

    questions = [
        "How many casual leaves per year?",
        "What is the notice period for resignation?",
        "What are the standard office working hours?",
        "What is the maternity leave policy?",
        "What is the CEO's favourite food?"
    ]

    chain = prompt | llm

    rag_start = time.time()
    rag_chars = 0
    print("--- RAG Results ---")
    for q in questions:
        docs = vector_db.similarity_search(q, k=3)
        rag_ctx = "\n\n".join([f"[Page {d.metadata.get('page', 0) + 1}]: {d.page_content}" for d in docs])
        rag_chars += len(rag_ctx)
        ans = chain.invoke({"context": rag_ctx, "question": q}).content
        print(f"Q: {q} -> A: {ans}")
    rag_time = time.time() - rag_start

    full_start = time.time()
    full_chars = 0
    print("\n--- Full Document Results ---")
    for q in questions:
        full_chars += len(full_doc_context)
        ans = chain.invoke({"context": full_doc_context, "question": q}).content
        print(f"Q: {q} -> A: {ans}")
        time.sleep(2)  # Avoid Groq free-tier rate limits on large full-doc prompts
    full_time = time.time() - full_start

    print("\n=== SUMMARY (5 QUESTIONS ON < 20 PAGES) ===")
    print(f"RAG Time:           {rag_time:.2f}s | Est. Input Tokens: ~{rag_chars // 4}")
    print(f"Full Document Time: {full_time:.2f}s | Est. Input Tokens: ~{full_chars // 4}")

if __name__ == "__main__":
    main()
