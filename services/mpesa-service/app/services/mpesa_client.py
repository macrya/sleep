"""
M-Pesa API Client
Handles communication with Safaricom M-Pesa API
"""

import httpx
import base64
from datetime import datetime
import logging
from typing import Optional, Dict, Any

from shared.config.settings import get_mpesa_settings
from shared.utils.cache import get_redis_client

logger = logging.getLogger(__name__)


class MPesaClient:
    """M-Pesa API client."""

    def __init__(self):
        self.settings = get_mpesa_settings()
        self.redis = get_redis_client()
        self.timeout = 60

    def _get_access_token(self) -> str:
        """
        Get M-Pesa API access token (with caching).

        Returns:
            Access token string
        """
        # Check cache first
        cache_key = "mpesa:access_token"
        token = self.redis.get(cache_key)

        if token:
            logger.debug("Using cached M-Pesa access token")
            return token.decode('utf-8')

        # Generate new token
        logger.info("Generating new M-Pesa access token")

        auth_string = f"{self.settings.mpesa_consumer_key}:{self.settings.mpesa_consumer_secret}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()

        headers = {"Authorization": f"Basic {encoded_auth}"}

        try:
            response = httpx.get(
                self.settings.auth_url,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()

            data = response.json()
            access_token = data.get("access_token")

            if not access_token:
                raise ValueError("No access token in response")

            # Cache token (expires in 3600s, cache for 3000s to be safe)
            self.redis.setex(cache_key, 3000, access_token)

            logger.info("M-Pesa access token generated successfully")
            return access_token

        except Exception as e:
            logger.error(f"Error getting M-Pesa access token: {e}")
            raise

    def _get_password(self, timestamp: str) -> str:
        """
        Generate M-Pesa password for STK Push.

        Args:
            timestamp: Timestamp string

        Returns:
            Base64 encoded password
        """
        password_string = f"{self.settings.mpesa_shortcode}{self.settings.mpesa_passkey}{timestamp}"
        encoded = base64.b64encode(password_string.encode()).decode()
        return encoded

    def stk_push(
        self,
        phone_number: str,
        amount: float,
        account_reference: str,
        transaction_desc: str
    ) -> Dict[str, Any]:
        """
        Initiate STK Push request.

        Args:
            phone_number: Customer phone number (254...)
            amount: Amount to charge
            account_reference: Account reference/invoice number
            transaction_desc: Transaction description

        Returns:
            API response dictionary
        """
        logger.info(f"Initiating STK Push: phone={phone_number}, amount={amount}")

        # Format phone number
        if phone_number.startswith("0"):
            phone_number = "254" + phone_number[1:]
        elif phone_number.startswith("+"):
            phone_number = phone_number[1:]

        # Generate timestamp and password
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = self._get_password(timestamp)

        # Prepare request payload
        payload = {
            "BusinessShortCode": self.settings.mpesa_shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),
            "PartyA": phone_number,
            "PartyB": self.settings.mpesa_shortcode,
            "PhoneNumber": phone_number,
            "CallBackURL": self.settings.mpesa_stk_callback_url,
            "AccountReference": account_reference,
            "TransactionDesc": transaction_desc
        }

        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "Content-Type": "application/json"
        }

        try:
            response = httpx.post(
                self.settings.stk_push_url,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()

            result = response.json()
            logger.info(f"STK Push initiated: {result.get('CheckoutRequestID')}")
            return result

        except httpx.HTTPStatusError as e:
            logger.error(f"M-Pesa API error: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Error initiating STK Push: {e}")
            raise

    def stk_push_query(self, checkout_request_id: str) -> Dict[str, Any]:
        """
        Query STK Push transaction status.

        Args:
            checkout_request_id: Checkout request ID from STK Push

        Returns:
            API response dictionary
        """
        logger.info(f"Querying STK Push status: {checkout_request_id}")

        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = self._get_password(timestamp)

        payload = {
            "BusinessShortCode": self.settings.mpesa_shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "CheckoutRequestID": checkout_request_id
        }

        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "Content-Type": "application/json"
        }

        try:
            response = httpx.post(
                self.settings.stk_query_url,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()

            result = response.json()
            logger.info(f"STK Push query result: {result.get('ResultCode')}")
            return result

        except Exception as e:
            logger.error(f"Error querying STK Push: {e}")
            raise

    def register_c2b_urls(self, validation_url: str, confirmation_url: str) -> Dict[str, Any]:
        """
        Register C2B validation and confirmation URLs.

        Args:
            validation_url: URL for transaction validation
            confirmation_url: URL for transaction confirmation

        Returns:
            API response dictionary
        """
        logger.info("Registering C2B URLs")

        payload = {
            "ShortCode": self.settings.mpesa_shortcode,
            "ResponseType": "Completed",
            "ConfirmationURL": confirmation_url,
            "ValidationURL": validation_url
        }

        headers = {
            "Authorization": f"Bearer {self._get_access_token()}",
            "Content-Type": "application/json"
        }

        try:
            response = httpx.post(
                self.settings.c2b_register_url,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )
            response.raise_for_status()

            result = response.json()
            logger.info("C2B URLs registered successfully")
            return result

        except Exception as e:
            logger.error(f"Error registering C2B URLs: {e}")
            raise
