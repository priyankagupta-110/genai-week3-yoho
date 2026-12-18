from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

load_dotenv()

PDF_PATH = "data/hr_policy.pdf"
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "hr_policy_collection"

def main():
    print("=== TASK 4: EMBED, STORE AND RETRIEVE ===")

    pages = PyPDFLoader(PDF_PATH).load()
    chunks = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50).split_documents(pages)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH,
        collection_name=COLLECTION_NAME
    )
    print("Chroma database persisted to disk.\n")

    reloaded_db = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME
    )

    def retrieve(query, k=3, source_filter=None):
        if source_filter:
            return reloaded_db.similarity_search_with_score(query, k=k, filter={"source": source_filter})
        return reloaded_db.similarity_search_with_score(query, k=k)

    questions = [
        "How many casual leaves per year?",
        "What is the notice period for resignation?",
        "What are the standard office working hours?",
        "Is work from home allowed?",
        "What is the maternity leave policy?"
    ]

    for q in questions:
        print(f"Q: {q}")
        results = retrieve(q, k=3)
        for rank, (doc, score) in enumerate(results, start=1):
            page_num = doc.metadata.get("page", 0) + 1
            print(f"  Rank {rank} | Page: {page_num} | Score: {score:.4f} | Text: {doc.page_content[:85]}...")
        print("-" * 60)

if __name__ == "__main__":
    main()