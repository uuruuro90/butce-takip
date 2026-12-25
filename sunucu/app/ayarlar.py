"""Gizli ayarlar .env dosyasından okunur."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    secret_key: str
    token_dakika: int = 60


ayarlar = Ayarlar()
