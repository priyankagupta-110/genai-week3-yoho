from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import documents, chat, email_draft

app = FastAPI(title="Integrated AI Assistant - Week 4 Day 5")

# Enable CORS securely (explicitly list allowed frontend origins instead of "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "null"  # Allows opening task_4/index.html directly from File Explorer
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(email_draft.router)

@app.get("/")
def health_check():
    return {"status": "ok"}
