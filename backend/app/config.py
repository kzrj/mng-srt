from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    anthropic_model: str = "claude-sonnet-4-5"
    mongodb_url: str = "mongodb://mongodb:27017"
    mongodb_db: str = "srt"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"
    upload_dir: str = "uploads"

    class Config:
        env_file = ".env"


settings = Settings()
