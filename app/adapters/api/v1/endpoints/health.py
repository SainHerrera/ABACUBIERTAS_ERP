from fastapi import APIRouter, status
from app.core.config import get_settings
from app.adapters.schemas.health import HealthResponse, HealthDetailResponse

router = APIRouter()
settings = get_settings()


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check",
)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        database="connected",
    )


@router.get(
    "/health/detail",
    response_model=HealthDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Detailed health check",
)
async def health_detail() -> HealthDetailResponse:
    return HealthDetailResponse(
        status="ok",
        version=settings.app_version,
        database="connected",
        message=f"{settings.app_name} is running",
    )
