"""Notifications Router Proxy"""
from fastapi import APIRouter
import httpx
from shared.config.settings import get_settings

router = APIRouter()
settings = get_settings()

@router.post("/send")
async def send_notification(body: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{settings.notifications_service_url}/send", json=body)
        return response.json()
