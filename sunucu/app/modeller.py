"""Pydantic girdi ve çıktı modelleri (JSON tarafı camelCase)."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel

PARA_SINIRI = 10**12  # kuruş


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


class HesapGirdi(TabanModel):
    ad: str = Field(min_length=1, max_length=50)
    tur: Literal["nakit", "banka", "kredi"]
    acilis_kurus: int = Field(default=0, ge=-PARA_SINIRI, le=PARA_SINIRI)


class HesapCikti(HesapGirdi):
    id: int
    bakiye_kurus: int


class KategoriGirdi(TabanModel):
    ad: str = Field(min_length=1, max_length=50)
    tur: Literal["gelir", "gider"]


class KategoriCikti(KategoriGirdi):
    id: int
    kullanici_id: int | None


class IslemGirdi(TabanModel):
    hesap_id: int
    kategori_id: int
    tutar_kurus: int = Field(gt=0, le=PARA_SINIRI)
    tarih: date
    aciklama: str = Field(default="", max_length=200)


class IslemCikti(IslemGirdi):
    id: int


AY_KALIBI = r"^\d{4}-(0[1-9]|1[0-2])$"


class ButceGirdi(TabanModel):
    kategori_id: int
    ay: str = Field(pattern=AY_KALIBI)
    sinir_kurus: int = Field(gt=0, le=PARA_SINIRI)


class ButceCikti(ButceGirdi):
    id: int


class KategoriOzeti(TabanModel):
    kategori_id: int
    ad: str
    harcanan_kurus: int
    sinir_kurus: int | None
    yuzde: int | None


class AylikRapor(TabanModel):
    ay: str
    gelir_kurus: int
    gider_kurus: int
    net_kurus: int
    kategoriler: list[KategoriOzeti]


class YonetimOzeti(TabanModel):
    """Yalnız sayılar: kişisel veri yoktur."""

    kullanici_sayisi: int
    hesap_sayisi: int
    islem_sayisi: int
