from sqlalchemy import update

from app.main import app
from app.orm_modeller import Kullanici
from app.veritabani import get_db
from tests.test_islemler import basliklar, hazirla


def yonetici_yap(ad: str) -> None:
    uretec = app.dependency_overrides[get_db]()
    db = next(uretec)
    db.execute(update(Kullanici).where(Kullanici.kullanici_adi == ad).values(rol="yonetici"))
    db.commit()
    uretec.close()


def butce_verisi(kategori) -> dict:
    return {"kategoriId": kategori["id"], "ay": "2026-12", "sinirKurus": 1000}


def test_ayni_ay_ikinci_butce_409(istemci):
    b, _, kategori, _ = hazirla(istemci, "ayse")
    veri = butce_verisi(kategori)
    assert istemci.post("/butceler", json=veri, headers=b).status_code == 201
    assert istemci.post("/butceler", json=veri, headers=b).status_code == 409


def test_aylik_rapor(istemci):
    b, _, kategori, islem = hazirla(istemci, "ayse")
    istemci.post("/butceler", json=butce_verisi(kategori), headers=b)
    istemci.post("/islemler", json=islem, headers=b)
    rapor = istemci.get("/raporlar/aylik?ay=2026-12", headers=b).json()
    assert rapor["giderKurus"] == 1250
    assert rapor["netKurus"] == -1250
    assert rapor["kategoriler"][0]["yuzde"] == 125


def test_rapor_baskasinin_harcamasini_icermez(istemci):
    a, _, _, islem = hazirla(istemci, "ayse")
    istemci.post("/islemler", json=islem, headers=a)
    b = basliklar(istemci, "berk")
    rapor = istemci.get("/raporlar/aylik?ay=2026-12", headers=b).json()
    assert rapor["giderKurus"] == 0


def test_baskasinin_butcesi_404(istemci):
    a, _, kategori_a, _ = hazirla(istemci, "ayse")
    butce = istemci.post("/butceler", json=butce_verisi(kategori_a), headers=a).json()
    b, _, kategori_b, _ = hazirla(istemci, "berk")
    yol = f"/butceler/{butce['id']}"
    veri = butce_verisi(kategori_b)
    assert istemci.put(yol, json=veri, headers=b).status_code == 404
    assert istemci.delete(yol, headers=b).status_code == 404


def test_hatali_ay_422(istemci):
    b = basliklar(istemci, "ayse")
    assert istemci.get("/raporlar/aylik?ay=2026-1", headers=b).status_code == 422


def test_kullanici_yonetim_403(istemci):
    b = basliklar(istemci, "ayse")
    assert istemci.get("/yonetim/ozet", headers=b).status_code == 403


def test_yonetici_kategori_ekler_ozet_gorur(istemci):
    b = basliklar(istemci, "admin1")
    yonetici_yap("admin1")
    veri = {"ad": "Sağlık", "tur": "gider"}
    cevap = istemci.post("/yonetim/kategoriler", json=veri, headers=b)
    assert cevap.status_code == 201
    assert cevap.json()["kullaniciId"] is None
    assert istemci.get("/yonetim/ozet", headers=b).json()["kullaniciSayisi"] == 1
