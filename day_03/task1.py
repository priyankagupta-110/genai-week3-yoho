from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

# Automatically loads GROQ_API_KEY from your .env file
load_dotenv()

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "hr_policy_collection"

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_db = Chroma(
    persist_directory=CHROMA_PATH,
    embedding_function=embeddings,
    collection_name=COLLECTION_NAME
)

# Uses your active Groq model (no API key needed in code)
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0)

PROMPT_TEXT = """Answer ONLY from the context below. Say "I don't know." if the answer is not in the context.
Do not guess, assume, or rely on outside knowledge.
When you answer, always cite the page number at the end in this exact format: (Source: page X).
When you say "I don't know.", do NOT include a source citation.

Context:
{context}

Question: {question}
Answer:"""

prompt = ChatPromptTemplate.from_template(PROMPT_TEXT)

def rag_answer(question):
    docs = vector_db.similarity_search(question, k=3)
    context_str = "\n\n".join(
        [f"[Page {d.metadata.get('page', 0) + 1}]: {d.page_content}" for d in docs]
    )
    chain = prompt | llm
    return chain.invoke({"context": context_str, "question": question}).content

def main():
    print("=== TASK 1: COMPLETE THE RAG ANSWER CHAIN ===\n")

    answerable = [
        "How many casual leaves per year?",
        "What is the notice period during probation?",
        "What are the standard office timings?",
        "How many sick leaves do employees get annually?",
        "What is the dress code policy on Fridays?"
    ]

    unanswerable = [
        "What is the CEO's favourite food?",
        "What is the office Wi-Fi password?",
        "Who won the 2024 T20 World Cup?",
        "What is the company's current share price?",
        "How many cars can fit in the basement parking?"
    ]

    print("--- 5 Answerable Questions ---")
    for q in answerable:
        print(f"Q: {q}\nA: {rag_answer(q)}\n")

    print("--- 5 Unanswerable Questions ---")
    refused_count = 0
    for q in unanswerable:
        ans = rag_answer(q)
        print(f"Q: {q}\nA: {ans}\n")
        if "i don't know" in ans.lower():
            refused_count += 1

    print(f"Refusal Score: {refused_count} / 5 unanswerable questions refused.")

if __name__ == "__main__":
    main()
