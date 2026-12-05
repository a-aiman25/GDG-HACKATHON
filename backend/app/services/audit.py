from sqlalchemy.orm import Session

from app.models import AuditLog


def log_action(db: Session, actor_id: str, action: str, target: str | None = None) -> None:
    """Record who did what. Never pass message content here."""
    db.add(AuditLog(actor_id=actor_id, action=action, target=target))
