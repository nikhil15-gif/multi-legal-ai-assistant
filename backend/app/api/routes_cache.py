"""
Cache Memory API Router for LegalSaathi AI.
Provides real-time cache statistics, performance metrics, and cache management.
"""

from fastapi import APIRouter
from app.services.cache_service import cache_service

router = APIRouter(prefix="/api/cache", tags=["Cache Memory"])


@router.get("/stats")
async def get_cache_stats():
    """Returns dual-layer cache memory metrics, hit counts, hit ratio %, and saved latency."""
    return cache_service.get_stats()


@router.post("/clear")
async def clear_cache():
    """Clears both in-memory LRU and SQLite cache persistence."""
    result = cache_service.clear()
    return result
