"""Kimlik (401) ve rol (403) denetimleri."""

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.guvenlik import token_coz
from app.orm_modeller import Kullanici
from app.veritabani import get_db

oauth2 = OAuth2PasswordBearer(tokenUrl="auth/token")


def mevcut_kullanici(
    token: str = Depends(oauth2), db: Session = Depends(get_db)
) -> Kullanici:
    hata = HTTPException(
        status_code=401,
        detail="Kimlik doğrulanamadı",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        kullanici_id = token_coz(token)
    except (jwt.InvalidTokenError, ValueError):
        raise hata from None
    kullanici = db.get(Kullanici, kullanici_id)
    if kullanici is None:
        raise hata
    return kullanici


def yonetici_gerekli(
    kullanici: Kullanici = Depends(mevcut_kullanici),
) -> Kullanici:
    if kullanici.rol != "yonetici":
        raise HTTPException(status_code=403, detail="Yetkiniz yok")
    return kullanici
