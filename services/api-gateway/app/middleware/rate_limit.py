"""Rate Limiting Middleware"""
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, Response
import logging

logger = logging.getLogger(__name__)

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limiting middleware."""

    async def dispatch(self, request: Request, call_next):
        # In production, implement proper rate limiting with Redis
        # For now, just pass through
        response = await call_next(request)
        return response
