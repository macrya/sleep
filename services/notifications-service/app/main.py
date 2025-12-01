"""
Notifications Service - Multi-channel notifications
Port: 8005
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging

from shared.config.settings import get_settings
from shared.config.database import init_db, get_db
from shared.models.notification import Notification
from shared.utils.logger import setup_logging

settings = get_settings()
logger = setup_logging("notifications-service")

app = FastAPI(title="Notifications Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class NotificationRequest(BaseModel):
    user_id: str
    type: str
    channel: str  # email, sms, push, in_app
    subject: Optional[str] = None
    message: str
    data: Optional[dict] = None

@app.post("/send")
async def send_notification(notification: NotificationRequest, db: Session = Depends(get_db)):
    """Send a notification to a user."""
    logger.info(f"Sending {notification.channel} notification to user {notification.user_id}")

    # Create notification record
    notif = Notification(
        **notification.model_dump(),
        status="pending"
    )
    db.add(notif)
    db.commit()

    # In production, actually send via email/SMS/push
    # For now, just log it
    logger.info(f"Notification queued: {notif.id}")

    return {"notification_id": str(notif.id), "status": "queued"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "notifications-service"}

@app.on_event("startup")
async def startup():
    init_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8005, reload=settings.debug)
