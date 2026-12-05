import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text

from app.database import Base


def new_id() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=new_id)
    role = Column(String, nullable=False)          # patient | professional | sponsor | admin
    pseudonym = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)


class PatientContact(Base):
    """Readable only by the SMS relay. Never returned by any API."""
    __tablename__ = "patient_contacts"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    phone_encrypted = Column(Text)


class Professional(Base):
    __tablename__ = "professionals"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    display_name = Column(String, nullable=False)
    specialty = Column(String, nullable=False)     # psychiatrist | psychologist | counsellor
    languages = Column(String, default="English")
    gender = Column(String)
    fee = Column(Integer, nullable=False)
    licence_no = Column(String)
    status = Column(String, default="pending")     # pending | verified | rejected


class Screening(Base):
    __tablename__ = "screenings"
    id = Column(String, primary_key=True, default=new_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    answers = Column(JSON)
    risk_level = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Sponsor(Base):
    __tablename__ = "sponsors"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    name = Column(String, nullable=False)


class CreditCode(Base):
    __tablename__ = "credit_codes"
    code = Column(String, primary_key=True)
    sponsor_id = Column(String, ForeignKey("sponsors.user_id"), nullable=False)
    redeemed_booking_id = Column(String, nullable=True)


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(String, primary_key=True, default=new_id)
    patient_id = Column(String, ForeignKey("users.id"), nullable=False)
    professional_id = Column(String, ForeignKey("users.id"), nullable=False)
    slot = Column(String, nullable=False)
    funding = Column(String, nullable=False)       # credit | nominal
    sponsor_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Thread(Base):
    __tablename__ = "threads"
    id = Column(String, primary_key=True, default=new_id)
    patient_id = Column(String, ForeignKey("users.id"), nullable=False)
    professional_id = Column(String, ForeignKey("users.id"), nullable=False)


class Message(Base):
    __tablename__ = "messages"
    id = Column(String, primary_key=True, default=new_id)
    thread_id = Column(String, ForeignKey("threads.id"), nullable=False)
    sender_id = Column(String, ForeignKey("users.id"), nullable=False)
    body_encrypted = Column(Text, nullable=False)
    channel = Column(String, default="app")        # app | sms
    created_at = Column(DateTime, default=datetime.utcnow)


class LedgerEntry(Base):
    __tablename__ = "ledger"
    id = Column(String, primary_key=True, default=new_id)
    booking_id = Column(String, ForeignKey("bookings.id"), nullable=False)
    amount = Column(Integer, nullable=False)
    charity_share = Column(Integer, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(String, primary_key=True, default=new_id)
    actor_id = Column(String, nullable=False)
    action = Column(String, nullable=False)
    target = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
