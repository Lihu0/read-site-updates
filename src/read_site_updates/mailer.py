import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

from .paths import BASE_DIR

load_dotenv(BASE_DIR / ".env")

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465


def send_mail(subject: str, body: str) -> None:
    if not (SENDER_EMAIL and EMAIL_PASSWORD and RECIPIENT_EMAIL):
        raise ValueError("Missing email configuration in .env")

    msg = EmailMessage()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = subject
    msg["X-Priority"] = "3"
    msg.add_alternative(body, subtype="html")

    with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
        server.login(SENDER_EMAIL, EMAIL_PASSWORD)
        server.send_message(msg)
