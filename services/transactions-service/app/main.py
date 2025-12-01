"""
Transactions Service - Main Application
Handles transaction CRUD, categorization, and reconciliation
Port: 8001
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time

from app.routers import transactions, categories
from shared.config.settings import get_settings
from shared.config.database import init_db
from shared.utils.logger import setup_logging

# Initialize settings and logging
settings = get_settings()
logger = setup_logging("transactions-service")

# Create FastAPI application
app = FastAPI(
    title="Transactions Service",
    description="Transaction management and categorization service",
    version="1.0.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(transactions.router, prefix="/transactions", tags=["Transactions"])
app.include_router(categories.router, prefix="/categories", tags=["Categories"])

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "transactions-service",
        "timestamp": time.time()
    }

@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info("Starting Transactions Service...")
    init_db()
    logger.info("Transactions Service started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("Shutting down Transactions Service...")
    from shared.config.database import close_db_connections
    close_db_connections()
    logger.info("Transactions Service shut down successfully")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=settings.debug)
