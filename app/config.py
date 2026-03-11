from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_api_key: str | None = None
    auth_disabled: bool = False

    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    agent_model: str = "openai:gpt-4o-mini"
    agent_timeout: float = 60.0

    # Comma-separated list of allowed CORS origins, or "*" to allow all
    cors_origins: str = "*"


settings = Settings()
VERSION = "0.1.0"
