from fastapi import FastAPI
from app.routers import task1_documents, task2_chat

app = FastAPI(title="Integrated AI Assistant")

app.include_router(task1_documents.router)
app.include_router(task2_chat.router)

@app.get("/")
def health_check():
    return {"status": "ok"}
