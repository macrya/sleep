"""Budgets Router Proxy"""
from fastapi import APIRouter, Request
import httpx
from shared.config.settings import get_settings

router = APIRouter()
settings = get_settings()

@router.post("/")
async def create_budget(body: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{settings.budget_service_url}/budgets", json=body)
        return response.json()

@router.get("/")
async def list_budgets(request: Request):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.budget_service_url}/budgets?{request.url.query}")
        return response.json()
