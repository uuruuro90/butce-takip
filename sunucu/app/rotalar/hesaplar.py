from fastapi import APIRouter, Depends

from app.modeller import HesapCikti, HesapGirdi
from app.servis import ButceServisi, butce_servisi

router = APIRouter(prefix="/hesaplar", tags=["hesaplar"])


@router.get("", response_model=list[HesapCikti])
def listele(servis: ButceServisi = Depends(butce_servisi)):
    return servis.hesaplari_listele()


@router.post("", response_model=HesapCikti, status_code=201)
def ekle(veri: HesapGirdi, servis: ButceServisi = Depends(butce_servisi)):
    return servis.hesap_ekle(veri)


@router.put("/{hesap_id}", response_model=HesapCikti)
def guncelle(
    hesap_id: int, veri: HesapGirdi, servis: ButceServisi = Depends(butce_servisi)
):
    return servis.hesap_guncelle(hesap_id, veri)


@router.delete("/{hesap_id}", status_code=204)
def sil(hesap_id: int, servis: ButceServisi = Depends(butce_servisi)):
    servis.hesap_sil(hesap_id)
