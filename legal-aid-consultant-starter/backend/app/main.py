from contextlib import asynccontextmanager
from datetime import datetime, timezone
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
engine = create_engine(DATABASE_URL, pool_pre_ping=True) if DATABASE_URL else None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # A small table used only to prove that the API can write to PostgreSQL.
    if engine is not None:
        with engine.begin() as connection:
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS app_status (
                    id SERIAL PRIMARY KEY,
                    message TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """))
    yield
    if engine is not None:
        engine.dispose()


app = FastAPI(
    title="Legal Aid Consultant API",
    description="Starter API for the Legal Aid Consultant FYP.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TestMessage(BaseModel):
    message: str = Field(min_length=1, max_length=500)


@app.get("/")
def root():
    return {
        "project": "Legal Aid Consultant",
        "message": "Backend is running.",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "backend", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/db-status")
def db_status():
    if engine is None:
        raise HTTPException(status_code=503, detail="DATABASE_URL is missing. Configure backend/.env.")
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "service": "postgresql", "database": "connected"}
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {str(exc).splitlines()[0]}")


@app.post("/api/test-message")
def save_test_message(payload: TestMessage):
    if engine is None:
        raise HTTPException(status_code=503, detail="DATABASE_URL is missing. Configure backend/.env.")
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("INSERT INTO app_status (message) VALUES (:message) RETURNING id, message, created_at"),
                {"message": payload.message},
            ).mappings().one()
        return {
            "status": "saved",
            "record": {
                "id": result["id"],
                "message": result["message"],
                "created_at": result["created_at"].isoformat(),
            },
        }
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail=f"Could not save test message: {str(exc).splitlines()[0]}")
