"""Reports Router Proxy"""
from fastapi import APIRouter
import httpx
from shared.config.settings import get_settings

router = APIRouter()
settings = get_settings()

@router.post("/generate")
async def generate_report(body: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{settings.reports_service_url}/generate", json=body)
        return response.json()
