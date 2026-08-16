from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    supabase_db_name: str
    supabase_db_user: str
    supabase_db_password: str
    supabase_db_host: str
    supabase_db_port: int = 5432
    db_schema: str = "flow2026"

    flutterwave_secret_key: str = ""

    resend_api_key: str = ""
    resend_from_email: str = "Kohi Dojo <onboarding@resend.dev>"

    frontend_url: str = "http://127.0.0.1:5173"
    backend_url: str = "http://127.0.0.1:8000"

    staff_password: str = "changeme"

    event_name: str = "FLOW! Demo Day 2026"
    event_theme: str = "Create. Build. Belong."
    event_date_label: str = "Wednesday, 19 August 2026"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.supabase_db_user}:{self.supabase_db_password}"
            f"@{self.supabase_db_host}:{self.supabase_db_port}/{self.supabase_db_name}"
            f"?sslmode=require"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
