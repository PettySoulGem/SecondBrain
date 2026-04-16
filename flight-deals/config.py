from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Amadeus
    amadeus_client_id: str = ""
    amadeus_client_secret: str = ""
    amadeus_hostname: str = "test"

    # Telegram
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    # Deal detection
    hard_threshold_pct: float = 40.0
    soft_threshold_pct: float = 25.0
    min_baseline_samples: int = 5
    baseline_phase_days: int = 14

    # Polling
    poll_interval_minutes: int = 110

    # Dashboard
    dashboard_api_key: str = "change_me"

    # Database
    database_url: str = "sqlite:///./flight_deals.db"


settings = Settings()
