from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_role
from app.models import Professional
from app.schemas import ProfessionalIn

router = APIRouter(prefix="/professionals", tags=["professionals"])


def public_view(p: Professional) -> dict:
    """Patient-facing fields only. Licence number and status are never exposed."""
    return {
        "id": p.user_id,
        "display_name": p.display_name,
        "specialty": p.specialty,
        "languages": p.languages,
        "gender": p.gender,
        "fee": p.fee,
        "verified": True,
    }


@router.get("")
def list_professionals(
    specialty: str | None = None,
    language: str | None = None,
    gender: str | None = None,
    max_fee: int | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(Professional).filter(Professional.status == "verified")
    if specialty:
        q = q.filter(Professional.specialty == specialty)
    if language:
        q = q.filter(Professional.languages.ilike(f"%{language}%"))
    if gender:
        q = q.filter(Professional.gender == gender)
    if max_fee is not None:
        q = q.filter(Professional.fee <= max_fee)
    return [public_view(p) for p in q.all()]


@router.get("/{professional_id}")
def get_professional(professional_id: str, db: Session = Depends(get_db)):
    p = db.get(Professional, professional_id)
    if not p or p.status != "verified":
        raise HTTPException(status_code=404, detail="Professional not found")
    return public_view(p)


@router.put("/me")
def update_my_profile(body: ProfessionalIn, user=Depends(require_role("professional")), db: Session = Depends(get_db)):
    prof = db.get(Professional, user.id) or Professional(user_id=user.id)
    for field, value in body.model_dump().items():
        setattr(prof, field, value)
    prof.status = "pending"          # every edit goes back to admin review
    db.add(prof)
    db.commit()
    return {"status": prof.status}
