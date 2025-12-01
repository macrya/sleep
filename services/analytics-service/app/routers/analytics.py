"""
Analytics Router - Cashflow and trend analysis
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, date, timedelta
from typing import Optional
import logging

from shared.config.database import get_read_db
from shared.models.transaction import Transaction

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/cashflow")
async def get_cashflow_analysis(
    business_id: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_read_db)
):
    """Get cashflow analysis for a business."""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()

    # Get income
    income = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        and_(
            Transaction.business_id == business_id,
            Transaction.type == "income",
            Transaction.status == "completed",
            Transaction.date >= start_date,
            Transaction.date <= end_date
        )
    ).scalar()

    # Get expenses
    expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        and_(
            Transaction.business_id == business_id,
            Transaction.type == "expense",
            Transaction.status == "completed",
            Transaction.date >= start_date,
            Transaction.date <= end_date
        )
    ).scalar()

    net_cashflow = float(income) - float(expenses)
    days = (end_date - start_date).days + 1
    burn_rate = float(expenses) / days if days > 0 else 0

    return {
        "total_income": float(income),
        "total_expenses": float(expenses),
        "net_cashflow": net_cashflow,
        "burn_rate": burn_rate,
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        }
    }

@router.get("/expenditure")
async def get_expenditure_breakdown(
    business_id: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_read_db)
):
    """Get expenditure breakdown by category."""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()

    # Group by category
    results = db.query(
        Transaction.category_id,
        func.count(Transaction.id).label("count"),
        func.sum(Transaction.amount).label("total")
    ).filter(
        and_(
            Transaction.business_id == business_id,
            Transaction.type == "expense",
            Transaction.status == "completed",
            Transaction.date >= start_date,
            Transaction.date <= end_date
        )
    ).group_by(Transaction.category_id).all()

    breakdown = []
    total_expenses = 0

    for result in results:
        amount = float(result.total)
        total_expenses += amount
        breakdown.append({
            "category_id": str(result.category_id) if result.category_id else "uncategorized",
            "count": result.count,
            "amount": amount
        })

    # Calculate percentages
    for item in breakdown:
        item["percentage"] = (item["amount"] / total_expenses * 100) if total_expenses > 0 else 0

    return {
        "total_expenses": total_expenses,
        "breakdown": sorted(breakdown, key=lambda x: x["amount"], reverse=True),
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
    }

@router.get("/trends")
async def get_trends(
    business_id: str,
    period: str = "monthly",  # daily, weekly, monthly
    months: int = 6,
    db: Session = Depends(get_read_db)
):
    """Get transaction trends over time."""
    end_date = date.today()
    start_date = end_date - timedelta(days=months * 30)

    # Group by period
    if period == "daily":
        date_trunc = func.date_trunc('day', Transaction.date)
    elif period == "weekly":
        date_trunc = func.date_trunc('week', Transaction.date)
    else:  # monthly
        date_trunc = func.date_trunc('month', Transaction.date)

    results = db.query(
        date_trunc.label("period"),
        Transaction.type,
        func.sum(Transaction.amount).label("total")
    ).filter(
        and_(
            Transaction.business_id == business_id,
            Transaction.status == "completed",
            Transaction.date >= start_date,
            Transaction.date <= end_date
        )
    ).group_by("period", Transaction.type).order_by("period").all()

    # Format results
    trends = {}
    for result in results:
        period_key = result.period.strftime("%Y-%m-%d")
        if period_key not in trends:
            trends[period_key] = {"income": 0, "expense": 0}
        trends[period_key][result.type] = float(result.total)

    return {
        "trends": [
            {
                "period": key,
                "income": value["income"],
                "expense": value["expense"],
                "net": value["income"] - value["expense"]
            }
            for key, value in sorted(trends.items())
        ],
        "summary": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "period_type": period
        }
    }
