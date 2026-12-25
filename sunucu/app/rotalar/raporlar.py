from fastapi import APIRouter, Depends, Query

from app.modeller import AY_KALIBI, AylikRapor
from app.servis import ButceServisi, butce_servisi

router = APIRouter(prefix="/raporlar", tags=["raporlar"])


@router.get("/aylik", response_model=AylikRapor)
def aylik(
    ay: str = Query(pattern=AY_KALIBI),
    servis: ButceServisi = Depends(butce_servisi),
):
    return servis.aylik_rapor(ay)
