import json

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def record_audit(
    db: Session,
    user,
    action: str,
    entity_type: str,
    entity_id,
    details: dict | None = None,
    request=None,
):
    ip_address = None

    if request is not None and request.client:
        ip_address = request.client.host

    log = AuditLog(
        company_id=user.company_id,
        actor_id=user.id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else None,
        details=json.dumps(details, ensure_ascii=False, default=str)
        if details is not None else None,
        ip_address=ip_address,
    )

    db.add(log)
    return log
