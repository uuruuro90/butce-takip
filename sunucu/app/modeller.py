"""Pydantic girdi ve çıktı modelleri (JSON tarafı camelCase)."""

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class TabanModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True
    )


class KayitGirdi(TabanModel):
    kullanici_adi: str = Field(min_length=3, max_length=30)
    sifre: str = Field(min_length=8, max_length=72)

    @field_validator("sifre")
    @classmethod
    def bayt_siniri(cls, sifre: str) -> str:
        if len(sifre.encode()) > 72:
            raise ValueError("Şifre en çok 72 bayt olabilir")
        return sifre


class KullaniciCikti(TabanModel):
    """Cevapta şifre ya da özet YOKTUR."""

    id: int
    kullanici_adi: str
    rol: str


class TokenCikti(BaseModel):
    # OAuth2 standardı bu iki adı aynen ister.
    access_token: str
    token_type: str = "bearer"
