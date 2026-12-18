from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

PDF_PATH = "data/hr_policy.pdf"

def main():
    print("=== TASK 3: LOAD AND CHUNK DOCUMENTS ===")

    loader = PyPDFLoader(PDF_PATH)
    pages = loader.load()
    print(f"Pages: {len(pages)}")

    splitter_512 = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
    chunks_512 = splitter_512.split_documents(pages)
    print(f"Chunks (512/50): {len(chunks_512)}")

    chunks_256 = RecursiveCharacterTextSplitter(chunk_size=256, chunk_overlap=50).split_documents(pages)
    print(f"Chunks (256/50): {len(chunks_256)}")

    chunks_1024 = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=50).split_documents(pages)
    print(f"Chunks (1024/50): {len(chunks_1024)}")

    print("\n--- 3 Sample Chunks (from 512/50) ---")
    for i in range(3):
        page_num = chunks_512[i].metadata.get("page", 0) + 1
        print(f"Sample {i+1} (Page {page_num}): {chunks_512[i].page_content[:120]}...\n")

    print("--- What Overlap Does & Why It Matters ---")
    print("1. Overlap copies a small portion of characters from the end of one chunk into the start of the next.")
    print("2. It prevents sentences or rules sitting on chunk boundaries from being cut in half.")
    print("3. This keeps full context intact so vector search retrieves accurate matches.")

if __name__ == "__main__":
    main()