from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import LoginIn, RegisterIn, TokenOut
from app.security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut, status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter_by(pseudonym=body.pseudonym).first():
        raise HTTPException(status_code=409, detail="Pseudonym already taken")
    # Only patients self-register. Other roles are created by the seed script or admin.
    user = User(role="patient", pseudonym=body.pseudonym, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    return TokenOut(access_token=create_token(user.id, user.role), role=user.role)


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(pseudonym=body.pseudonym).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong pseudonym or password")
    return TokenOut(access_token=create_token(user.id, user.role), role=user.role)
