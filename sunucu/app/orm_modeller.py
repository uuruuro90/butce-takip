"""Veritabanı tabloları. Para tutarları kuruş cinsinden tam sayıdır."""

from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani import Base


class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_adi: Mapped[str] = mapped_column(unique=True)
    sifre_ozeti: Mapped[str]
    rol: Mapped[str] = mapped_column(default="kullanici")  # kullanici | yonetici


class Hesap(Base):
    __tablename__ = "hesaplar"

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    ad: Mapped[str]
    tur: Mapped[str]  # nakit | banka | kredi
    acilis_kurus: Mapped[int] = mapped_column(default=0)

    # 1-N ilişki: hesap silinirse işlemleri de silinir.
    islemler: Mapped[list["Islem"]] = relationship(
        back_populates="hesap", cascade="all, delete-orphan"
    )


class Kategori(Base):
    __tablename__ = "kategoriler"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Boş ise herkese açık varsayılan kategori.
    kullanici_id: Mapped[int | None] = mapped_column(ForeignKey("kullanicilar.id"))
    ad: Mapped[str]
    tur: Mapped[str]  # gelir | gider


class Islem(Base):
    __tablename__ = "islemler"
    __table_args__ = (CheckConstraint("tutar_kurus > 0", name="ck_tutar_pozitif"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    hesap_id: Mapped[int] = mapped_column(ForeignKey("hesaplar.id"))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategoriler.id"))
    tutar_kurus: Mapped[int]
    tarih: Mapped[str]  # "2026-12-25"
    aciklama: Mapped[str] = mapped_column(default="")

    hesap: Mapped["Hesap"] = relationship(back_populates="islemler")


class Butce(Base):
    __tablename__ = "butceler"
    __table_args__ = (
        UniqueConstraint("kullanici_id", "kategori_id", "ay", name="ux_butce"),
        CheckConstraint("sinir_kurus > 0", name="ck_sinir_pozitif"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategoriler.id"))
    ay: Mapped[str]  # "2026-12"
    sinir_kurus: Mapped[int]
