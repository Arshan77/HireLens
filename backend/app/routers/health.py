import logging

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import APP_TITLE, APP_VERSION
from app.db.database import get_db
from app.schemas.resume import HealthCheckResponse

logger = logging.getLogger("hirelens")
router = APIRouter(tags=["Health"])


@router.get("/", response_model=dict, summary="Root health check endpoint")
async def root_health_check():
    """Root status endpoint returning basic application metadata."""
    return {"status": "ok", "message": f"Welcome to {APP_TITLE}", "version": APP_VERSION}


@router.get(
    "/api/v1/health",
    response_model=HealthCheckResponse,
    summary="V1 health check endpoint",
)
async def api_v1_health_check(response: Response, db: Session = Depends(get_db)):
    """Health check that also verifies database connectivity (for uptime monitors)."""
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        logger.error(f"Health check database probe failed: {exc}")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthCheckResponse(status="degraded", version=APP_VERSION, app_name=APP_TITLE)

    return HealthCheckResponse(status="ok", version=APP_VERSION, app_name=APP_TITLE)
