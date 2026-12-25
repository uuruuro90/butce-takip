def basliklar(istemci, ad: str) -> dict[str, str]:
    istemci.post("/auth/kayit", json={"kullaniciAdi": ad, "sifre": "Gizli1234!"})
    cevap = istemci.post("/auth/token", data={"username": ad, "password": "Gizli1234!"})
    return {"Authorization": f"Bearer {cevap.json()['access_token']}"}


def hazirla(istemci, ad: str):
    """Kullanıcı + bir hesap + bir gider kategorisi."""
    b = basliklar(istemci, ad)
    hesap = istemci.post(
        "/hesaplar",
        json={"ad": "Banka", "tur": "banka", "acilisKurus": 10000},
        headers=b,
    ).json()
    kategori = istemci.post(
        "/kategoriler", json={"ad": f"Yemek-{ad}", "tur": "gider"}, headers=b
    ).json()
    islem = {
        "hesapId": hesap["id"],
        "kategoriId": kategori["id"],
        "tutarKurus": 1250,
        "tarih": "2026-12-25",
    }
    return b, hesap, kategori, islem


def test_gider_bakiyeyi_dusurur(istemci):
    b, _, _, islem = hazirla(istemci, "ayse")
    assert istemci.post("/islemler", json=islem, headers=b).status_code == 201
    hesaplar = istemci.get("/hesaplar", headers=b).json()
    assert hesaplar[0]["bakiyeKurus"] == 8750


def test_sifir_tutar_422(istemci):
    b, _, _, islem = hazirla(istemci, "ayse")
    cevap = istemci.post("/islemler", json={**islem, "tutarKurus": 0}, headers=b)
    assert cevap.status_code == 422


def test_baskasinin_hesabina_islem_404(istemci):
    _, hesap_a, _, _ = hazirla(istemci, "ayse")
    b, _, _, islem = hazirla(istemci, "berk")
    cevap = istemci.post(
        "/islemler", json={**islem, "hesapId": hesap_a["id"]}, headers=b
    )
    assert cevap.status_code == 404


def test_baskasinin_kategorisi_404(istemci):
    _, _, kategori_a, _ = hazirla(istemci, "ayse")
    b, _, _, islem = hazirla(istemci, "berk")
    cevap = istemci.post(
        "/islemler", json={**islem, "kategoriId": kategori_a["id"]}, headers=b
    )
    assert cevap.status_code == 404


def test_baskasinin_hesabi_degistirilemez_silinemez(istemci):
    _, hesap_a, _, _ = hazirla(istemci, "ayse")
    b = basliklar(istemci, "berk")
    yol = f"/hesaplar/{hesap_a['id']}"
    veri = {"ad": "X", "tur": "nakit"}
    assert istemci.put(yol, json=veri, headers=b).status_code == 404
    assert istemci.delete(yol, headers=b).status_code == 404


def test_baskasinin_islemi_404_ve_listede_yok(istemci):
    a, _, _, islem_a = hazirla(istemci, "ayse")
    kayit = istemci.post("/islemler", json=islem_a, headers=a).json()
    b, _, _, islem_b = hazirla(istemci, "berk")
    yol = f"/islemler/{kayit['id']}"
    assert istemci.get(yol, headers=b).status_code == 404
    assert istemci.put(yol, json=islem_b, headers=b).status_code == 404
    assert istemci.delete(yol, headers=b).status_code == 404
    assert istemci.get("/islemler", headers=b).json() == []


def test_tarih_suzgeci_ve_sayfalama(istemci):
    b, _, _, islem = hazirla(istemci, "ayse")
    for tarih in ["2026-11-10", "2026-12-01", "2026-12-20"]:
        istemci.post("/islemler", json={**islem, "tarih": tarih}, headers=b)
    aralik = istemci.get("/islemler?baslangic=2026-12-01", headers=b).json()
    assert [i["tarih"] for i in aralik] == ["2026-12-20", "2026-12-01"]
    ikinci = istemci.get("/islemler?sayfa=2&boyut=2", headers=b).json()
    assert [i["tarih"] for i in ikinci] == ["2026-11-10"]


def test_hesap_silinince_islemler_de_silinir(istemci):
    b, hesap, _, islem = hazirla(istemci, "ayse")
    istemci.post("/islemler", json=islem, headers=b)
    assert istemci.delete(f"/hesaplar/{hesap['id']}", headers=b).status_code == 204
    assert istemci.get("/islemler", headers=b).json() == []
