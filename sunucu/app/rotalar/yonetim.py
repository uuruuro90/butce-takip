"""Yalnız yönetici: varsayılan kategoriler ve anonim sayılar."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.bagimliliklar import yonetici_gerekli
from app.modeller import KategoriCikti, KategoriGirdi, YonetimOzeti
from app.orm_modeller import Butce, Hesap, Islem, Kategori, Kullanici
from app.veritabani import get_db

router = APIRouter(
    prefix="/yonetim",
    tags=["yonetim"],
    dependencies=[Depends(yonetici_gerekli)],
)


def ad_denetle(db: Session, veri: KategoriGirdi, haric_id: int | None = None):
    sorgu = select(Kategori).where(
        Kategori.kullanici_id.is_(None),
        Kategori.ad == veri.ad,
        Kategori.tur == veri.tur,
    )
    var_olan = db.scalars(sorgu).first()
    if var_olan and var_olan.id != haric_id:
        raise HTTPException(status_code=409, detail="Bu kategori zaten var")


@router.post("/kategoriler", response_model=KategoriCikti, status_code=201)
def kategori_ekle(veri: KategoriGirdi, db: Session = Depends(get_db)):
    ad_denetle(db, veri)
    kategori = Kategori(**veri.model_dump(), kullanici_id=None)
    db.add(kategori)
    db.commit()
    return kategori


@router.put("/kategoriler/{kategori_id}", response_model=KategoriCikti)
def kategori_guncelle(
    kategori_id: int, veri: KategoriGirdi, db: Session = Depends(get_db)
):
    kategori = db.get(Kategori, kategori_id)
    if kategori is None or kategori.kullanici_id is not None:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    ad_denetle(db, veri, haric_id=kategori.id)
    if veri.tur != kategori.tur:
        kullanimda = any(
            db.scalars(select(t.id).where(t.kategori_id == kategori.id)).first()
            for t in (Islem, Butce)
        )
        if kullanimda:  # türü değiştirmek eski bakiyeleri bozardı
            raise HTTPException(status_code=409, detail="Kategori kullanımda")
    kategori.ad, kategori.tur = veri.ad, veri.tur
    db.commit()
    return kategori


@router.get("/ozet", response_model=YonetimOzeti)
def ozet(db: Session = Depends(get_db)):
    def say(tablo) -> int:
        return db.scalar(select(func.count()).select_from(tablo))

    return YonetimOzeti(
        kullanici_sayisi=say(Kullanici),
        hesap_sayisi=say(Hesap),
        islem_sayisi=say(Islem),
    )
