from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.deps import require_role
from app.models import Booking, CreditCode

router = APIRouter(prefix="/sponsor", tags=["sponsor"])


def _safe_count(n: int) -> int | None:
    """Hide any group smaller than the minimum so individuals can't be inferred."""
    return n if n >= settings.MIN_GROUP_SIZE else None


@router.get("/impact")
def impact(user=Depends(require_role("sponsor")), db: Session = Depends(get_db)):
    sessions = db.query(func.count(Booking.id)).filter(Booking.sponsor_id == user.id).scalar()
    codes_left = (
        db.query(func.count(CreditCode.code))
        .filter(CreditCode.sponsor_id == user.id, CreditCode.redeemed_booking_id.is_(None))
        .scalar()
    )
    return {
        "sessions_funded": _safe_count(sessions),
        "codes_unused": _safe_count(codes_left),
        "note": f"Counts below {settings.MIN_GROUP_SIZE} are hidden",
    }
