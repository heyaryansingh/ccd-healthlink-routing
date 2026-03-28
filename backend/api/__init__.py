"""API router package."""

from fastapi import APIRouter

from .exports import router as exports_router
from .mock import router as mock_router
from .orders import router as orders_router
from .rules import router as rules_router


def build_api_router() -> APIRouter:
    router = APIRouter()
    router.include_router(orders_router, prefix="/orders", tags=["orders"])
    router.include_router(exports_router, prefix="/exports", tags=["exports"])
    router.include_router(rules_router, prefix="/rules", tags=["rules"])
    router.include_router(mock_router, prefix="/mock", tags=["mock"])
    return router
