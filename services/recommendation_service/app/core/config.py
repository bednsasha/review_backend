
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Recommendation Service"
    app_env: str = "development"

    database_url: str
    secret_key: str
    algorithm: str = "HS256"

    catalog_service_url: str = "http://127.0.0.1:8001"

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672
    rabbitmq_user: str = "coursework"
    rabbitmq_password: str = "coursework_pass"
    review_service_url: str = "http://127.0.0.1:8002"
    redis_url: str = "redis://localhost:6380/0"
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
