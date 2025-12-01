"""
M-Pesa Models
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Numeric, Date
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid

from shared.config.database import Base


class MPesaSTKRequest(Base):
    """M-Pesa STK Push request model."""

    __tablename__ = "mpesa_stk_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True))
    merchant_request_id = Column(String(100), unique=True, index=True)
    checkout_request_id = Column(String(100), unique=True, index=True)
    phone_number = Column(String(15), nullable=False, index=True)
    amount = Column(Numeric(15, 2), nullable=False)
    account_reference = Column(String(100))
    transaction_desc = Column(String(200))
    status = Column(String(20), default='pending', index=True)
    result_code = Column(String(10))
    result_desc = Column(String)
    mpesa_receipt_number = Column(String(50), index=True)
    transaction_date = Column(DateTime(timezone=True))
    callback_received = Column(Boolean, default=False)
    callback_data = Column(JSONB)
    transaction_id = Column(UUID(as_uuid=True))
    retries = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<MPesaSTKRequest(id={self.id}, checkout_request_id={self.checkout_request_id})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "business_id": str(self.business_id) if self.business_id else None,
            "merchant_request_id": self.merchant_request_id,
            "checkout_request_id": self.checkout_request_id,
            "phone_number": self.phone_number,
            "amount": float(self.amount),
            "account_reference": self.account_reference,
            "transaction_desc": self.transaction_desc,
            "status": self.status,
            "result_code": self.result_code,
            "result_desc": self.result_desc,
            "mpesa_receipt_number": self.mpesa_receipt_number,
            "transaction_date": self.transaction_date.isoformat() if self.transaction_date else None,
            "callback_received": self.callback_received,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class MPesaC2BPayment(Base):
    """M-Pesa C2B payment model."""

    __tablename__ = "mpesa_c2b_payments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True), index=True)
    transaction_type = Column(String(50))
    trans_id = Column(String(50), unique=True, nullable=False, index=True)
    trans_time = Column(DateTime(timezone=True), nullable=False, index=True)
    trans_amount = Column(Numeric(15, 2), nullable=False)
    business_short_code = Column(String(20), nullable=False)
    bill_ref_number = Column(String(100), index=True)
    invoice_number = Column(String(100))
    org_account_balance = Column(Numeric(15, 2))
    third_party_trans_id = Column(String(100))
    msisdn = Column(String(15), nullable=False, index=True)
    first_name = Column(String(100))
    middle_name = Column(String(100))
    last_name = Column(String(100))
    processed = Column(Boolean, default=False, index=True)
    transaction_id = Column(UUID(as_uuid=True))
    raw_data = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<MPesaC2BPayment(id={self.id}, trans_id={self.trans_id})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "business_id": str(self.business_id) if self.business_id else None,
            "transaction_type": self.transaction_type,
            "trans_id": self.trans_id,
            "trans_time": self.trans_time.isoformat() if self.trans_time else None,
            "trans_amount": float(self.trans_amount),
            "business_short_code": self.business_short_code,
            "bill_ref_number": self.bill_ref_number,
            "msisdn": self.msisdn,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "processed": self.processed,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class MPesaB2CRequest(Base):
    """M-Pesa B2C request model."""

    __tablename__ = "mpesa_b2c_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True))
    conversation_id = Column(String(100), unique=True, index=True)
    originator_conversation_id = Column(String(100), unique=True)
    command_id = Column(String(50))
    amount = Column(Numeric(15, 2), nullable=False)
    party_a = Column(String(20))
    party_b = Column(String(15), index=True)
    remarks = Column(String(200))
    occasion = Column(String(200))
    result_type = Column(Integer)
    result_code = Column(Integer)
    result_desc = Column(String)
    transaction_id = Column(String(50))
    transaction_receipt = Column(String(50))
    transaction_completed_time = Column(DateTime(timezone=True))
    receiver_party_public_name = Column(String(200))
    b2c_charges_paid_amount = Column(Numeric(15, 2))
    b2c_recipient_amount = Column(Numeric(15, 2))
    b2c_utility_account_funds = Column(Numeric(15, 2))
    b2c_working_account_funds = Column(Numeric(15, 2))
    status = Column(String(20), default='pending', index=True)
    system_transaction_id = Column(UUID(as_uuid=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<MPesaB2CRequest(id={self.id}, conversation_id={self.conversation_id})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "conversation_id": self.conversation_id,
            "amount": float(self.amount),
            "party_b": self.party_b,
            "status": self.status,
            "result_code": self.result_code,
            "result_desc": self.result_desc,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class MPesaB2BRequest(Base):
    """M-Pesa B2B request model."""

    __tablename__ = "mpesa_b2b_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id = Column(UUID(as_uuid=True))
    conversation_id = Column(String(100), unique=True, index=True)
    originator_conversation_id = Column(String(100), unique=True)
    command_id = Column(String(50))
    sender_identifier_type = Column(Integer)
    receiver_identifier_type = Column(Integer)
    amount = Column(Numeric(15, 2), nullable=False)
    party_a = Column(String(20))
    party_b = Column(String(20))
    account_reference = Column(String(100))
    requester = Column(String(15))
    remarks = Column(String(200))
    result_code = Column(Integer)
    result_desc = Column(String)
    transaction_id = Column(String(50))
    debit_account_balance = Column(Numeric(15, 2))
    debit_party_charges = Column(Numeric(15, 2))
    receiver_party_public_name = Column(String(200))
    status = Column(String(20), default='pending', index=True)
    system_transaction_id = Column(UUID(as_uuid=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<MPesaB2BRequest(id={self.id}, conversation_id={self.conversation_id})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "conversation_id": self.conversation_id,
            "amount": float(self.amount),
            "party_a": self.party_a,
            "party_b": self.party_b,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class MPesaReconciliation(Base):
    """M-Pesa reconciliation model."""

    __tablename__ = "mpesa_reconciliation"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reconciliation_date = Column(Date, nullable=False, index=True)
    mpesa_transaction_id = Column(String(50), nullable=False)
    system_transaction_id = Column(UUID(as_uuid=True))
    match_status = Column(String(20), index=True)
    discrepancy_reason = Column(String)
    resolved = Column(Boolean, default=False, index=True)
    resolved_by = Column(UUID(as_uuid=True))
    resolved_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<MPesaReconciliation(id={self.id}, match_status={self.match_status})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "reconciliation_date": self.reconciliation_date.isoformat() if self.reconciliation_date else None,
            "mpesa_transaction_id": self.mpesa_transaction_id,
            "system_transaction_id": str(self.system_transaction_id) if self.system_transaction_id else None,
            "match_status": self.match_status,
            "discrepancy_reason": self.discrepancy_reason,
            "resolved": self.resolved,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
