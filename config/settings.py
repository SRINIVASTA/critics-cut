import os
from pydantic_settings import BaseSettings, SettingsConfigDict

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

    # High-throughput, low-latency model with high free-tier capacity
    director_model: str = "gemini-3.5-flash-lite"
    worker_model: str = "gemini-3.5-flash-lite"

    mcp_sse_url: str = ""
    redis_url: str = ""
    api_bearer_token: str = "enterprise-dev-token"
    backend_api_url: str = "http://localhost:8000"

settings = Settings()
settings.director_model = "gemini-3.5-flash-lite"
settings.worker_model = "gemini-3.5-flash-lite"
