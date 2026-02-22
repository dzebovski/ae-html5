from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api import health, convert, projects
from app.core.config import settings
import os

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# CORS: веб-додаток (localhost:3000) може викликати API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Підключаємо роутери
app.include_router(health.router, prefix=settings.API_V1_STR, tags=["system"])
app.include_router(convert.router, prefix=settings.API_V1_STR, tags=["convert"])
app.include_router(projects.router, prefix=settings.API_V1_STR, tags=["projects"])

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API. Please visit /docs for documentation."}