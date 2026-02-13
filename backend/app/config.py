from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LLM Browser Testing Platform"
    debug: bool = False
    database_url: str = "sqlite:///./llm_testing.db"
    max_concurrency: int = 3
    default_retry_count: int = 2
    screenshot_dir: str = "artifacts/screenshots"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
