# Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
# Contributors: Noupouwo Dongmo Stephane Merci <merci.noupouwo@gmail.com>
"""Application settings, read from environment variables and an optional .env file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).parents[2] / ".env"
DATABASE_SCHEME = "postgresql+asyncpg://"

DEPLOYED_ENVIRONMENTS = frozenset({"staging", "production"})

# Settings whose defaults only make sense on a developer's machine. Add a setting here
# when a deployed environment cannot work without it.
REQUIRED_WHEN_DEPLOYED = ("database_url", "redis_url", "cors_origins")


class Settings(BaseSettings):
    """Runtime configuration. Defaults suit local development only.

    Every variable is documented in docs/configuration.md and server/.env.example.
    Values that are or contain credentials are SecretStr, so they print as asterisks.
    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        extra="ignore",
        # "JWT_SECRET=" in a copied .env.example means "not set", not an empty secret.
        env_ignore_empty=True,
        # Validation errors end up in deploy logs and would otherwise quote the values.
        hide_input_in_errors=True,
    )

    environment: Literal["local", "test", "staging", "production"] = "local"
    database_url: SecretStr = SecretStr(
        "postgresql+asyncpg://safetypulse:safetypulse@localhost:5432/safetypulse"
    )
    redis_url: SecretStr = SecretStr("redis://localhost:6379/0")
    cors_origins: list[str] = ["http://localhost:3000"]

    # Optional until the feature that reads them lands.
    jwt_secret: SecretStr | None = Field(default=None, min_length=32)
    google_client_secret: SecretStr | None = None
    github_client_secret: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    tavily_api_key: SecretStr | None = None

    @field_validator("database_url")
    @classmethod
    def require_asyncpg_scheme(cls, value: SecretStr) -> SecretStr:
        """Raise if the URL would select a driver the server does not install."""
        if not value.get_secret_value().startswith(DATABASE_SCHEME):
            raise ValueError(f"DATABASE_URL must start with {DATABASE_SCHEME}")
        return value

    @model_validator(mode="after")
    def reject_local_defaults_when_deployed(self) -> Self:
        """Raise if staging or production would run on local development values."""
        if self.environment not in DEPLOYED_ENVIRONMENTS:
            return self
        fields = type(self).model_fields
        # Comparing values also catches a .env.example copied to a server unchanged.
        missing = [
            name.upper()
            for name in REQUIRED_WHEN_DEPLOYED
            if getattr(self, name) == fields[name].default
        ]
        if missing:
            raise ValueError(
                f"{', '.join(missing)} must be set to non-local values "
                f"when ENVIRONMENT={self.environment}"
            )
        return self


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings, read once."""
    return Settings()
