from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # OpenRouter
    openrouter_api_key: str
    openrouter_model: str = "openai/gpt-4o-mini"  # override in .env
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # App
    app_name: str = "FinalMeeting"
    debug: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
