"""
STK Push Router
Handles STK Push payment initiation and callbacks
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any
import logging

from shared.config.database import get_db
from shared.models.mpesa import MPesaSTKRequest
from shared.models.transaction import Transaction
from app.services.mpesa_client import MPesaClient

logger = logging.getLogger(__name__)
router = APIRouter()

class STKPushRequest(BaseModel):
    phone_number: str
    amount: float
    account_reference: str
    transaction_desc: str
    user_id: str
    business_id: str

class STKPushResponse(BaseModel):
    merchant_request_id: str
    checkout_request_id: str
    response_code: str
    response_description: str
    customer_message: str

@router.post("/", response_model=STKPushResponse)
async def initiate_stk_push(
    request: STKPushRequest,
    db: Session = Depends(get_db)
):
    """Initiate STK Push payment request."""
    try:
        # Call M-Pesa API
        mpesa_client = MPesaClient()
        result = mpesa_client.stk_push(
            phone_number=request.phone_number,
            amount=request.amount,
            account_reference=request.account_reference,
            transaction_desc=request.transaction_desc
        )

        # Save STK request to database
        stk_request = MPesaSTKRequest(
            business_id=request.business_id,
            merchant_request_id=result.get("MerchantRequestID"),
            checkout_request_id=result.get("CheckoutRequestID"),
            phone_number=request.phone_number,
            amount=request.amount,
            account_reference=request.account_reference,
            transaction_desc=request.transaction_desc,
            status="pending"
        )

        db.add(stk_request)
        db.commit()

        logger.info(f"STK Push request saved: {stk_request.checkout_request_id}")

        return {
            "merchant_request_id": result.get("MerchantRequestID"),
            "checkout_request_id": result.get("CheckoutRequestID"),
            "response_code": result.get("ResponseCode"),
            "response_description": result.get("ResponseDescription"),
            "customer_message": result.get("CustomerMessage")
        }

    except Exception as e:
        logger.error(f"Error initiating STK Push: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/callback")
async def stk_push_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle STK Push callback from M-Pesa."""
    try:
        body = await request.json()
        logger.info(f"Received STK Push callback: {body}")

        # Extract callback data
        callback_data = body.get("Body", {}).get("stkCallback", {})
        merchant_request_id = callback_data.get("MerchantRequestID")
        checkout_request_id = callback_data.get("CheckoutRequestID")
        result_code = str(callback_data.get("ResultCode"))
        result_desc = callback_data.get("ResultDesc")

        # Find STK request
        stk_request = db.query(MPesaSTKRequest).filter(
            MPesaSTKRequest.checkout_request_id == checkout_request_id
        ).first()

        if not stk_request:
            logger.warning(f"STK request not found: {checkout_request_id}")
            return {"ResultCode": 0, "ResultDesc": "Accepted"}

        # Update STK request
        stk_request.callback_received = True
        stk_request.callback_data = body
        stk_request.result_code = result_code
        stk_request.result_desc = result_desc

        # If successful, extract metadata
        if result_code == "0":
            stk_request.status = "success"

            # Extract callback metadata
            callback_metadata = callback_data.get("CallbackMetadata", {}).get("Item", [])
            for item in callback_metadata:
                if item.get("Name") == "MpesaReceiptNumber":
                    stk_request.mpesa_receipt_number = item.get("Value")
                elif item.get("Name") == "TransactionDate":
                    from datetime import datetime
                    trans_date = str(item.get("Value"))
                    stk_request.transaction_date = datetime.strptime(trans_date, "%Y%m%d%H%M%S")

            # Create transaction record
            transaction = Transaction(
                user_id=stk_request.business_id,  # You might want to link this properly
                business_id=stk_request.business_id,
                amount=stk_request.amount,
                type="income",
                payment_method="mpesa",
                payment_reference=stk_request.merchant_request_id,
                mpesa_receipt_number=stk_request.mpesa_receipt_number,
                description=stk_request.transaction_desc,
                date=stk_request.transaction_date or stk_request.created_at,
                status="completed"
            )
            db.add(transaction)
            stk_request.transaction_id = transaction.id

            logger.info(f"STK Push successful: {stk_request.mpesa_receipt_number}")

        else:
            stk_request.status = "failed"
            logger.warning(f"STK Push failed: {result_desc}")

        db.commit()

        return {"ResultCode": 0, "ResultDesc": "Accepted"}

    except Exception as e:
        logger.error(f"Error processing STK Push callback: {e}")
        return {"ResultCode": 1, "ResultDesc": "Failed"}


@router.get("/query/{checkout_request_id}")
async def query_stk_push(
    checkout_request_id: str,
    db: Session = Depends(get_db)
):
    """Query STK Push transaction status."""
    try:
        # Query from database first
        stk_request = db.query(MPesaSTKRequest).filter(
            MPesaSTKRequest.checkout_request_id == checkout_request_id
        ).first()

        if not stk_request:
            raise HTTPException(status_code=404, detail="STK request not found")

        # If not yet received callback, query M-Pesa API
        if not stk_request.callback_received:
            mpesa_client = MPesaClient()
            result = mpesa_client.stk_push_query(checkout_request_id)

            # Update status based on query result
            result_code = str(result.get("ResultCode"))
            if result_code == "0":
                stk_request.status = "success"
            elif result_code != "1037":  # 1037 means still pending
                stk_request.status = "failed"

            stk_request.result_code = result_code
            stk_request.result_desc = result.get("ResultDesc")
            db.commit()

        return stk_request.to_dict()

    except Exception as e:
        logger.error(f"Error querying STK Push: {e}")
        raise HTTPException(status_code=500, detail=str(e))
