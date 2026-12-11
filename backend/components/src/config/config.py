from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables (.env)."""

    app_name: str = "Smart Facial Recognition Attendance API"
    database_url: str = "postgresql+psycopg://attendance_user:attendance_password@127.0.0.1:5432/attendance_db"
    secret_key: str = "dev-secret-key-change-in-production"
    embedding_dim: int = 512
    late_grace_minutes: int = 10
    ai_url: str = "http://127.0.0.1:8001"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
