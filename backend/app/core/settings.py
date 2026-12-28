from pathlib import Path
from typing import Self

from pydantic import PostgresDsn, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url: PostgresDsn
    jwt_secret: SecretStr
    login_key_secret: SecretStr
    jwt_issuer: str
    jwt_audience: str

    @model_validator(mode="after")
    def check_config(self) -> Self:
        signing = self.jwt_secret.get_secret_value()
        attempts = self.login_key_secret.get_secret_value()
        if (
            signing == attempts
            or min(len(key.encode()) for key in (signing, attempts)) < 32
        ):
            raise ValueError("Use independent keys of at least 32 bytes")
        if not self.jwt_issuer.strip() or not self.jwt_audience.strip():
            raise ValueError("Missing JWT issuer or audience")
        if "REEMPLAZAR" in str(self.database_url) or not (
            self.database_url.path or ""
        ).strip("/"):
            raise ValueError("Configure application database")
        return self
