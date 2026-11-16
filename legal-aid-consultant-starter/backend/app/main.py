import logging
import logging.config
from contextlib import asynccontextmanager
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.logging import JsonFormatter
from app.core.rate_limit import limiter
from app.db import close_supabase_client, create_database_pool, create_supabase_client
from app.services.errors import ServiceError
from app.services.llm.base import LLMProvider
from app.services.llm.factory import create_llm_provider

logger = logging.getLogger(__name__)


def configure_logging() -> None:
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {"json": {"()": JsonFormatter}},
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "json",
                }
            },
            "root": {"level": "INFO", "handlers": ["console"]},
        }
    )


def error_payload(
    request: Request,
    code: str,
    message: str,
    details: Any = None,
) -> dict[str, Any]:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "request_id": getattr(request.state, "request_id", None),
    }
    if details is not None:
        error["details"] = details
    return {"error": error}


def create_app(settings: Settings | None = None) -> FastAPI:
    configure_logging()
    app_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine: AsyncEngine | None = None
        session_factory: async_sessionmaker[AsyncSession] | None = None
        supabase = None
        provider: LLMProvider | None = None
        app.state.db_engine = None
        app.state.session_factory = None
        app.state.supabase = None
        app.state.llm_provider = None
        app.state.settings = app_settings

        try:
            if app_settings.database_url is not None:
                engine, session_factory = create_database_pool(
                    app_settings.database_url.get_secret_value()
                )
                app.state.db_engine = engine
                app.state.session_factory = session_factory

            if (
                app_settings.supabase_url is not None
                and app_settings.supabase_anon_key is not None
            ):
                supabase = await create_supabase_client(app_settings)
                app.state.supabase = supabase

            provider = create_llm_provider(app_settings)
            app.state.llm_provider = provider
            yield
        finally:
            if provider is not None:
                provider.close()
            if supabase is not None:
                close_supabase_client(supabase)
            if engine is not None:
                await engine.dispose()

    app = FastAPI(
        title="Rahnuma Legal Guidance API",
        description="API for multilingual general legal information.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.limiter = limiter
    app.state.db_engine = None
    app.state.session_factory = None
    app.state.supabase = None
    app.state.llm_provider = None
    app.add_middleware(SlowAPIMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )
    app.include_router(api_router, prefix="/api/v1")

    @app.middleware("http")
    async def add_request_id(request: Request, call_next):
        request.state.request_id = uuid4().hex
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        if isinstance(exc.detail, dict):
            code = str(exc.detail.get("code", "request_failed"))
            message = str(
                exc.detail.get("message", "The request could not be completed.")
            )
        else:
            code = "not_found" if exc.status_code == 404 else "request_failed"
            message = str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload(request, code, message),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        details = [
            {"location": error["loc"], "type": error["type"]} for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=error_payload(
                request,
                "validation_error",
                "Request validation failed.",
                details,
            ),
        )

    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_exception_handler(
        request: Request,
        exc: RateLimitExceeded,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=429,
            content=error_payload(
                request,
                "rate_limited",
                "Too many requests. Please wait before trying again.",
            ),
        )

    @app.exception_handler(ServiceError)
    async def service_exception_handler(
        request: Request,
        exc: ServiceError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload(request, exc.code, exc.message),
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.error(
            "Unhandled API error",
            extra={
                "request_id": getattr(request.state, "request_id", None),
                "error_type": type(exc).__name__,
            },
        )
        return JSONResponse(
            status_code=500,
            content=error_payload(
                request,
                "internal_error",
                "An unexpected error occurred.",
            ),
        )

    @app.get("/")
    async def root() -> dict[str, str]:
        return {
            "project": "Rahnuma Legal Guidance",
            "message": "Backend is running.",
            "docs": "/docs",
        }

    @app.get("/health", include_in_schema=False)
    @app.get("/api/health", include_in_schema=False)
    async def legacy_health() -> dict[str, str]:
        return {"status": "ok", "service": "backend"}

    @app.get("/api/db-status", include_in_schema=False)
    async def legacy_database_health(request: Request) -> dict[str, str]:
        from app.api.v1.routes.health import database_health

        return await database_health(request)

    return app


app = create_app()
