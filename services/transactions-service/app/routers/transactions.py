"""
Transactions Router
CRUD operations for transactions
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import List, Optional
from datetime import datetime, date
from pydantic import BaseModel, Field
import logging

from shared.config.database import get_db
from shared.models.transaction import Transaction, TransactionType, TransactionStatus
from shared.models.transaction import TransactionAudit

logger = logging.getLogger(__name__)
router = APIRouter()

# =============================================================================
# SCHEMAS
# =============================================================================

class TransactionCreate(BaseModel):
    """Transaction creation schema."""
    user_id: str
    business_id: str
    amount: float = Field(..., gt=0)
    type: str  # income or expense
    category_id: Optional[str] = None
    sub_category_id: Optional[str] = None
    payment_method: Optional[str] = None
    payment_reference: Optional[str] = None
    mpesa_receipt_number: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    receipt_url: Optional[str] = None
    date: datetime
    status: Optional[str] = "completed"
    tags: Optional[List[str]] = None
    metadata: Optional[dict] = None


class TransactionUpdate(BaseModel):
    """Transaction update schema."""
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[str] = None
    category_id: Optional[str] = None
    sub_category_id: Optional[str] = None
    payment_method: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    receipt_url: Optional[str] = None
    date: Optional[datetime] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None


class TransactionResponse(BaseModel):
    """Transaction response schema."""
    id: str
    user_id: str
    business_id: str
    amount: float
    type: str
    category_id: Optional[str]
    payment_method: Optional[str]
    payment_reference: Optional[str]
    mpesa_receipt_number: Optional[str]
    description: Optional[str]
    notes: Optional[str]
    date: datetime
    status: str
    tags: Optional[List[str]]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


# =============================================================================
# ENDPOINTS
# =============================================================================

@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new transaction.

    Args:
        transaction: Transaction data
        db: Database session

    Returns:
        Created transaction
    """
    try:
        # Create transaction
        new_transaction = Transaction(
            **transaction.model_dump(),
            created_by=transaction.user_id
        )

        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)

        # Create audit log
        audit = TransactionAudit(
            transaction_id=new_transaction.id,
            action="created",
            new_data=new_transaction.to_dict(),
            performed_by=transaction.user_id
        )
        db.add(audit)
        db.commit()

        logger.info(f"Transaction created: {new_transaction.id}")
        return new_transaction

    except Exception as e:
        db.rollback()
        logger.error(f"Error creating transaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[TransactionResponse])
async def list_transactions(
    business_id: Optional[str] = None,
    user_id: Optional[str] = None,
    type: Optional[str] = None,
    category_id: Optional[str] = None,
    payment_method: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    List transactions with filtering and pagination.

    Args:
        business_id: Filter by business
        user_id: Filter by user
        type: Filter by type (income/expense)
        category_id: Filter by category
        payment_method: Filter by payment method
        status: Filter by status
        start_date: Filter from date
        end_date: Filter to date
        search: Search in description
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session

    Returns:
        List of transactions
    """
    query = db.query(Transaction)

    # Apply filters
    if business_id:
        query = query.filter(Transaction.business_id == business_id)
    if user_id:
        query = query.filter(Transaction.user_id == user_id)
    if type:
        query = query.filter(Transaction.type == type)
    if category_id:
        query = query.filter(Transaction.category_id == category_id)
    if payment_method:
        query = query.filter(Transaction.payment_method == payment_method)
    if status:
        query = query.filter(Transaction.status == status)
    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)
    if search:
        query = query.filter(
            or_(
                Transaction.description.ilike(f"%{search}%"),
                Transaction.notes.ilike(f"%{search}%")
            )
        )

    # Order by date descending
    query = query.order_by(desc(Transaction.date))

    # Pagination
    transactions = query.offset(skip).limit(limit).all()

    return transactions


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific transaction by ID.

    Args:
        transaction_id: Transaction ID
        db: Database session

    Returns:
        Transaction details
    """
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return transaction


@router.put("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: str,
    transaction_update: TransactionUpdate,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Update a transaction.

    Args:
        transaction_id: Transaction ID
        transaction_update: Updated transaction data
        user_id: User performing the update
        db: Database session

    Returns:
        Updated transaction
    """
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Store old data for audit
    old_data = transaction.to_dict()

    # Update fields
    update_data = transaction_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(transaction, field, value)

    transaction.updated_by = user_id

    try:
        db.commit()
        db.refresh(transaction)

        # Create audit log
        audit = TransactionAudit(
            transaction_id=transaction.id,
            action="updated",
            old_data=old_data,
            new_data=transaction.to_dict(),
            performed_by=user_id
        )
        db.add(audit)
        db.commit()

        logger.info(f"Transaction updated: {transaction_id}")
        return transaction

    except Exception as e:
        db.rollback()
        logger.error(f"Error updating transaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: str,
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Delete a transaction.

    Args:
        transaction_id: Transaction ID
        user_id: User performing the deletion
        db: Database session

    Returns:
        No content
    """
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Store data for audit
    old_data = transaction.to_dict()

    try:
        # Create audit log before deletion
        audit = TransactionAudit(
            transaction_id=transaction.id,
            action="deleted",
            old_data=old_data,
            performed_by=user_id
        )
        db.add(audit)

        # Delete transaction
        db.delete(transaction)
        db.commit()

        logger.info(f"Transaction deleted: {transaction_id}")

    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting transaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/summary")
async def get_transaction_summary(
    business_id: str,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """
    Get transaction summary statistics.

    Args:
        business_id: Business ID
        start_date: Start date for filter
        end_date: End date for filter
        db: Database session

    Returns:
        Summary statistics
    """
    from sqlalchemy import func

    query = db.query(Transaction).filter(
        Transaction.business_id == business_id,
        Transaction.status == "completed"
    )

    if start_date:
        query = query.filter(Transaction.date >= start_date)
    if end_date:
        query = query.filter(Transaction.date <= end_date)

    # Calculate totals
    income_total = query.filter(Transaction.type == "income").with_entities(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).scalar()

    expense_total = query.filter(Transaction.type == "expense").with_entities(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).scalar()

    transaction_count = query.count()

    return {
        "total_income": float(income_total),
        "total_expenses": float(expense_total),
        "net_cashflow": float(income_total - expense_total),
        "transaction_count": transaction_count,
        "period": {
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None
        }
    }
