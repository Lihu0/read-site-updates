import logging
import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

from .paths import BASE_DIR

logger = logging.getLogger(__name__)

load_dotenv(BASE_DIR / ".env")

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465


def send_mail(subject: str, body: str) -> None:
    if not (SENDER_EMAIL and EMAIL_PASSWORD and RECIPIENT_EMAIL):
        raise ValueError("Missing email configuration in .env")

    try:
        msg = EmailMessage()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECIPIENT_EMAIL
        msg["Subject"] = subject
        msg.add_alternative(body, subtype="html")

        logger.debug("Email message prepared. Subject: '%s'", subject)

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.login(SENDER_EMAIL, EMAIL_PASSWORD)
            logger.debug("Successfully authenticated with SMTP server.")

            server.send_message(msg)

        logger.info("Email sent successfully")

    except (smtplib.SMTPException, OSError):
        logger.exception("Failed to send email")
        raise
