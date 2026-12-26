from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.api.routes.auth import router as auth_router
from app.api.routes.departments import router as departments_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.candidates import router as candidates_router
from app.api.routes.applications import router as applications_router
from app.api.routes.interviews import router as interviews_router
from app.api.routes.evaluations import router as evaluations_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.reports import router as reports_router
from app.api.routes.audit_logs import router as audit_logs_router
from app.api.routes.team import router as team_router
from app.api.routes.notifications import router as notifications_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(departments_router)
api_router.include_router(jobs_router)
api_router.include_router(candidates_router)
api_router.include_router(applications_router)
api_router.include_router(interviews_router)
api_router.include_router(evaluations_router)
api_router.include_router(dashboard_router)
api_router.include_router(reports_router)
api_router.include_router(audit_logs_router)
api_router.include_router(team_router)
api_router.include_router(notifications_router)
