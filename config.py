from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    DB_URL: PostgresDsn = Field(
        default=PostgresDsn(
            "postgresql+asyncpg://postgres:postgres@localhost:5432/users"
        )
    )
    SIGNING_KEY: str = Field(default="secret")
    AUDIENCE: list[str] = Field(default=["users"])
    ISSUER: str = Field(default="users")
    ACCESS_LIFETIME: int = 15


config = Config()
