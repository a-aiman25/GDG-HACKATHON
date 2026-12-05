import logging

from app.config import settings

logger = logging.getLogger("sms")


def send_sms(to: str, text: str) -> None:
    if settings.SMS_MODE == "stub":
        logger.info("[SMS STUB] to=%s text=%s", to, text)
        return
    raise NotImplementedError("Real SMS gateway not wired up for the MVP")
