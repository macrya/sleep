"""M-Pesa Router Proxy"""
from fastapi import APIRouter, Request
import httpx
from shared.config.settings import get_settings

router = APIRouter()
settings = get_settings()

@router.post("/stk-push")
async def stk_push(request: Request, body: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{settings.mpesa_service_url}/stk-push/", json=body)
        return response.json()

@router.post("/stk-push/callback")
async def stk_push_callback(request: Request):
    body = await request.json()
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{settings.mpesa_service_url}/stk-push/callback", json=body)
        return response.json()

@router.get("/stk-push/query/{checkout_request_id}")
async def query_stk_push(checkout_request_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.mpesa_service_url}/stk-push/query/{checkout_request_id}")
        return response.json()
