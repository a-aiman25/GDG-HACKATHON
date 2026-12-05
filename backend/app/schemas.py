from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    pseudonym: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(min_length=8)


class LoginIn(BaseModel):
    pseudonym: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    role: str


class ScreeningIn(BaseModel):
    answers: dict[str, int]
    free_text: str | None = None


class BookingIn(BaseModel):
    professional_id: str
    slot: str
    credit_code: str | None = None


class MessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=2000)


class ProfessionalIn(BaseModel):
    display_name: str
    specialty: str
    languages: str = "English"
    gender: str
    fee: int = Field(ge=0)
    licence_no: str


class VerifyIn(BaseModel):
    approve: bool
