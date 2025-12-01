"""
Budget Service - Budget management and tracking
Port: 8006
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
import logging

from shared.config.settings import get_settings
from shared.config.database import init_db, get_db
from shared.models.budget import Budget, BudgetItem
from shared.utils.logger import setup_logging

settings = get_settings()
logger = setup_logging("budget-service")

app = FastAPI(title="Budget Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class BudgetCreate(BaseModel):
    business_id: str
    name: str
    description: Optional[str] = None
    period_type: str  # monthly, quarterly, yearly
    start_date: date
    end_date: date
    total_amount: float

class BudgetResponse(BaseModel):
    id: str
    business_id: str
    name: str
    period_type: str
    start_date: date
    end_date: date
    total_amount: float
    status: str

    class Config:
        from_attributes = True

@app.post("/budgets", response_model=BudgetResponse)
async def create_budget(budget: BudgetCreate, db: Session = Depends(get_db)):
    """Create a new budget."""
    new_budget = Budget(**budget.model_dump(), status="active")
    db.add(new_budget)
    db.commit()
    db.refresh(new_budget)
    logger.info(f"Budget created: {new_budget.id}")
    return new_budget

@app.get("/budgets", response_model=List[BudgetResponse])
async def list_budgets(business_id: str, db: Session = Depends(get_db)):
    """List all budgets for a business."""
    budgets = db.query(Budget).filter(Budget.business_id == business_id).all()
    return budgets

@app.get("/budgets/{budget_id}", response_model=BudgetResponse)
async def get_budget(budget_id: str, db: Session = Depends(get_db)):
    """Get a specific budget."""
    budget = db.query(Budget).filter(Budget.id == budget_id).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "budget-service"}

@app.on_event("startup")
async def startup():
    init_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8006, reload=settings.debug)
