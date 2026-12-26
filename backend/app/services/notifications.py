import logging

from sqlalchemy import event, select
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.user import User

logger = logging.getLogger(__name__)


def create_notification(
    db: Session,
    company_id: int,
    user_id: int,
    notification_type: str,
    title: str,
    message: str,
    entity_type: str | None = None,
    entity_id: int | None = None,
):
    notification = Notification(
        company_id=company_id,
        user_id=user_id,
        notification_type=notification_type,
        title=title,
        message=message,
        entity_type=entity_type,
        entity_id=entity_id,
    )
    db.add(notification)
    return notification


def notify_company_members(
    db: Session,
    actor: User,
    title: str,
    message: str,
    notification_type: str,
    entity_type: str | None = None,
    entity_id: int | None = None,
):
    members = db.scalars(
        select(User).where(
            User.company_id == actor.company_id,
            User.is_active.is_(True),
            User.role.in_(["admin", "recruiter", "hiring_manager"]),
            User.id != actor.id,
        )
    ).all()

    email_jobs = []

    for member in members:
        create_notification(
            db=db,
            company_id=actor.company_id,
            user_id=member.id,
            notification_type=notification_type,
            title=title,
            message=message,
            entity_type=entity_type,
            entity_id=entity_id,
        )

        if member.email:
            email_jobs.append(
                {
                    "recipient": member.email,
                    "subject": title,
                    "body": message,
                }
            )

    if email_jobs:
        def enqueue_after_commit(session):
            from app.tasks.email_tasks import send_notification_email

            for job in email_jobs:
                try:
                    send_notification_email.delay(
                        recipient=job["recipient"],
                        subject=job["subject"],
                        body=job["body"],
                    )
                except Exception:
                    logger.exception(
                        "E-posta görevi kuyruğa eklenemedi: %s",
                        job["recipient"],
                    )

        event.listen(db, "after_commit", enqueue_after_commit, once=True)

    return members
