# Author: Noupouwo Dongmo Stephane Merci <merci.noupouwo@gmail.com>
"""Tests for settings loading, deployed-environment checks and secret masking."""

from pathlib import Path

import pytest
from dotenv import dotenv_values
from pydantic import ValidationError

from app.core.config import Settings

ENV_EXAMPLE = Path(__file__).parents[2] / ".env.example"
DEPLOYED_ENV = {
    "DATABASE_URL": "postgresql+asyncpg://app:db-password@db.internal:5432/app",
    "REDIS_URL": "rediss://:redis-password@redis.internal:6379/0",
    "CORS_ORIGINS": '["https://safetypulse.example"]',
}


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ignore the developer's own variables and .env file."""
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    monkeypatch.setitem(Settings.model_config, "env_file", None)


def set_env(monkeypatch: pytest.MonkeyPatch, values: dict[str, str]) -> None:
    """Set several environment variables for one test."""
    for name, value in values.items():
        monkeypatch.setenv(name, value)


def test_local_settings_need_no_environment_variables() -> None:
    settings = Settings()
    assert settings.environment == "local"
    assert settings.jwt_secret is None


@pytest.mark.parametrize("environment", ["staging", "production"])
def test_deployed_settings_load_when_required_values_are_set(
    monkeypatch: pytest.MonkeyPatch, environment: str
) -> None:
    set_env(monkeypatch, DEPLOYED_ENV | {"ENVIRONMENT": environment})
    settings = Settings()
    assert settings.database_url.get_secret_value() == DEPLOYED_ENV["DATABASE_URL"]
    assert settings.cors_origins == ["https://safetypulse.example"]


@pytest.mark.parametrize("environment", ["staging", "production"])
@pytest.mark.parametrize("missing", sorted(DEPLOYED_ENV))
def test_deployed_settings_reject_a_missing_required_value(
    monkeypatch: pytest.MonkeyPatch, environment: str, missing: str
) -> None:
    set_env(monkeypatch, DEPLOYED_ENV | {"ENVIRONMENT": environment})
    monkeypatch.delenv(missing)
    with pytest.raises(ValidationError, match=f"{missing} must be set"):
        Settings()


def test_deployed_settings_reject_an_unchanged_env_example(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ENVIRONMENT", "production")
    with pytest.raises(ValidationError, match="DATABASE_URL, REDIS_URL, CORS_ORIGINS"):
        Settings(_env_file=ENV_EXAMPLE)


@pytest.mark.parametrize("scheme", ["postgres", "postgresql"])
def test_database_url_without_asyncpg_driver_is_rejected(
    monkeypatch: pytest.MonkeyPatch, scheme: str
) -> None:
    monkeypatch.setenv("DATABASE_URL", f"{scheme}://app:db-password@db.internal/app")
    with pytest.raises(ValidationError, match="must start with") as error:
        Settings()
    assert "db-password" not in str(error.value)


def test_short_jwt_secret_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET", "too-short")
    with pytest.raises(ValidationError, match="jwt_secret"):
        Settings()


def test_secrets_are_masked_when_settings_are_printed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_env(monkeypatch, DEPLOYED_ENV | {"ANTHROPIC_API_KEY": "anthropic-key"})
    printed = repr(Settings())
    for secret in ("db-password", "redis-password", "anthropic-key"):
        assert secret not in printed


def test_validation_errors_do_not_contain_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    set_env(monkeypatch, DEPLOYED_ENV | {"ENVIRONMENT": "production"})
    monkeypatch.setenv("JWT_SECRET", "too-short")
    monkeypatch.delenv("CORS_ORIGINS")
    with pytest.raises(ValidationError) as short_secret:
        Settings()
    monkeypatch.delenv("JWT_SECRET")
    with pytest.raises(ValidationError) as missing_origin:
        Settings()
    message = f"{short_secret.value} {missing_origin.value}"
    for secret in ("too-short", "db-password", "redis-password"):
        assert secret not in message


def test_env_example_lists_every_setting_and_loads() -> None:
    documented = {name.lower() for name in dotenv_values(ENV_EXAMPLE)}
    assert documented == set(Settings.model_fields)
    assert Settings(_env_file=ENV_EXAMPLE) == Settings()
