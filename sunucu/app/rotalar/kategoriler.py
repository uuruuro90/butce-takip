from fastapi import APIRouter, Depends

from app.modeller import KategoriCikti, KategoriGirdi
from app.servis import ButceServisi, butce_servisi

router = APIRouter(prefix="/kategoriler", tags=["kategoriler"])


@router.get("", response_model=list[KategoriCikti])
def listele(servis: ButceServisi = Depends(butce_servisi)):
    return servis.kategorileri_listele()


@router.post("", response_model=KategoriCikti, status_code=201)
def ekle(veri: KategoriGirdi, servis: ButceServisi = Depends(butce_servisi)):
    return servis.kategori_ekle(veri)
