"""Analytics Router Proxy"""
from fastapi import APIRouter, Request
import httpx
from shared.config.settings import get_settings

router = APIRouter()
settings = get_settings()

@router.get("/cashflow")
async def cashflow(request: Request):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.analytics_service_url}/analytics/cashflow?{request.url.query}")
        return response.json()

@router.get("/expenditure")
async def expenditure(request: Request):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.analytics_service_url}/analytics/expenditure?{request.url.query}")
        return response.json()

@router.get("/trends")
async def trends(request: Request):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.analytics_service_url}/analytics/trends?{request.url.query}")
        return response.json()
