BILGI = {"kullaniciAdi": "ayse", "sifre": "Gizli1234!"}


def kayit_ve_giris(istemci) -> str:
    istemci.post("/auth/kayit", json=BILGI)
    cevap = istemci.post(
        "/auth/token",
        data={"username": BILGI["kullaniciAdi"], "password": BILGI["sifre"]},
    )
    return cevap.json()["access_token"]


def test_kayit_201_ve_sifre_donmez(istemci):
    cevap = istemci.post("/auth/kayit", json=BILGI)
    assert cevap.status_code == 201
    assert set(cevap.json()) == {"id", "kullaniciAdi", "rol"}


def test_ayni_ad_409(istemci):
    istemci.post("/auth/kayit", json=BILGI)
    assert istemci.post("/auth/kayit", json=BILGI).status_code == 409


def test_kisa_sifre_422(istemci):
    cevap = istemci.post("/auth/kayit", json={**BILGI, "sifre": "123"})
    assert cevap.status_code == 422


def test_yanlis_sifre_401(istemci):
    istemci.post("/auth/kayit", json=BILGI)
    cevap = istemci.post(
        "/auth/token", data={"username": "ayse", "password": "yanlis-sifre"}
    )
    assert cevap.status_code == 401


def test_tokensiz_401(istemci):
    assert istemci.get("/auth/ben").status_code == 401


def test_sahte_token_401(istemci):
    cevap = istemci.get("/auth/ben", headers={"Authorization": "Bearer sahte"})
    assert cevap.status_code == 401


def test_token_ile_ben(istemci):
    token = kayit_ve_giris(istemci)
    cevap = istemci.get("/auth/ben", headers={"Authorization": f"Bearer {token}"})
    assert cevap.status_code == 200
    assert cevap.json()["rol"] == "kullanici"
