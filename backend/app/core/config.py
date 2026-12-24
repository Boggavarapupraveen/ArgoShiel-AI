from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "AgroShield AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    JWT_SECRET_KEY: str = "dev-secret-key-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DATABASE_URL: str = "sqlite:///./agroshield.db"

    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "google/gemini-3.8-flash"
    GOOGLE_API_KEY: str = ""
    GOOGLE_MODEL: str = "gemini-3.8-flash"
    LLM_PROVIDER: str = "openrouter"
    AGENT_OFFLINE_FALLBACK: bool = True

    MODEL_WEIGHTS_PATH: str = "machine_learning/weights/yolov8n_agroshield.pt"
    PROTOTYPES_PATH: str = "machine_learning/weights/class_prototypes.npz"
    CONFIDENCE_THRESHOLD: float = 0.55
    UNCERTAIN_THRESHOLD: float = 0.35
    FEATURE_DISTANCE_THRESHOLD: float = 0.45
    DEVICE_TYPE: str = "cpu"

    MAX_UPLOAD_SIZE_MB: int = 10
    UPLOAD_DIR: str = "backend/storage/uploads"
    REPORTS_DIR: str = "backend/storage/reports"
    RATE_LIMIT_PER_MINUTE: int = 60
    EDGE_DEVICE_SECRET: str = "dev-edge-secret"

    SERPAPI_ENDPOINT: str = "https://serpapi.com/search?engine=yandex_images"
    SERPAPI_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def upload_path(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def reports_path(self) -> Path:
        p = Path(self.REPORTS_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p


settings = Settings()
