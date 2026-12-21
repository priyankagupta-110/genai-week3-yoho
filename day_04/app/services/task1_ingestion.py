import pymupdf  # PyMuPDF
from docx import Document as DocxDocument
import chromadb
from typing import List, Dict, Tuple
import io

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="assistant_docs")

uploaded_docs: List[Dict[str, str]] = []

def _sync_existing_docs():
    if uploaded_docs:
        return
    existing = collection.get(include=["metadatas"])
    seen = {}
    for meta in existing.get("metadatas") or []:
        if meta and "doc_id" in meta and "file" in meta:
            seen[meta["doc_id"]] = meta["file"]
    for doc_id, name in sorted(seen.items(), key=lambda x: int(x[0][1:]) if x[0][1:].isdigit() else 0):
        uploaded_docs.append({"id": doc_id, "name": name})

def extract_pages_from_pdf(file_bytes: bytes) -> List[Tuple[int, str]]:
    pages = []
    with pymupdf.open(stream=file_bytes, filetype="pdf") as pdf:
        for page_num, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append((page_num, text))
    return pages

def extract_pages_from_docx(file_bytes: bytes) -> List[Tuple[int, str]]:
    doc = DocxDocument(io.BytesIO(file_bytes))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    pages = []
    batch_size = 15
    for idx in range(0, len(paragraphs), batch_size):
        page_num = (idx // batch_size) + 1
        page_text = "\n".join(paragraphs[idx : idx + batch_size])
        pages.append((page_num, page_text))
    return pages

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def ingest_document(filename: str, file_bytes: bytes) -> Dict:
    _sync_existing_docs()
    
    if filename.lower().endswith(".pdf"):
        pages = extract_pages_from_pdf(file_bytes)
    elif filename.lower().endswith(".docx"):
        pages = extract_pages_from_docx(file_bytes)
    else:
        raise ValueError("Unsupported file type")

    doc_id = f"d{len(uploaded_docs) + 1}"
    all_chunks = []
    all_metadatas = []
    all_ids = []

    chunk_counter = 0
    for page_num, page_text in pages:
        chunks = chunk_text(page_text)
        for chunk in chunks:
            chunk_counter += 1
            all_chunks.append(chunk)
            all_metadatas.append({
                "doc_id": doc_id,
                "file": filename,
                "page": page_num
            })
            all_ids.append(f"{doc_id}_c{chunk_counter}")

    if all_chunks:
        collection.add(
            documents=all_chunks,
            metadatas=all_metadatas,
            ids=all_ids
        )

    uploaded_docs.append({"id": doc_id, "name": filename})
    return {"id": doc_id, "chunks": len(all_chunks)}

def list_documents() -> List[Dict[str, str]]:
    _sync_existing_docs()
    return uploaded_docs
