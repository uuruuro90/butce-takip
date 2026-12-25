"""Veri erişim katmanı: her sorgu isteği yapan kullanıcıya süzülür."""

from datetime import date

from fastapi import Depends, HTTPException
from sqlalchemy import case, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.bagimliliklar import mevcut_kullanici
from app.modeller import (
    AylikRapor,
    ButceGirdi,
    HesapCikti,
    HesapGirdi,
    IslemGirdi,
    KategoriGirdi,
    KategoriOzeti,
)
from app.orm_modeller import Butce, Hesap, Islem, Kategori, Kullanici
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

    def islem_getir(self, islem_id: int) -> Islem:
        return self._islem(islem_id)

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

    # --- Bütçeler ---
    def _butce(self, butce_id: int) -> Butce:
        butce = self.db.get(Butce, butce_id)
        if butce is None or butce.kullanici_id != self.kullanici_id:
            raise bulunamadi("Bütçe")
        return butce

    def _butce_denetle(self, veri: ButceGirdi, haric_id: int | None = None):
        kategori = self.db.get(Kategori, veri.kategori_id)
        if kategori is None or kategori.kullanici_id not in (None, self.kullanici_id):
            raise bulunamadi("Kategori")
        if kategori.tur != "gider":
            raise HTTPException(
                status_code=422, detail="Bütçe yalnız gider kategorisine konur"
            )
        sorgu = select(Butce).where(
            Butce.kullanici_id == self.kullanici_id,
            Butce.kategori_id == veri.kategori_id,
            Butce.ay == veri.ay,
        )
        var_olan = self.db.scalars(sorgu).first()
        if var_olan and var_olan.id != haric_id:
            raise HTTPException(status_code=409, detail="Bu ay için bütçe zaten var")

    def _butceyi_kaydet(self, butce: Butce) -> Butce:
        try:
            self.db.commit()
        except IntegrityError:  # veritabanındaki UNIQUE kısıtı
            self.db.rollback()
            raise HTTPException(
                status_code=409, detail="Bu ay için bütçe zaten var"
            ) from None
        return butce

    def butceleri_listele(self, ay: str) -> list[Butce]:
        sorgu = select(Butce).where(
            Butce.kullanici_id == self.kullanici_id, Butce.ay == ay
        )
        return list(self.db.scalars(sorgu.order_by(Butce.id)))

    def butce_ekle(self, veri: ButceGirdi) -> Butce:
        self._butce_denetle(veri)
        butce = Butce(**veri.model_dump(), kullanici_id=self.kullanici_id)
        self.db.add(butce)
        return self._butceyi_kaydet(butce)

    def butce_guncelle(self, butce_id: int, veri: ButceGirdi) -> Butce:
        butce = self._butce(butce_id)
        self._butce_denetle(veri, haric_id=butce.id)
        for alan, deger in veri.model_dump().items():
            setattr(butce, alan, deger)
        return self._butceyi_kaydet(butce)

    def butce_sil(self, butce_id: int) -> None:
        self.db.delete(self._butce(butce_id))
        self.db.commit()

    # --- Aylık rapor ---
    def aylik_rapor(self, ay: str) -> AylikRapor:
        # Toplama işini veritabanı yapar: SUM + GROUP BY.
        sorgu = (
            select(
                Kategori.id, Kategori.ad, Kategori.tur, func.sum(Islem.tutar_kurus)
            )
            .join(Islem, Islem.kategori_id == Kategori.id)
            .where(
                Islem.kullanici_id == self.kullanici_id,
                Islem.tarih >= f"{ay}-01",
                Islem.tarih <= f"{ay}-31",
            )
            .group_by(Kategori.id, Kategori.ad, Kategori.tur)
        )
        gelir = 0
        harcamalar: dict[int, tuple[str, int]] = {}
        for kategori_id, ad, tur, toplam in self.db.execute(sorgu):
            if tur == "gelir":
                gelir += toplam
            else:
                harcamalar[kategori_id] = (ad, toplam)
        gider = sum(toplam for _, toplam in harcamalar.values())

        sinirlar = {b.kategori_id: b.sinir_kurus for b in self.butceleri_listele(ay)}
        ozetler = []
        for kategori_id in sorted(set(harcamalar) | set(sinirlar)):
            if kategori_id in harcamalar:
                ad, harcanan = harcamalar[kategori_id]
            else:
                ad, harcanan = self.db.get(Kategori, kategori_id).ad, 0
            sinir = sinirlar.get(kategori_id)
            ozetler.append(
                KategoriOzeti(
                    kategori_id=kategori_id,
                    ad=ad,
                    harcanan_kurus=harcanan,
                    sinir_kurus=sinir,
                    yuzde=harcanan * 100 // sinir if sinir else None,
                )
            )
        return AylikRapor(
            ay=ay,
            gelir_kurus=gelir,
            gider_kurus=gider,
            net_kurus=gelir - gider,
            kategoriler=ozetler,
        )


def butce_servisi(
    db: Session = Depends(get_db),
    kullanici: Kullanici = Depends(mevcut_kullanici),
) -> ButceServisi:
    return ButceServisi(db, kullanici.id)
