from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import ROOT_ENV, Settings


def test_defaults_without_future_credentials():
    config = Settings(_env_file=None)
    assert config.app_name == "CareLedger-Pro"
    assert config.app_env == "development" and config.show_docs
    assert config.backend_host == "127.0.0.1" and config.backend_port == 8000
    assert config.api_prefix == "/api/v1"
    assert not config.debug and config.log_level == "INFO"
    assert config.allowed_origins == ["http://127.0.0.1:5173"]
    assert ROOT_ENV == Path(__file__).resolve().parents[2] / ".env"


def test_shared_template_ignores_unused_integrations(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    config = Settings(_env_file=ROOT_ENV.with_name(".env.example"))
    assert config.backend_port == 8000
    assert "db_password" not in config.model_dump()
    assert "jwt_secret" not in config.model_dump()


def test_environment_takes_precedence(monkeypatch, tmp_path):
    file = tmp_path / "synthetic-settings"
    file.write_text("BACKEND_PORT=8111\nLOG_LEVEL=WARNING\n", encoding="utf-8")
    monkeypatch.setenv("BACKEND_PORT", "8234")
    monkeypatch.setenv("DOCS_ENABLED", "false")
    monkeypatch.setenv("FRONTEND_ORIGIN", "http://localhost:5173, https://example.test")
    config = Settings(_env_file=file)
    assert config.backend_port == 8234 and config.log_level == "WARNING"
    assert not config.show_docs
    assert config.allowed_origins == ["http://localhost:5173", "https://example.test"]


@pytest.mark.parametrize("key,value", [
    ("BACKEND_PORT", "0"), ("BACKEND_PORT", "65536"), ("BACKEND_PORT", "invalid"),
    ("APP_ENV", "unknown"), ("LOG_LEVEL", "verbose"), ("BACKEND_HOST", "0.0.0.0"),
    ("API_VERSION", "v2"), ("DEBUG", "sometimes"),
])
def test_invalid_environment_is_rejected(monkeypatch, key, value):
    monkeypatch.setenv(key, value)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


@pytest.mark.parametrize("origin", [
    "*", "https://*.example.test", "https://example.test/path", "file:///tmp",
    "https://user@example.test", "http://localhost:5173?x", "https://example.test#fragment",
    "http://localhost:0", "https://example.test,*", "",
])
def test_invalid_origin_rejected(origin):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, frontend_origin=origin)


def test_production_fails_closed():
    production = Settings(_env_file=None, app_env="production")
    assert not production.show_docs and not production.debug
    assert production.allowed_origins == []
    for option in ({"debug": True}, {"docs_enabled": True}, {"log_level": "DEBUG"},
                   {"frontend_origin": "http://localhost:5173"}):
        with pytest.raises(ValidationError):
            Settings(_env_file=None, app_env="production", **option)
