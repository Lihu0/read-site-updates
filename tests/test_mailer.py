from unittest.mock import MagicMock

import pytest

from read_site_updates import mailer


@pytest.fixture
def mock_smtp_ssl(monkeypatch):
    mock_server = MagicMock()
    mock_cls = MagicMock()
    mock_cls.return_value.__enter__.return_value = mock_server

    monkeypatch.setattr(mailer.smtplib, "SMTP_SSL", mock_cls)
    return mock_cls, mock_server


@pytest.mark.parametrize(
    ("sender_email", "email_password", "recipient_email"),
    [
        (None, "example_password", "recipient@example.com"),
        ("sender@example.com", None, "recipient@example.com"),
        ("sender@example.com", "example_password", None),
    ],
)
def test_send_mail_requires_complete_configuration(
    monkeypatch, sender_email, email_password, recipient_email
):
    monkeypatch.setattr(mailer, "SENDER_EMAIL", sender_email)
    monkeypatch.setattr(mailer, "EMAIL_PASSWORD", email_password)
    monkeypatch.setattr(mailer, "RECIPIENT_EMAIL", recipient_email)

    with pytest.raises(ValueError, match="Missing email configuration in .env"):
        mailer.send_mail("Test subject", "Test body")


def test_send_mail_sends_correct_email(mock_smtp_ssl, monkeypatch):
    _, mock_server = mock_smtp_ssl

    monkeypatch.setattr(mailer, "SENDER_EMAIL", "sender@example.com")
    monkeypatch.setattr(mailer, "EMAIL_PASSWORD", "example_password")
    monkeypatch.setattr(mailer, "RECIPIENT_EMAIL", "recipient@example.com")

    mailer.send_mail("Test subject", "<h1>Test body</h1>")

    mock_server.send_message.assert_called_once()

    message = mock_server.send_message.call_args.args[0]

    assert message["From"] == "sender@example.com"
    assert message["To"] == "recipient@example.com"
    assert message["Subject"] == "Test subject"
    assert message.get_content_type() == "multipart/alternative"

    html_part = next(
        part for part in message.walk() if part.get_content_type() == "text/html"
    )

    assert html_part.get_content().strip() == "<h1>Test body</h1>"
