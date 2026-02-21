from fastapi import FastAPI
from app.api import health
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# Підключаємо роутери
app.include_router(health.router, prefix=settings.API_V1_STR, tags=["system"])

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API. Please visit /docs for documentation."}