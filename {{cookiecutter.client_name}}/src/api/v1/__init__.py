from fastapi import APIRouter

from src.api.v1.lifecycle_routes import router as lifecycle_router

api_v1_router = APIRouter()
api_v1_router.include_router(lifecycle_router)
