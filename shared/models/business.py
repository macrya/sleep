"""
Business/Organization Models
"""

from sqlalchemy import Column, String, Integer, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from shared.config.database import Base


class Business(Base):
    """Business/Organization model."""

    __tablename__ = "businesses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    registration_number = Column(String(100))
    tax_id = Column(String(100))
    industry = Column(String(100))
    mpesa_shortcode = Column(String(20), index=True)
    mpesa_till_number = Column(String(20))
    phone_number = Column(String(15))
    email = Column(String(255))
    address = Column(String)
    city = Column(String(100))
    country = Column(String(100), default='Kenya')
    currency = Column(String(3), default='KES')
    fiscal_year_start_month = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user_businesses = relationship("UserBusiness", back_populates="business")

    def __repr__(self):
        return f"<Business(id={self.id}, name={self.name})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "name": self.name,
            "registration_number": self.registration_number,
            "tax_id": self.tax_id,
            "industry": self.industry,
            "mpesa_shortcode": self.mpesa_shortcode,
            "mpesa_till_number": self.mpesa_till_number,
            "phone_number": self.phone_number,
            "email": self.email,
            "address": self.address,
            "city": self.city,
            "country": self.country,
            "currency": self.currency,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class UserBusiness(Base):
    """User-Business relationship model."""

    __tablename__ = "user_businesses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    business_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    role = Column(String(50), default='member')
    permissions = Column(JSONB)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)

    # Relationships
    business = relationship("Business", back_populates="user_businesses")

    def __repr__(self):
        return f"<UserBusiness(user_id={self.user_id}, business_id={self.business_id}, role={self.role})>"

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "business_id": str(self.business_id),
            "role": self.role,
            "permissions": self.permissions,
            "joined_at": self.joined_at.isoformat() if self.joined_at else None,
            "is_active": self.is_active
        }
