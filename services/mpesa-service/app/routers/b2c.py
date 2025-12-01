"""
B2C Router - Business to Customer payments (disbursements)
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import logging

from shared.config.database import get_db
from shared.models.mpesa import MPesaB2CRequest

logger = logging.getLogger(__name__)
router = APIRouter()

class B2CRequest(BaseModel):
    amount: float
    phone_number: str
    remarks: str
    occasion: str = "Payment"
    command_id: str = "BusinessPayment"  # or SalaryPayment, PromotionPayment

@router.post("/payment")
async def initiate_b2c_payment(request: B2CRequest, db: Session = Depends(get_db)):
    """Initiate B2C payment (disbursement)."""
    logger.info(f"B2C payment request: {request.phone_number}, {request.amount}")

    # Create B2C request record
    b2c_request = MPesaB2CRequest(
        amount=request.amount,
        party_b=request.phone_number,
        remarks=request.remarks,
        occasion=request.occasion,
        command_id=request.command_id,
        status="pending"
    )

    db.add(b2c_request)
    db.commit()

    # In production, call M-Pesa B2C API here

    return {"message": "B2C payment initiated", "id": str(b2c_request.id)}

@router.post("/callback")
async def b2c_callback(request: Request, db: Session = Depends(get_db)):
    """Handle B2C result callback."""
    try:
        body = await request.json()
        logger.info(f"B2C callback: {body}")

        # Process callback and update B2C request
        # Implementation details...

        return {"ResultCode": 0, "ResultDesc": "Accepted"}

    except Exception as e:
        logger.error(f"Error processing B2C callback: {e}")
        return {"ResultCode": 1, "ResultDesc": "Failed"}
