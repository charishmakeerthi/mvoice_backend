"""Main API router aggregating all v1 sub-routers."""

from fastapi import APIRouter

from app.api.v1 import analytics, audit, auth, calls, chat, documents, escalations, health, voice

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(chat.router)
api_router.include_router(voice.router)
api_router.include_router(documents.router)
api_router.include_router(calls.router)
api_router.include_router(escalations.router)
api_router.include_router(analytics.router)
api_router.include_router(audit.router)

