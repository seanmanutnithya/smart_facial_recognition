from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/attendance_db"
    jwt_secret: str = "dev-secret-change-me"
    access_token_minutes: int = 30
    refresh_token_days: int = 7

    embedding_dim: int = 512
    match_threshold: float = 0.45
    match_margin: float = 0.05
    min_face_size: int = 80
    min_det_score: float = 0.6
    min_sharpness: float = 40.0
    load_ai_on_startup: bool = True

    early_minutes: int = 15
    grace_minutes: int = 10

    timezone: str = "Asia/Phnom_Penh"
    upload_dir: str = "uploads"
    max_upload_mb: int = 5
    cors_origins: str = "*"

    @property
    def tz(self) -> ZoneInfo:
        return ZoneInfo(self.timezone)


@lru_cache
def get_settings() -> Settings:
    return Settings()
