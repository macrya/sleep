"""
Analytics Service - Main Application
Provides cashflow analysis, trends, and insights
Port: 8002
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import time

from app.routers import analytics, dashboard
from shared.config.settings import get_settings
from shared.config.database import init_db
from shared.utils.logger import setup_logging

settings = get_settings()
logger = setup_logging("analytics-service")

app = FastAPI(title="Analytics Service", version="1.0.0")

app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "analytics-service", "timestamp": time.time()}

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Analytics Service...")
    init_db()

@app.on_event("shutdown")
async def shutdown_event():
    from shared.config.database import close_db_connections
    close_db_connections()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=settings.debug)
