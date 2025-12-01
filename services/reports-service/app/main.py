"""
Reports Service - Report generation
Port: 8003
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
import time

from shared.config.settings import get_settings
from shared.config.database import init_db, get_db
from shared.utils.logger import setup_logging

settings = get_settings()
logger = setup_logging("reports-service")

app = FastAPI(title="Reports Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class ReportRequest(BaseModel):
    business_id: str
    report_type: str  # cashflow, profit_loss, expenditure
    format: str = "pdf"  # pdf, xlsx, csv
    start_date: Optional[str] = None
    end_date: Optional[str] = None

@app.post("/generate")
async def generate_report(request: ReportRequest, db: Session = Depends(get_db)):
    """Generate a financial report."""
    logger.info(f"Generating {request.report_type} report for business {request.business_id}")

    # In production, this would generate actual PDF/Excel reports
    # For now, return a mock response

    return {
        "report_id": "123e4567-e89b-12d3-a456-426614174000",
        "status": "generated",
        "download_url": f"/reports/download/123e4567-e89b-12d3-a456-426614174000.{request.format}",
        "generated_at": time.time()
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "reports-service"}

@app.on_event("startup")
async def startup():
    init_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8003, reload=settings.debug)
