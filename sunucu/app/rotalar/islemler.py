from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query

from app.modeller import IslemCikti, IslemGirdi
from app.servis import ButceServisi, butce_servisi

router = APIRouter(prefix="/islemler", tags=["islemler"])


@router.get("", response_model=list[IslemCikti])
def listele(
    baslangic: date | None = None,
    bitis: date | None = None,
    hesap_id: int | None = Query(default=None, alias="hesapId"),
    kategori_id: int | None = Query(default=None, alias="kategoriId"),
    tur: Literal["gelir", "gider"] | None = None,
    sayfa: int = Query(default=1, ge=1, le=100000),
    boyut: int = Query(default=20, ge=1, le=100),
    servis: ButceServisi = Depends(butce_servisi),
):
    return servis.islemleri_listele(
        baslangic, bitis, hesap_id, kategori_id, tur, sayfa, boyut
    )


@router.get("/{islem_id}", response_model=IslemCikti)
def getir(islem_id: int, servis: ButceServisi = Depends(butce_servisi)):
    return servis.islem_getir(islem_id)


@router.post("", response_model=IslemCikti, status_code=201)
def ekle(veri: IslemGirdi, servis: ButceServisi = Depends(butce_servisi)):
    return servis.islem_ekle(veri)


@router.put("/{islem_id}", response_model=IslemCikti)
def guncelle(
    islem_id: int, veri: IslemGirdi, servis: ButceServisi = Depends(butce_servisi)
):
    return servis.islem_guncelle(islem_id, veri)


@router.delete("/{islem_id}", status_code=204)
def sil(islem_id: int, servis: ButceServisi = Depends(butce_servisi)):
    servis.islem_sil(islem_id)
