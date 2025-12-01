"""
Transactions Router Proxy
Forwards requests to Transactions Service
"""

from fastapi import APIRouter, Depends, Request
from typing import Optional
import httpx
import logging

from shared.config.settings import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()

TRANSACTIONS_SERVICE_URL = settings.transactions_service_url

async def proxy_request(request: Request, path: str, method: str = "GET", body: dict = None):
    """Proxy request to transactions service."""
    url = f"{TRANSACTIONS_SERVICE_URL}{path}"
    headers = dict(request.headers)

    async with httpx.AsyncClient(timeout=30.0) as client:
        if method == "GET":
            response = await client.get(url, headers=headers)
        elif method == "POST":
            response = await client.post(url, json=body, headers=headers)
        elif method == "PUT":
            response = await client.put(url, json=body, headers=headers)
        elif method == "DELETE":
            response = await client.delete(url, headers=headers)

        return response.json()

@router.post("/")
async def create_transaction(request: Request, body: dict):
    """Proxy to create transaction."""
    return await proxy_request(request, "/transactions/", "POST", body)

@router.get("/")
async def list_transactions(request: Request):
    """Proxy to list transactions."""
    path = f"/transactions/?{request.url.query}"
    return await proxy_request(request, path, "GET")

@router.get("/{transaction_id}")
async def get_transaction(request: Request, transaction_id: str):
    """Proxy to get transaction."""
    return await proxy_request(request, f"/transactions/{transaction_id}", "GET")

@router.put("/{transaction_id}")
async def update_transaction(request: Request, transaction_id: str, body: dict):
    """Proxy to update transaction."""
    return await proxy_request(request, f"/transactions/{transaction_id}", "PUT", body)

@router.delete("/{transaction_id}")
async def delete_transaction(request: Request, transaction_id: str):
    """Proxy to delete transaction."""
    return await proxy_request(request, f"/transactions/{transaction_id}", "DELETE")
