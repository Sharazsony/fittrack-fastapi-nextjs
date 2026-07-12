import os
import random
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext

otp_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

OTP_EXPIRY_MINUTES = int(os.getenv("OTP_EXPIRY_MINUTES", "5"))
OTP_RATE_LIMIT_SECONDS = int(os.getenv("OTP_RATE_LIMIT_SECONDS", "600"))
OTP_RATE_LIMIT_MAX = int(os.getenv("OTP_RATE_LIMIT_MAX", "3"))
MAX_OTP_ATTEMPTS = 5


def generate_otp() -> str:
    return f"{random.randint(100000, 999999)}"


def hash_otp(otp: str) -> str:
    return otp_context.hash(otp)


def verify_otp_hash(otp: str, otp_hash: str) -> bool:
    return otp_context.verify(otp, otp_hash)


def is_otp_expired(otp_created_at: datetime | None) -> bool:
    if otp_created_at is None:
        return True
    if otp_created_at.tzinfo is None:
        otp_created_at = otp_created_at.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) > otp_created_at + timedelta(minutes=OTP_EXPIRY_MINUTES)


def check_and_bump_rate_limit(user) -> tuple[bool, int]:
    now = datetime.now(timezone.utc)
    window_start = user.otp_window_start
    if window_start is not None and window_start.tzinfo is None:
        window_start = window_start.replace(tzinfo=timezone.utc)

    if window_start is None or now > window_start + timedelta(seconds=OTP_RATE_LIMIT_SECONDS):
        user.otp_window_start = now
        user.otp_send_count = 1
        return True, 0

    if user.otp_send_count >= OTP_RATE_LIMIT_MAX:
        seconds_left = int((window_start + timedelta(seconds=OTP_RATE_LIMIT_SECONDS) - now).total_seconds())
        return False, max(seconds_left, 0)

    user.otp_send_count += 1
    return True, 0
