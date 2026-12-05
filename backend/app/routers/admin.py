from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_role
from app.models import Professional
from app.schemas import VerifyIn
from app.services.audit import log_action

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/queue")
def pending_professionals(user=Depends(require_role("admin")), db: Session = Depends(get_db)):
    pending = db.query(Professional).filter_by(status="pending").all()
    return [
        {"user_id": p.user_id, "display_name": p.display_name, "specialty": p.specialty, "licence_no": p.licence_no}
        for p in pending
    ]


@router.post("/professionals/{user_id}/verify")
def verify_professional(user_id: str, body: VerifyIn, user=Depends(require_role("admin")), db: Session = Depends(get_db)):
    prof = db.get(Professional, user_id)
    if not prof:
        raise HTTPException(status_code=404, detail="Professional not found")
    prof.status = "verified" if body.approve else "rejected"
    log_action(db, user.id, "verify" if body.approve else "reject", user_id)
    db.commit()
    return {"user_id": user_id, "status": prof.status}
