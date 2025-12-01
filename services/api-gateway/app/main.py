"""
API Gateway Service - Main Application
Handles authentication, routing, rate limiting, and request aggregation
Port: 8000
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import time
import logging

from app.routers import auth, transactions, mpesa, analytics, reports, notifications, budgets
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.logging import LoggingMiddleware
from app.middleware.authentication import AuthenticationMiddleware
from shared.config.settings import get_settings
from shared.utils.logger import setup_logging

# Initialize settings and logging
settings = get_settings()
logger = setup_logging("api-gateway")

# Create FastAPI application
app = FastAPI(
    title="EAPH Cashflow API Gateway",
    description="API Gateway for Cashflow & Expenditure Analysis System",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# =============================================================================
# MIDDLEWARE CONFIGURATION
# =============================================================================

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host Middleware (Production)
if settings.is_production:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"]  # Configure appropriately
    )

# Custom Middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthenticationMiddleware)

# =============================================================================
# EXCEPTION HANDLERS
# =============================================================================

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions."""
    logger.warning(
        f"HTTP {exc.status_code}: {exc.detail}",
        extra={"path": request.url.path, "method": request.method}
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.status_code,
                "message": exc.detail,
                "path": request.url.path
            }
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors."""
    logger.warning(
        f"Validation error: {exc.errors()}",
        extra={"path": request.url.path, "method": request.method}
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": 422,
                "message": "Validation error",
                "details": exc.errors()
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(
        f"Unexpected error: {str(exc)}",
        exc_info=True,
        extra={"path": request.url.path, "method": request.method}
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": 500,
                "message": "Internal server error" if settings.is_production else str(exc)
            }
        }
    )

# =============================================================================
# HEALTH CHECK & STATUS ENDPOINTS
# =============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for load balancers."""
    return {
        "status": "healthy",
        "service": "api-gateway",
        "timestamp": time.time()
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "service": "EAPH Cashflow API Gateway",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs" if settings.debug else "Disabled in production"
    }


@app.get("/api/v1/status", tags=["Status"])
async def api_status():
    """API status endpoint."""
    return {
        "api_version": "v1",
        "environment": settings.app_env,
        "services": {
            "transactions": "operational",
            "mpesa": "operational",
            "analytics": "operational",
            "reports": "operational",
            "notifications": "operational",
            "budgets": "operational"
        }
    }

# =============================================================================
# ROUTER REGISTRATION
# =============================================================================

# Authentication routes
app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

# Transaction routes
app.include_router(
    transactions.router,
    prefix="/api/v1/transactions",
    tags=["Transactions"]
)

# M-Pesa routes
app.include_router(
    mpesa.router,
    prefix="/api/v1/mpesa",
    tags=["M-Pesa"]
)

# Analytics routes
app.include_router(
    analytics.router,
    prefix="/api/v1/analytics",
    tags=["Analytics"]
)

# Reports routes
app.include_router(
    reports.router,
    prefix="/api/v1/reports",
    tags=["Reports"]
)

# Notifications routes
app.include_router(
    notifications.router,
    prefix="/api/v1/notifications",
    tags=["Notifications"]
)

# Budget routes
app.include_router(
    budgets.router,
    prefix="/api/v1/budgets",
    tags=["Budgets"]
)

# =============================================================================
# STARTUP & SHUTDOWN EVENTS
# =============================================================================

@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info("Starting API Gateway...")
    logger.info(f"Environment: {settings.app_env}")
    logger.info(f"Debug mode: {settings.debug}")

    # Initialize database connection
    from shared.config.database import init_db
    init_db()
    logger.info("Database connection initialized")

    # Initialize Redis connection
    from shared.utils.cache import get_redis_client
    try:
        get_redis_client().ping()
        logger.info("Redis connection successful")
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")

    logger.info("API Gateway started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("Shutting down API Gateway...")

    # Close database connections
    from shared.config.database import close_db_connections
    close_db_connections()
    logger.info("Database connections closed")

    logger.info("API Gateway shut down successfully")

# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
        access_log=True
    )
