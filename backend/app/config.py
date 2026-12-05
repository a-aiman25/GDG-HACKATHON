import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./mhp.db")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret")
    JWT_ALGO: str = "HS256"
    JWT_EXPIRE_HOURS: int = 12
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY", "")
    SMS_MODE: str = os.getenv("SMS_MODE", "stub")
    CHARITY_PERCENT: float = 0.10
    MIN_GROUP_SIZE: int = 5


settings = Settings()
