import time
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate

# Automatically loads GROQ_API_KEY from your .env file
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

def rewrite_and_retrieve(bad_query):
    """Bonus Challenge: Uses the LLM to rewrite vague/acronym queries before searching Chroma."""
    rewrite_prompt = f"""Rewrite this employee HR question into a clear, specific search query by expanding acronyms (e.g., CL -> Casual Leave, WFH -> Work From Home) and adding standard HR policy keywords. Return ONLY the rewritten query text.

Original Question: {bad_query}
Rewritten Query:"""
    better_query = llm.invoke(rewrite_prompt).content.strip()

    # Compare top retrieved page before vs. after query rewriting
    before_doc = vector_db.similarity_search(bad_query, k=1)[0]
    before_page = before_doc.metadata.get("page", 0) + 1

    after_doc = vector_db.similarity_search(better_query, k=1)[0]
    after_page = after_doc.metadata.get("page", 0) + 1

    print(f"Original Query:  '{bad_query}' -> Top Page: {before_page}")
    print(f"Rewritten Query: '{better_query}' -> Top Page: {after_page}")
    print(f"Retrieved Text:  {after_doc.page_content[:110]}...\n")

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
        time.sleep(2)
    full_time = time.time() - full_start

    print("\n=== SUMMARY (5 QUESTIONS ON < 20 PAGES) ===")
    print(f"RAG Time:           {rag_time:.2f}s | Est. Input Tokens: ~{rag_chars // 4}")
    print(f"Full Document Time: {full_time:.2f}s | Est. Input Tokens: ~{full_chars // 4}")

    print("\n=== BONUS CHALLENGE: QUERY REWRITING FOR 3 RETRIEVAL FAILURES ===")
    tricky_queries = [
        "Can unused CL roll over?",
        "What is the fee for a lost badge?",
        "How much internet money do I get?"
    ]
    for tq in tricky_queries:
        rewrite_and_retrieve(tq)
        time.sleep(1)

if __name__ == "__main__":
    main()
