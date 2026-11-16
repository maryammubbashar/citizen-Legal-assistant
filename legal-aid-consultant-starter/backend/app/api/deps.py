import logging
from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

import httpx
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from supabase_auth.errors import AuthApiError, AuthRetryableError

from app.db.session import transaction_session

logger = logging.getLogger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> UUID:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "unauthorized",
                "message": "A valid bearer token is required.",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    supabase = request.app.state.supabase
    if supabase is None:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_unavailable",
                "message": "Authentication is not configured.",
            },
        )

    try:
        user_response = await supabase.auth.get_user(credentials.credentials)
    except AuthApiError:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "unauthorized",
                "message": "The bearer token is invalid or expired.",
            },
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    except AuthRetryableError:
        logger.warning("Supabase Auth service is temporarily unavailable")
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_unavailable",
                "message": "Authentication could not be reached.",
            },
        ) from None
    except httpx.HTTPError:
        logger.warning("Supabase Auth request failed")
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_unavailable",
                "message": "Authentication could not be reached.",
            },
        ) from None

    if user_response is None or user_response.user is None:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "unauthorized",
                "message": "The bearer token is invalid or expired.",
            },
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        return UUID(user_response.user.id)
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail={
                "code": "unauthorized",
                "message": "The bearer token has an invalid subject.",
            },
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


async def get_db_session(
    request: Request,
    user_id: Annotated[UUID, Depends(get_current_user)],
) -> AsyncIterator[AsyncSession]:
    factory: async_sessionmaker[AsyncSession] | None = request.app.state.session_factory
    if factory is None:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "database_unavailable",
                "message": "Database access is not configured.",
            },
        )

    async with transaction_session(factory, "authenticated", user_id) as session:
        yield session


async def get_public_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    factory: async_sessionmaker[AsyncSession] | None = request.app.state.session_factory
    if factory is None:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "database_unavailable",
                "message": "Database access is not configured.",
            },
        )

    async with transaction_session(factory, "anon") as session:
        yield session


CurrentUser = Annotated[UUID, Depends(get_current_user)]
DatabaseSession = Annotated[AsyncSession, Depends(get_db_session)]
PublicDatabaseSession = Annotated[AsyncSession, Depends(get_public_db_session)]
