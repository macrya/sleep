"""
M-Pesa Payment Service - Main Application
Handles M-Pesa API integration (STK Push, C2B, B2C, B2B)
Port: 8004
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import time

from app.routers import stk_push, c2b, b2c
from shared.config.settings import get_settings
from shared.config.database import init_db
from shared.utils.logger import setup_logging

settings = get_settings()
logger = setup_logging("mpesa-service")

app = FastAPI(
    title="M-Pesa Payment Service",
    description="M-Pesa integration service for payments and callbacks",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stk_push.router, prefix="/stk-push", tags=["STK Push"])
app.include_router(c2b.router, prefix="/c2b", tags=["C2B"])
app.include_router(b2c.router, prefix="/b2c", tags=["B2C"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "mpesa-service", "timestamp": time.time()}

@app.on_event("startup")
async def startup_event():
    logger.info("Starting M-Pesa Service...")
    init_db()
    logger.info("M-Pesa Service started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down M-Pesa Service...")
    from shared.config.database import close_db_connections
    close_db_connections()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8004, reload=settings.debug)
