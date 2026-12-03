"""Settings and database target selection shared by the API and migrations."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    app_name: str = "Thouq API"
    environment: str = "development"  # development | test | staging | production
    api_prefix: str = "/api/v1"
# postgresql+psycopg://user:password@host:5432/dbname
    database_url: str = "postgresql+psycopg://thouq:thouq@localhost:5432/thouq"
    test_database_url: str | None = None

# Comma-separated origins allowed to call the API from a browser.
    cors_origins: str = "*"

# Authentica API key used to send verification codes by SMS. Never commit it.
    authentica_api_key: str = ""

# SMS delivery: "mock" prints the code to the console, "real" sends it through Authentica.
    sms_mode: str = "mock"

# Secret used to sign login tokens and hash verification codes. Never commit it.
    secret_key: str = ""

# App notifications (BE-25): "mock" logs them, "expo" sends them through the Expo push service.
    push_mode: str = "mock"

# Start of the shareable invite link; the code is added at the end, e.g. https://example.com/join
# Empty means the API returns invite_url: null and the app shares the code only.
    invite_base_url: str = ""

# Start of the web app, e.g. https://thouq.onrender.com (links given to Sauce).
    web_base_url: str = ""

# Header that carries the caller's real address behind a proxy, for the per-client limits
# (app/core/rate_limit.py). Empty means the connection's own address (local runs and tests).
    client_ip_header: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


def normalize_database_url(value: str | URL) -> URL:
    try:
        url = make_url(value)
        if url.drivername in {"postgres", "postgresql"}:
            url = url.set(drivername="postgresql+psycopg")
        return url
    except Exception:
        raise ValueError("Invalid database URL; check the local configuration.") from None


def validate_test_database_url(value: str | URL | None) -> URL:
    """Reject unapproved targets before any test connection is opened."""
    if not value:
        raise ValueError("TEST_DATABASE_URL is required in test mode; no fallback is allowed.")
    try:
        url = normalize_database_url(value)
        allowed = (
            url.drivername == "postgresql+psycopg"
            and url.host == "127.0.0.1"
            and url.port == 5432
            and url.database == "thouq_test"
            and url.username == "thouq_test"
            and bool(url.password)
            and not url.query
        )
    except Exception:
        allowed = False
    if not allowed:
        raise ValueError(
            "Unsafe TEST_DATABASE_URL: require PostgreSQL/Psycopg, "
            "127.0.0.1:5432, database and user thouq_test, a password, "
            "and no URL query parameters."
        ) from None
    return url


def get_database_url(settings: Settings | None = None) -> URL:
    settings = settings or get_settings()
    if settings.environment == "test":
        return validate_test_database_url(settings.test_database_url)
    return normalize_database_url(settings.database_url)


def get_database_connect_args() -> dict:
    # Explicit host address prevents ambient PostgreSQL HOSTADDR/service settings from
    # redirecting an otherwise validated local test URL.
    if get_settings().environment == "test":
        return {"hostaddr": "127.0.0.1", "connect_timeout": 5}
    return {}
