from datetime import datetime, timezone
from pathlib import Path
import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

app = FastAPI(
    title="Gopichand Bagadi Portfolio API",
    version="1.0.0",
    description="Backend API for the Gopichand Bagadi professional portfolio.",
)

frontend_origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in frontend_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ContactRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    message: str = Field(min_length=10, max_length=5000)

@app.get("/")
def root():
    return {"message": "Gopichand Bagadi Portfolio API", "docs": "/docs", "health": "/api/health"}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "portfolio-api", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.post("/api/contact", status_code=201)
def submit_contact(payload: ContactRequest):
    """Store contact submissions locally as JSONL. Configure SMTP/email provider before production use."""
    data_dir = Path(__file__).resolve().parents[1] / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "name": payload.name,
        "email": str(payload.email),
        "message": payload.message,
        "received_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        with (data_dir / "contact_messages.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Could not save your message. Please email directly.") from exc
    return {"status": "received", "message": "Thank you. Your message has been recorded."}
