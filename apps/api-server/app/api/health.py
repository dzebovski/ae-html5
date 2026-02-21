from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class HealthResponse(BaseModel):
    status: str
    version: str

@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Ендпоінт для перевірки стану сервера (Health Check).
    Повертає статус 'ok' та поточну версію API.
    """
    from app.core.config import settings
    return HealthResponse(
        status="ok",
        version=settings.VERSION
    )