import os
from pydantic_settings import BaseSettings, SettingsConfigDict

# Sync Streamlit Cloud secrets into os.environ so pydantic-settings and Google ADK both see them
try:
    import streamlit as st

    for key, value in st.secrets.items():
        if isinstance(value, str) and key not in os.environ:
            os.environ[key] = value.strip()
except Exception:
    pass


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "critics_cut"
    environment: str = "production"
    google_api_key: str = ""

    # Use gemini-2.5-flash for reliable free-tier quota & low latency
    director_model: str = "gemini-2.5-flash"
    worker_model: str = "gemini-2.5-flash"

    # Optional enterprise integrations (leave empty "" for built-in fallbacks)
    mcp_sse_url: str = ""
    redis_url: str = ""
    api_bearer_token: str = "enterprise-dev-token"
    backend_api_url: str = "http://localhost:8000"


settings = Settings()
