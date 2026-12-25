from fastapi import APIRouter, Depends, Query

from app.modeller import AY_KALIBI, ButceCikti, ButceGirdi
from app.servis import ButceServisi, butce_servisi

router = APIRouter(prefix="/butceler", tags=["butceler"])


@router.get("", response_model=list[ButceCikti])
def listele(
    ay: str = Query(pattern=AY_KALIBI),
    servis: ButceServisi = Depends(butce_servisi),
):
    return servis.butceleri_listele(ay)


@router.post("", response_model=ButceCikti, status_code=201)
def ekle(veri: ButceGirdi, servis: ButceServisi = Depends(butce_servisi)):
    return servis.butce_ekle(veri)


@router.put("/{butce_id}", response_model=ButceCikti)
def guncelle(
    butce_id: int, veri: ButceGirdi, servis: ButceServisi = Depends(butce_servisi)
):
    return servis.butce_guncelle(butce_id, veri)


@router.delete("/{butce_id}", status_code=204)
def sil(butce_id: int, servis: ButceServisi = Depends(butce_servisi)):
    servis.butce_sil(butce_id)
