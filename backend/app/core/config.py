"""Application configuration loaded from environment variables."""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the PromptShield AI platform backend."""

    app_name: str = "PromptShield AI"
    app_env: str = "development"
    app_version: str = "0.1.0"
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Controlled Target Connector Security Controls (Module 1)
    allowed_target_hosts: str = "127.0.0.1,localhost"
    allowed_target_schemes: str = "http,https"
    allowed_target_ports: str = ""
    connector_timeout_seconds: float = 5.0

    database_url: str = "sqlite:///./promptshield.db"

    llm_provider: str = "mock"
    llm_model_name: str = "deterministic-mock-v1"
    llm_api_key: str = ""

    sample_target_host: str = "127.0.0.1"
    sample_target_port: int = 8001
    sample_target_url: str = "http://127.0.0.1:8001"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allowed_target_host_list(self) -> List[str]:
        """Parse comma-separated allowed target hosts in lowercase."""
        return [host.strip().lower() for host in self.allowed_target_hosts.split(",") if host.strip()]

    @property
    def allowed_target_scheme_list(self) -> List[str]:
        """Parse comma-separated allowed URL schemes in lowercase."""
        return [scheme.strip().lower() for scheme in self.allowed_target_schemes.split(",") if scheme.strip()]

    @property
    def allowed_target_port_list(self) -> List[int]:
        """Parse optional comma-separated allowed target ports."""
        ports: List[int] = []
        for raw in self.allowed_target_ports.split(","):
            raw = raw.strip()
            if raw.isdigit():
                ports.append(int(raw))
        return ports


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
