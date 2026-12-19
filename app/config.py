from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Kepler's Desk"
    debug: bool = False

    database_url: str = "sqlite:///./data/keplers_desk.db"

    @property
    def database_path(self) -> Path:
        url = self.database_url
        if url.startswith("sqlite:///"):
            rel = url[len("sqlite:///") :]
            return Path(rel).resolve()
        return Path("data/keplers_desk.db").resolve()


class Constants(BaseSettings):
    g0_km_s2: float = 0.009798286708171422


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_constants() -> Constants:
    return Constants()


settings = get_settings()
constants = get_constants()
