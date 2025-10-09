"""Configuration management for OpenGov-WelfareManagement."""


from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings for OpenGov-WelfareManagement."""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )

    # Application
    app_name: str = "OpenGov-WelfareManagement"
    version: str = "1.0.0"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///data/opengovwelfaremanagement.db"

    # AI/LLM Providers
    openai_api_key: str | None = None
    openai_model: str = "gpt-4"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2:7b"

    # Domain-specific settings
    # Add domain-specific configuration fields here

    # Logging
    log_level: str = "INFO"
    structured_logging: bool = True

    # Performance
    max_concurrent_analyses: int = 5
    request_timeout: int = 300


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()