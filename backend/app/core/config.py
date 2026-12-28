from pathlib import Path
from typing import Literal, Self

from pydantic import AnyHttpUrl, Field, SecretStr, TypeAdapter, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"
ORIGIN = TypeAdapter(AnyHttpUrl)


class Settings(BaseSettings):
    # The shared root template also contains settings for later modules.
    model_config = SettingsConfigDict(
        env_file=ROOT_ENV, env_file_encoding="utf-8", extra="ignore",
        hide_input_in_errors=True, frozen=True,
    )

    app_name: str = Field(default="CareLedger-Pro", pattern=r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,63}$")
    app_env: Literal["development", "test", "production"] = "development"
    api_version: Literal["v1"] = "v1"
    backend_host: Literal["127.0.0.1"] = "127.0.0.1"
    backend_port: int = Field(default=8000, ge=1, le=65535)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    debug: bool = False
    docs_enabled: bool | None = None
    frontend_origin: str | None = None

    db_host: Literal["127.0.0.1"] = "127.0.0.1"
    db_port: Literal[3306] = 3306
    db_name: Literal["careledger_pro", "careledger_pro_test", "careledger_pro_audit_t4"] = "careledger_pro"
    db_username: Literal["clp_runtime", "clp_test", "clp_t4_test", "clp_t4_reader"] = "clp_runtime"
    db_password: SecretStr | None = Field(default=None, repr=False, exclude=True)

    @field_validator("db_port", mode="before")
    @classmethod
    def parse_db_port(cls, value):
        return 3306 if value == "3306" else value

    @model_validator(mode="after")
    def check_database(self) -> Self:
        if self.db_name == "careledger_pro_audit_t4":
            if self.app_env != "test" or self.db_username not in ("clp_t4_test", "clp_t4_reader"):
                raise ValueError("Isolated test identity required")
        elif self.db_name == "careledger_pro_test":
            if self.app_env != "test" or self.db_username != "clp_test":
                raise ValueError("Disposable database requires test mode and account")
        elif self.db_username != "clp_runtime":
            raise ValueError("Runtime account required")
        if self.db_password is not None and not self.db_password.get_secret_value().strip():
            raise ValueError("Empty database credential")
        return self

    @property
    def api_prefix(self) -> str:
        return f"/api/{self.api_version}"

    @property
    def show_docs(self) -> bool:
        return self.app_env == "development" if self.docs_enabled is None else self.docs_enabled

    @property
    def allowed_origins(self) -> list[str]:
        if self.frontend_origin is None:
            return ["http://127.0.0.1:5173"] if self.app_env == "development" else []
        return self.frontend_origin.split(",")

    @field_validator("frontend_origin")
    @classmethod
    def check_origins(cls, value: str | None) -> str | None:
        if value is None:
            return None
        origins = []
        for item in value.split(","):
            raw = item.strip()
            parsed = ORIGIN.validate_python(raw)
            if (
                "*" in raw or parsed.username or parsed.password or parsed.port == 0
                or parsed.path != "/" or parsed.query is not None or parsed.fragment is not None
                or raw != str(parsed).removesuffix("/")
            ):
                raise ValueError("Use a canonical HTTP(S) origin without a path or credentials")
            origins.append(raw)
        return ",".join(dict.fromkeys(origins))

    @model_validator(mode="after")
    def check_production(self) -> Self:
        if self.app_env == "production":
            if self.debug or self.show_docs or self.log_level == "DEBUG":
                raise ValueError("Disable debug logging and documentation in production")
            if any(not origin.startswith("https://") for origin in self.allowed_origins):
                raise ValueError("Production browser origins must use HTTPS")
        return self
