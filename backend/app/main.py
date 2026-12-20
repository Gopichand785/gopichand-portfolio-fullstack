from datetime import datetime, timezone
from pathlib import Path
import logging
import sqlite3
import smtplib
import ssl
from contextlib import closing
from email.message import EmailMessage
from fastapi import BackgroundTasks
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Gopichand Bagadi Portfolio API",
    version="1.0.0",
    description="Backend API for the Gopichand Bagadi professional portfolio.",
)

frontend_origins = os.getenv("FRONTEND_ORIGINS", "https://gopichand-portfolio-fullstack.vercel.app,")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip().rstrip("/") for origin in frontend_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ContactRequest(BaseModel):
    model_config = {"str_strip_whitespace": True}
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    message: str = Field(min_length=10, max_length=5000)

@app.get("/")
def root():
    return {"message": "Gopichand Bagadi Portfolio API", "docs": "/docs", "health": "/api/health"}

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "portfolio-api", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.get("/api/feedback")
def feedback_info():
    return {"message": "Use POST /api/feedback to submit feedback. Submissions are private."}

class Feedback(ContactRequest):
    grade: int = Field(strict=True, ge=1, le=5)


DB = Path(os.getenv("PORTFOLIO_DB") or Path(__file__).resolve().parents[1] / "data/portfolio.sqlite3")


DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")


def store_submission(kind, payload, row_id=None, status=None):
    values = (kind, payload.name, str(payload.email), payload.message, getattr(payload, "grade", None))
    if DATABASE_URL:
        import psycopg
        with psycopg.connect(DATABASE_URL, connect_timeout=8, prepare_threshold=None) as db:
            if row_id is not None:
                db.execute("UPDATE submissions SET notification=%s WHERE id=%s", (status, row_id))
                return
            db.execute("""CREATE TABLE IF NOT EXISTS submissions (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                kind TEXT NOT NULL, name TEXT NOT NULL, email TEXT NOT NULL,
                message TEXT NOT NULL, grade INTEGER CHECK (grade BETWEEN 1 AND 5),
                received_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                notification TEXT DEFAULT 'pending'
            )""")
            return db.execute("""INSERT INTO submissions(kind,name,email,message,grade)
                VALUES (%s,%s,%s,%s,%s) RETURNING id""", values).fetchone()[0]

    if os.getenv("VERCEL"):
        logger.error("Configure DATABASE_URL on the backend deployment.")
        raise RuntimeError("Persistent storage unavailable")
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB)) as db, db:
        if row_id is not None:
            db.execute("UPDATE submissions SET notification=? WHERE id=?", (status, row_id))
            return
        db.execute("""CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY, kind TEXT NOT NULL, name TEXT NOT NULL,
            email TEXT NOT NULL, message TEXT NOT NULL, grade INTEGER,
            received_at TEXT DEFAULT CURRENT_TIMESTAMP, notification TEXT DEFAULT 'pending'
        )""")
        return db.execute("""INSERT INTO submissions(kind,name,email,message,grade)
            VALUES (?,?,?,?,?)""", values).lastrowid


def notify(row_id, kind, payload):
    status = "disabled"
    required_settings = ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "SMTP_FROM", "OWNER_EMAIL")
    missing_settings = [key for key in required_settings if not os.getenv(key, "").strip()]
    if not missing_settings:
        status = "failed"
        try:
            mail = EmailMessage()
            mail["From"] = os.environ["SMTP_FROM"]
            mail["To"] = os.environ["OWNER_EMAIL"]
            mail["Reply-To"] = str(payload.email)
            mail["Subject"] = f"Portfolio {kind} #{row_id}"
            grade = f"Grade: {payload.grade}/5" if isinstance(payload, Feedback) else ""
            mail.set_content(f"{payload.name} <{payload.email}>\n{grade}\n\n{payload.message}")
            with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587")), timeout=10) as smtp:
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
                smtp.send_message(mail)
                status = "sent"
                logger.info("Email notification sent for submission %s.", row_id)
        except (smtplib.SMTPException, OSError, ValueError) as exc:
            logger.warning(
                "Email notification failed for submission %s (%s).",
                row_id,
                type(exc).__name__,
            )
    else:
        logger.warning(
            "Email notification disabled for submission %s; missing settings: %s.",
            row_id,
            ", ".join(missing_settings),
        )
    try:
        store_submission(kind, payload, row_id, status)
    except Exception as exc:
        logger.warning("Notification status update failed (%s)", type(exc).__name__)


def save(payload, tasks):
    kind = "feedback" if isinstance(payload, Feedback) else "contact"
    try:
        row_id = store_submission(kind, payload)
    except Exception as exc:
        logger.error("Submission storage failed (%s)", type(exc).__name__)
        raise HTTPException(503, "Could not save. Please email directly.") from exc
    tasks.add_task(notify, row_id, kind, payload)
    return {"status": "received", "message": "Thank you. Your message has been recorded."}


@app.post("/api/contact", status_code=201)
def submit_contact(payload: ContactRequest, tasks: BackgroundTasks):
    return save(payload, tasks)


@app.post("/api/feedback", status_code=201)
def submit_feedback(payload: Feedback, tasks: BackgroundTasks):
    return save(payload, tasks)
