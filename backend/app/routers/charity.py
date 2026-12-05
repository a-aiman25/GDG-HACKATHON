from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LedgerEntry

router = APIRouter(prefix="/charity", tags=["charity"])


@router.get("/total")
def charity_total(db: Session = Depends(get_db)):
    total = db.query(func.coalesce(func.sum(LedgerEntry.charity_share), 0)).scalar()
    return {"total_pkr": total}
