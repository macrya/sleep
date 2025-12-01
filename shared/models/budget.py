"""
Budget Models
"""

from sqlalchemy import Column, String, Boolean, DateTime, Numeric, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from shared.config.database import Base


class Budget(Base):
    """Budget model."""

    __tablename__ = "budgets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(String)
    period_type = Column(String(20))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_amount = Column(Numeric(15, 2), nullable=False)
    status = Column(String(20), default='active', index=True)
    created_by = Column(UUID(as_uuid=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Budget(id={self.id}, name={self.name}, status={self.status})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "business_id": str(self.business_id),
            "name": self.name,
            "description": self.description,
            "period_type": self.period_type,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "total_amount": float(self.total_amount),
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class BudgetItem(Base):
    """Budget item model."""

    __tablename__ = "budget_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    budget_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    category_id = Column(UUID(as_uuid=True), index=True)
    allocated_amount = Column(Numeric(15, 2), nullable=False)
    spent_amount = Column(Numeric(15, 2), default=0)
    remaining_amount = Column(Numeric(15, 2))
    alert_threshold = Column(Numeric(5, 2), default=80)
    alert_triggered = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<BudgetItem(id={self.id}, budget_id={self.budget_id})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "budget_id": str(self.budget_id),
            "category_id": str(self.category_id) if self.category_id else None,
            "allocated_amount": float(self.allocated_amount),
            "spent_amount": float(self.spent_amount) if self.spent_amount else 0,
            "remaining_amount": float(self.remaining_amount) if self.remaining_amount else None,
            "alert_threshold": float(self.alert_threshold),
            "alert_triggered": self.alert_triggered,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
