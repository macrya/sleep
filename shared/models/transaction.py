"""
Transaction Models
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Numeric, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.sql import func
import uuid
import enum

from shared.config.database import Base


class TransactionType(str, enum.Enum):
    """Transaction type enumeration."""
    INCOME = "income"
    EXPENSE = "expense"


class TransactionStatus(str, enum.Enum):
    """Transaction status enumeration."""
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RECONCILED = "reconciled"


class Transaction(Base):
    """Transaction model."""

    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    business_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    amount = Column(Numeric(15, 2), nullable=False)
    type = Column(String(20), nullable=False, index=True)
    category_id = Column(UUID(as_uuid=True), index=True)
    sub_category_id = Column(UUID(as_uuid=True))
    payment_method = Column(String(50), index=True)
    payment_reference = Column(String(100), index=True)
    mpesa_receipt_number = Column(String(50), index=True)
    description = Column(String)
    notes = Column(String)
    receipt_url = Column(String(500))
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(String(20), default=TransactionStatus.COMPLETED.value, index=True)
    tags = Column(ARRAY(String))
    metadata = Column(JSONB)
    is_recurring = Column(Boolean, default=False)
    recurring_id = Column(UUID(as_uuid=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    updated_by = Column(UUID(as_uuid=True))

    def __repr__(self):
        return f"<Transaction(id={self.id}, type={self.type}, amount={self.amount})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "business_id": str(self.business_id),
            "amount": float(self.amount),
            "type": self.type,
            "category_id": str(self.category_id) if self.category_id else None,
            "sub_category_id": str(self.sub_category_id) if self.sub_category_id else None,
            "payment_method": self.payment_method,
            "payment_reference": self.payment_reference,
            "mpesa_receipt_number": self.mpesa_receipt_number,
            "description": self.description,
            "notes": self.notes,
            "receipt_url": self.receipt_url,
            "date": self.date.isoformat() if self.date else None,
            "status": self.status,
            "tags": self.tags,
            "metadata": self.metadata,
            "is_recurring": self.is_recurring,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class Category(Base):
    """Category model."""

    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), index=True)
    name = Column(String(100), nullable=False)
    type = Column(String(20), nullable=False, index=True)
    parent_id = Column(UUID(as_uuid=True), index=True)
    description = Column(String)
    icon = Column(String(50))
    color = Column(String(20))
    is_system = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    display_order = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name}, type={self.type})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "business_id": str(self.business_id) if self.business_id else None,
            "name": self.name,
            "type": self.type,
            "parent_id": str(self.parent_id) if self.parent_id else None,
            "description": self.description,
            "icon": self.icon,
            "color": self.color,
            "is_system": self.is_system,
            "is_active": self.is_active,
            "display_order": self.display_order,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class TransactionAudit(Base):
    """Transaction audit log model."""

    __tablename__ = "transaction_audit"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transaction_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    action = Column(String(50), nullable=False)
    old_data = Column(JSONB)
    new_data = Column(JSONB)
    performed_by = Column(UUID(as_uuid=True))
    ip_address = Column(String(45))
    user_agent = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    def __repr__(self):
        return f"<TransactionAudit(id={self.id}, transaction_id={self.transaction_id}, action={self.action})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "transaction_id": str(self.transaction_id),
            "action": self.action,
            "old_data": self.old_data,
            "new_data": self.new_data,
            "performed_by": str(self.performed_by) if self.performed_by else None,
            "ip_address": self.ip_address,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }
