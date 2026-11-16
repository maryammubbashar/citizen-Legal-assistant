from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "backend",
        "timestamp": datetime.now(UTC).isoformat(),
    }


@router.get("/health/db")
@router.get("/api/db-status", include_in_schema=False)
async def database_health(request: Request) -> dict[str, str]:
    engine: AsyncEngine | None = request.app.state.db_engine
    if engine is None:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "database_unavailable",
                "message": "Database access is not configured.",
            },
        )

    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "database_unavailable",
                "message": "Database health check failed.",
            },
        ) from None
    return {"status": "ok", "service": "postgresql"}
