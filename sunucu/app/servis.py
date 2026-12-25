"""Veri erişim katmanı: her sorgu isteği yapan kullanıcıya süzülür."""

from datetime import date

from fastapi import Depends, HTTPException
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.bagimliliklar import mevcut_kullanici
from app.modeller import HesapCikti, HesapGirdi, IslemGirdi, KategoriGirdi
from app.orm_modeller import Hesap, Islem, Kategori, Kullanici
from app.veritabani import get_db


def bulunamadi(ne: str) -> HTTPException:
    # Başkasının kaydı da 404 döner: varlığı bile sızdırılmaz.
    return HTTPException(status_code=404, detail=f"{ne} bulunamadı")


class ButceServisi:
    def __init__(self, db: Session, kullanici_id: int) -> None:
        self.db = db
        self.kullanici_id = kullanici_id

    # --- Hesaplar ---
    def _hesap(self, hesap_id: int) -> Hesap:
        hesap = self.db.get(Hesap, hesap_id)
        if hesap is None or hesap.kullanici_id != self.kullanici_id:
            raise bulunamadi("Hesap")
        return hesap

    def _hesap_cikti(self, hesap: Hesap) -> HesapCikti:
        # Bakiye = açılış + gelirler - giderler (SQL SUM ile).
        isaretli = case(
            (Kategori.tur == "gelir", Islem.tutar_kurus),
            else_=-Islem.tutar_kurus,
        )
        sorgu = (
            select(func.coalesce(func.sum(isaretli), 0))
            .select_from(Islem)
            .join(Kategori, Islem.kategori_id == Kategori.id)
            .where(Islem.hesap_id == hesap.id)
        )
        return HesapCikti(
            id=hesap.id,
            ad=hesap.ad,
            tur=hesap.tur,
            acilis_kurus=hesap.acilis_kurus,
            bakiye_kurus=hesap.acilis_kurus + self.db.scalar(sorgu),
        )

    def hesaplari_listele(self) -> list[HesapCikti]:
        sorgu = (
            select(Hesap)
            .where(Hesap.kullanici_id == self.kullanici_id)
            .order_by(Hesap.id)
        )
        return [self._hesap_cikti(h) for h in self.db.scalars(sorgu)]

    def hesap_ekle(self, veri: HesapGirdi) -> HesapCikti:
        hesap = Hesap(**veri.model_dump(), kullanici_id=self.kullanici_id)
        self.db.add(hesap)
        self.db.commit()
        return self._hesap_cikti(hesap)

    def hesap_guncelle(self, hesap_id: int, veri: HesapGirdi) -> HesapCikti:
        hesap = self._hesap(hesap_id)
        for alan, deger in veri.model_dump().items():
            setattr(hesap, alan, deger)
        self.db.commit()
        return self._hesap_cikti(hesap)

    def hesap_sil(self, hesap_id: int) -> None:
        self.db.delete(self._hesap(hesap_id))  # işlemleri de silinir
        self.db.commit()

    # --- Kategoriler ---
    def _gorunur_kategoriler(self):
        return or_(
            Kategori.kullanici_id.is_(None),
            Kategori.kullanici_id == self.kullanici_id,
        )

    def kategorileri_listele(self) -> list[Kategori]:
        sorgu = select(Kategori).where(self._gorunur_kategoriler())
        return list(self.db.scalars(sorgu.order_by(Kategori.id)))

    def kategori_ekle(self, veri: KategoriGirdi) -> Kategori:
        sorgu = select(Kategori).where(
            self._gorunur_kategoriler(),
            Kategori.ad == veri.ad,
            Kategori.tur == veri.tur,
        )
        if self.db.scalars(sorgu).first():
            raise HTTPException(status_code=409, detail="Bu kategori zaten var")
        kategori = Kategori(**veri.model_dump(), kullanici_id=self.kullanici_id)
        self.db.add(kategori)
        self.db.commit()
        return kategori

    # --- İşlemler ---
    def _islem(self, islem_id: int) -> Islem:
        islem = self.db.get(Islem, islem_id)
        if islem is None or islem.kullanici_id != self.kullanici_id:
            raise bulunamadi("İşlem")
        return islem

    def _islem_alanlari(self, veri: IslemGirdi) -> dict:
        # Hesap ve kategori de isteği yapana ait olmalı.
        self._hesap(veri.hesap_id)
        kategori = self.db.get(Kategori, veri.kategori_id)
        if kategori is None or kategori.kullanici_id not in (None, self.kullanici_id):
            raise bulunamadi("Kategori")
        alanlar = veri.model_dump()
        alanlar["tarih"] = veri.tarih.isoformat()
        return alanlar

    def islemleri_listele(
        self,
        baslangic: date | None,
        bitis: date | None,
        hesap_id: int | None,
        kategori_id: int | None,
        tur: str | None,
        sayfa: int,
        boyut: int,
    ) -> list[Islem]:
        sorgu = select(Islem).where(Islem.kullanici_id == self.kullanici_id)
        if baslangic:
            sorgu = sorgu.where(Islem.tarih >= baslangic.isoformat())
        if bitis:
            sorgu = sorgu.where(Islem.tarih <= bitis.isoformat())
        if hesap_id is not None:
            sorgu = sorgu.where(Islem.hesap_id == hesap_id)
        if kategori_id is not None:
            sorgu = sorgu.where(Islem.kategori_id == kategori_id)
        if tur:
            sorgu = sorgu.join(Kategori, Islem.kategori_id == Kategori.id).where(
                Kategori.tur == tur
            )
        sorgu = sorgu.order_by(Islem.tarih.desc(), Islem.id.desc())
        return list(self.db.scalars(sorgu.limit(boyut).offset((sayfa - 1) * boyut)))

    def islem_ekle(self, veri: IslemGirdi) -> Islem:
        islem = Islem(**self._islem_alanlari(veri), kullanici_id=self.kullanici_id)
        self.db.add(islem)
        self.db.commit()
        return islem

    def islem_guncelle(self, islem_id: int, veri: IslemGirdi) -> Islem:
        islem = self._islem(islem_id)
        for alan, deger in self._islem_alanlari(veri).items():
            setattr(islem, alan, deger)
        self.db.commit()
        return islem

    def islem_sil(self, islem_id: int) -> None:
        self.db.delete(self._islem(islem_id))
        self.db.commit()


def butce_servisi(
    db: Session = Depends(get_db),
    kullanici: Kullanici = Depends(mevcut_kullanici),
) -> ButceServisi:
    return ButceServisi(db, kullanici.id)
