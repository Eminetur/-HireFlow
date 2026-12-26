from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, update
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.notification import Notification
from app.schemas.notification import (
    NotificationResponse,
    UnreadNotificationCount,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


def notification_query(user: User):
    return select(Notification).where(
        Notification.user_id == user.id,
        Notification.company_id == user.company_id,
    )


@router.get("/", response_model=list[NotificationResponse])
def list_notifications(
    unread_only: bool = False,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = notification_query(user)

    if unread_only:
        query = query.where(Notification.is_read.is_(False))

    return db.scalars(
        query.order_by(
            Notification.created_at.desc(),
            Notification.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    ).all()


@router.get("/unread-count", response_model=UnreadNotificationCount)
def unread_notification_count(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(func.count(Notification.id)).where(
        Notification.user_id == user.id,
        Notification.company_id == user.company_id,
        Notification.is_read.is_(False),
    )

    return {"count": db.scalar(query) or 0}


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    notification = db.scalar(
        notification_query(user).where(
            Notification.id == notification_id
        )
    )

    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bildirim bulunamadı.",
        )

    notification.is_read = True
    db.commit()
    db.refresh(notification)

    return notification


@router.patch("/read-all")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = db.execute(
        update(Notification)
        .where(
            Notification.user_id == user.id,
            Notification.company_id == user.company_id,
            Notification.is_read.is_(False),
        )
        .values(is_read=True)
    )

    db.commit()

    return {"updated": result.rowcount or 0}


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    notification = db.scalar(
        notification_query(user).where(
            Notification.id == notification_id
        )
    )

    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bildirim bulunamadı.",
        )

    db.delete(notification)
    db.commit()
