from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.deps import require_role
from app.models import Booking, CreditCode, LedgerEntry, Professional, Thread, new_id
from app.schemas import BookingIn

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", status_code=201)
def book_session(body: BookingIn, user=Depends(require_role("patient")), db: Session = Depends(get_db)):
    prof = db.get(Professional, body.professional_id)
    if not prof or prof.status != "verified":
        raise HTTPException(status_code=404, detail="Professional not available")

    booking_id = new_id()
    funding, sponsor_id = "nominal", None

    if body.credit_code:
        code = db.get(CreditCode, body.credit_code)
        if not code:
            raise HTTPException(status_code=400, detail="Invalid code")
        # Atomic redemption: only succeeds if the code is still unused.
        result = db.execute(
            update(CreditCode)
            .where(CreditCode.code == code.code, CreditCode.redeemed_booking_id.is_(None))
            .values(redeemed_booking_id=booking_id)
        )
        if result.rowcount != 1:
            raise HTTPException(status_code=400, detail="Code already used")
        funding, sponsor_id = "credit", code.sponsor_id

    db.add(Booking(
        id=booking_id,
        patient_id=user.id,
        professional_id=prof.user_id,
        slot=body.slot,
        funding=funding,
        sponsor_id=sponsor_id,
    ))
    db.add(LedgerEntry(
        booking_id=booking_id,
        amount=prof.fee,
        charity_share=round(prof.fee * settings.CHARITY_PERCENT),
    ))

    thread = db.query(Thread).filter_by(patient_id=user.id, professional_id=prof.user_id).first()
    if not thread:
        db.add(Thread(patient_id=user.id, professional_id=prof.user_id))

    db.commit()
    return {"booking_id": booking_id, "funding": funding}
