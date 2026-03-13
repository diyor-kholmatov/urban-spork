from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    api_port: int = 8000
    database_url: str

    bot_token: str
    bot_webhook_secret: str
    bot_webhook_base_url: str | None = None

    default_timezone: str = "Asia/Tashkent"
    default_currency: str = "UZS"

    openai_api_key: str | None = None
    stt_model: str = "gpt-4o-mini-transcribe"


settings = Settings()
