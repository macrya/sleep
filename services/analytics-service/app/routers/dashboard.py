"""
Dashboard Router - Dashboard metrics and overview
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date, timedelta
import httpx

from shared.config.database import get_read_db

router = APIRouter()

@router.get("/overview")
async def get_dashboard_overview(business_id: str, db: Session = Depends(get_read_db)):
    """Get dashboard overview with key metrics."""
    # In production, this would aggregate data from multiple sources
    # For now, return a simple overview structure

    today = date.today()
    month_start = date(today.year, today.month, 1)

    return {
        "business_id": business_id,
        "current_month": {
            "income": 0,
            "expenses": 0,
            "net_cashflow": 0,
            "transaction_count": 0
        },
        "trends": {
            "income_trend": 0,  # percentage change
            "expense_trend": 0
        },
        "top_categories": [],
        "recent_transactions": [],
        "alerts": []
    }
