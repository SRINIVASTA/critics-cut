from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "critics_cut"
    environment: str = "production"
    google_api_key: str
    director_model: str = "gemini-2.5-pro"
    worker_model: str = "gemini-2.5-flash"

    # Enterprise infrastructure endpoints (with local fallbacks for dev)
    mcp_sse_url: str = ""
    redis_url: str = ""
    api_bearer_token: str = "enterprise-dev-token"
    backend_api_url: str = "http://localhost:8000"


settings = Settings()
