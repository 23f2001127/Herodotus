"""Top-level API router for version 1 endpoints."""

from fastapi import APIRouter

from app.api.v1.routes import auth, documents, health, intake, doctor

api_router = APIRouter()
api_router.include_router(auth.router, tags=["auth"])
api_router.include_router(health.router, tags=["health"])
api_router.include_router(documents.router)
api_router.include_router(intake.router)
api_router.include_router(doctor.router)
