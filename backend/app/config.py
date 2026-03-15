from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration."""

    app_name: str = "AI Interview Platform"
    debug: bool = True

    # Database
    database_url: str = "sqlite:///./ai_interview.db"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_default_model: str = "llama3"
    ollama_timeout_seconds: int = 60

    class Config:
        env_file = ".env"


settings = Settings()

