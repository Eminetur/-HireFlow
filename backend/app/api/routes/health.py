from fastapi import APIRouter
from redis import Redis
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine

router = APIRouter()


@router.get("/health", summary="API sağlık kontrolü")
def health_check():
    return {
        "status": "ok",
        "service": "hireflow-api",
        "environment": settings.APP_ENV,
    }


@router.get("/health/ready", summary="Bağımlılık sağlık kontrolü")
def readiness_check():
    checks = {}

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"

    try:
        client = Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2)
        client.ping()
        client.close()
        checks["redis"] = "ok"
    except Exception:
        checks["redis"] = "error"

    ready = all(value == "ok" for value in checks.values())

    return {
        "status": "ok" if ready else "degraded",
        "checks": checks,
    }
