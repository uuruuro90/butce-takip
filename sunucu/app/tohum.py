"""Örnek veri: python -m app.tohum (yalnız yerel deneme hesapları)."""

from sqlalchemy import select

from app.guvenlik import sifre_ozetle
from app.orm_modeller import Kategori, Kullanici
from app.veritabani import Base, SessionLocal, engine

HESAPLAR = [
    ("yonetici", "Yonetici123!", "yonetici"),
    ("demo", "Demo1234!", "kullanici"),
]
KATEGORILER = [
    ("Market", "gider"),
    ("Ulaşım", "gider"),
    ("Kira", "gider"),
    ("Burs", "gelir"),
]


def tohumla() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        for ad, sifre, rol in HESAPLAR:
            if not db.scalar(select(Kullanici).where(Kullanici.kullanici_adi == ad)):
                db.add(
                    Kullanici(
                        kullanici_adi=ad, sifre_ozeti=sifre_ozetle(sifre), rol=rol
                    )
                )
        for ad, tur in KATEGORILER:
            sorgu = select(Kategori).where(
                Kategori.ad == ad, Kategori.kullanici_id.is_(None)
            )
            if not db.scalar(sorgu):
                db.add(Kategori(ad=ad, tur=tur))
        db.commit()
    print("Örnek veri hazır.")


if __name__ == "__main__":
    tohumla()
