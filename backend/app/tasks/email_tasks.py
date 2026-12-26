import logging
import smtplib
from email.message import EmailMessage

from app.celery_app import celery
from app.core.config import settings


logger = logging.getLogger(__name__)


@celery.task(
    bind=True,
    name="hireflow.send_notification_email",
    autoretry_for=(smtplib.SMTPException, OSError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_notification_email(
    self,
    recipient: str,
    subject: str,
    body: str,
):
    if not settings.SMTP_HOST or not settings.SMTP_FROM:
        logger.warning(
            "SMTP ayarları eksik. E-posta gönderilmedi: %s",
            recipient,
        )
        return {"sent": False, "reason": "smtp_not_configured"}

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.SMTP_FROM
    message["To"] = recipient
    message.set_content(body)

    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout=20,
    ) as server:
        server.ehlo()

        if settings.SMTP_USE_TLS:
            server.starttls()
            server.ehlo()

        if settings.SMTP_USERNAME:
            server.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD,
            )

        server.send_message(message)

    logger.info("Bildirim e-postası gönderildi: %s", recipient)

    return {"sent": True, "recipient": recipient}
