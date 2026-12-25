"""Şifre özetleme (bcrypt) ve JWT üretme/çözme."""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.ayarlar import ayarlar

ALGORITMA = "HS256"


def sifre_ozetle(sifre: str) -> str:
    return bcrypt.hashpw(sifre.encode(), bcrypt.gensalt()).decode()


def sifre_dogrula(sifre: str, ozet: str) -> bool:
    try:
        return bcrypt.checkpw(sifre.encode(), ozet.encode())
    except ValueError:  # bcrypt 72 bayttan uzun şifreyi reddeder
        return False


def token_uret(kullanici_id: int) -> str:
    bitis = datetime.now(timezone.utc) + timedelta(minutes=ayarlar.token_dakika)
    veri = {"sub": str(kullanici_id), "exp": bitis}
    return jwt.encode(veri, ayarlar.secret_key, algorithm=ALGORITMA)


def token_coz(token: str) -> int:
    veri = jwt.decode(
        token,
        ayarlar.secret_key,
        algorithms=[ALGORITMA],
        options={"require": ["sub", "exp"]},
    )
    return int(veri["sub"])
