from fastapi import APIRouter

from app.api.v1.routes import catalog, chat, conversations, health

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(catalog.router, tags=["catalog"])
api_router.include_router(conversations.router, tags=["conversations"])
api_router.include_router(chat.router, tags=["chat"])
