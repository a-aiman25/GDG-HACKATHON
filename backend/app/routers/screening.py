from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_role
from app.models import Screening
from app.schemas import ScreeningIn
from app.services.screening_engine import OPTIONS, QUESTIONS, score_answers

router = APIRouter(prefix="/screening", tags=["screening"])


@router.get("/questions")
def get_questions():
    return {"questions": QUESTIONS, "options": OPTIONS}


@router.post("/submit")
def submit(body: ScreeningIn, user=Depends(require_role("patient")), db: Session = Depends(get_db)):
    try:
        result = score_answers(body.answers, body.free_text)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Store only the scores, never the free text.
    db.add(Screening(user_id=user.id, answers=body.answers, risk_level=result["risk"]))
    db.commit()
    return result
