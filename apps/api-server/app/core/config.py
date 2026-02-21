from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "HTML5 Banner Convertor API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Модель конфігурації автоматично зчитує змінні з .env файлу
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()