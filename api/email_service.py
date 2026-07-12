import logging
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger("otp_email")

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM = os.getenv("SMTP_FROM", SMTP_USER)


class EmailSendError(Exception):
    """Raised when the OTP email could not be delivered."""


def send_otp_email(to_email: str, otp: str) -> None:
    if not SMTP_USER or not SMTP_PASSWORD:
        raise EmailSendError("SMTP credentials are not configured")

    subject = "Your verification code"
    expiry_minutes = os.getenv("OTP_EXPIRY_MINUTES", "5")
    body = (
        f"Your verification code is: {otp}\n\n"
        f"This code expires in {expiry_minutes} minutes.\n"
        "If you did not request this, you can safely ignore this email."
    )

    msg = MIMEMultipart()
    msg["From"] = SMTP_FROM
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_FROM, [to_email], msg.as_string())
    except (smtplib.SMTPException, OSError) as exc:
        logger.exception("Failed to send OTP email to %s", to_email)
        raise EmailSendError("Could not send verification email") from exc
