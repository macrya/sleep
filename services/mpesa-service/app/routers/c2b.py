"""
C2B Router - PayBill/Till Number payments
"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from shared.config.database import get_db
from shared.models.mpesa import MPesaC2BPayment
from shared.models.transaction import Transaction

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/validation")
async def c2b_validation(request: Request):
    """Validate C2B payment before processing."""
    body = await request.json()
    logger.info(f"C2B Validation: {body}")
    # Accept all transactions by default
    return {"ResultCode": 0, "ResultDesc": "Accepted"}

@router.post("/confirmation")
async def c2b_confirmation(request: Request, db: Session = Depends(get_db)):
    """Confirm C2B payment and create transaction."""
    try:
        body = await request.json()
        logger.info(f"C2B Confirmation: {body}")

        # Save C2B payment
        c2b_payment = MPesaC2BPayment(
            transaction_type=body.get("TransactionType"),
            trans_id=body.get("TransID"),
            trans_time=datetime.strptime(body.get("TransTime"), "%Y%m%d%H%M%S"),
            trans_amount=body.get("TransAmount"),
            business_short_code=body.get("BusinessShortCode"),
            bill_ref_number=body.get("BillRefNumber"),
            msisdn=body.get("MSISDN"),
            first_name=body.get("FirstName"),
            middle_name=body.get("MiddleName"),
            last_name=body.get("LastName"),
            raw_data=body,
            processed=False
        )

        db.add(c2b_payment)
        db.commit()

        logger.info(f"C2B payment saved: {c2b_payment.trans_id}")

        return {"ResultCode": 0, "ResultDesc": "Accepted"}

    except Exception as e:
        logger.error(f"Error processing C2B confirmation: {e}")
        return {"ResultCode": 1, "ResultDesc": "Failed"}
