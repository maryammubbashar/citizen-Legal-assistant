import json
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def build_async_database_url(database_url: str) -> URL:
    url = make_url(database_url)
    if url.drivername in {"postgres", "postgresql", "postgresql+psycopg"}:
        url = url.set(drivername="postgresql+asyncpg")
    elif url.drivername != "postgresql+asyncpg":
        raise ValueError("DATABASE_URL must use PostgreSQL.")
    return url.update_query_dict({"prepared_statement_cache_size": "0"})


def create_database_pool(
    database_url: str,
) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(
        build_async_database_url(database_url),
        connect_args={
            "statement_cache_size": 0,
            "prepared_statement_cache_size": 0,
            "prepared_statement_name_func": lambda: f"__asyncpg_{uuid.uuid4()}__",
        },
        pool_size=5,
        max_overflow=0,
        pool_timeout=30,
        pool_recycle=1800,
        pool_pre_ping=True,
    )
    return engine, async_sessionmaker(engine, expire_on_commit=False)


async def set_rls_context(
    session: AsyncSession,
    role: Literal["anon", "authenticated"],
    user_id: UUID | None = None,
) -> None:
    role_statements = {
        "anon": text("SET LOCAL ROLE anon"),
        "authenticated": text("SET LOCAL ROLE authenticated"),
    }
    role_statement = role_statements.get(role)
    if role_statement is None:
        raise ValueError("Unsupported database role.")
    if role == "authenticated" and user_id is None:
        raise ValueError("An authenticated database role requires a user ID.")

    await session.execute(role_statement)
    if role == "authenticated":
        claims = json.dumps({"sub": str(user_id), "role": role})
        await session.execute(
            text("SELECT set_config('request.jwt.claim.sub', :user_id, true)"),
            {"user_id": str(user_id)},
        )
        await session.execute(
            text("SELECT set_config('request.jwt.claim.role', :role, true)"),
            {"role": role},
        )
        await session.execute(
            text("SELECT set_config('request.jwt.claims', :claims, true)"),
            {"claims": claims},
        )


@asynccontextmanager
async def transaction_session(
    factory: async_sessionmaker[AsyncSession],
    role: Literal["anon", "authenticated"],
    user_id: UUID | None = None,
) -> AsyncIterator[AsyncSession]:
    async with factory() as session:
        async with session.begin():
            await set_rls_context(session, role, user_id)
            yield session
