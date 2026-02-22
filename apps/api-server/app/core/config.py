from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "HTML5 Banner Convertor API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "galika_secret_key_for_jwt_signing"
    # Storage for converted projects (relative to cwd or absolute)
    STORAGE_PATH: str = "storage"
    # Base URL for preview (e.g. https://web-app-domain or http://localhost:3000)
    PREVIEW_BASE_URL: str = "http://localhost:3000"

    # Модель конфігурації автоматично зчитує змінні з .env файлу
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()