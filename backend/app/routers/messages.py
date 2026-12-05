import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import current_user
from app.models import Message, Thread, User
from app.schemas import MessageIn
from app.security import decrypt_text, encrypt_text
from app.services.audit import log_action
from app.services.screening_engine import CRISIS_REPLY, is_crisis_text

router = APIRouter(tags=["messages"])
logger = logging.getLogger("messages")


def _get_thread_for(db: Session, thread_id: str, user: User) -> Thread:
    thread = db.get(Thread, thread_id)
    # Return 404 for both missing and not-yours, so thread IDs can't be probed.
    if not thread or user.id not in (thread.patient_id, thread.professional_id):
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread


@router.get("/threads/{thread_id}/messages")
def list_messages(thread_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    _get_thread_for(db, thread_id, user)
    messages = db.query(Message).filter_by(thread_id=thread_id).order_by(Message.created_at).all()
    return [
        {
            "sender": db.get(User, m.sender_id).pseudonym,   # pseudonym only
            "body": decrypt_text(m.body_encrypted),
            "channel": m.channel,
            "created_at": m.created_at,
        }
        for m in messages
    ]


@router.post("/threads/{thread_id}/messages", status_code=201)
def send_message(thread_id: str, body: MessageIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    _get_thread_for(db, thread_id, user)
    db.add(Message(thread_id=thread_id, sender_id=user.id, body_encrypted=encrypt_text(body.body)))
    db.commit()

    # Log that a crisis keyword appeared, never the message content.
    crisis = is_crisis_text(body.body)
    if crisis:
        log_action(db, user.id, "crisis_keyword_in_message", thread_id)
        db.commit()
    return {"status": "sent", "crisis_message": CRISIS_REPLY if crisis else None}


@router.post("/sms/inbound")
def sms_inbound(payload: dict):
    """Webhook stub. Logs the event only, so no real SMS is sent or stored in plain text."""
    logger.info("[SMS INBOUND STUB] received")
    return {"status": "logged"}
