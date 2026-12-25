"""Kayıt, giriş ve "ben kimim" uç noktaları."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.bagimliliklar import mevcut_kullanici
from app.guvenlik import sifre_dogrula, sifre_ozetle, token_uret
from app.modeller import KayitGirdi, KullaniciCikti, TokenCikti
from app.orm_modeller import Kullanici
from app.veritabani import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/kayit", response_model=KullaniciCikti, status_code=201)
def kayit(veri: KayitGirdi, db: Session = Depends(get_db)):
    kullanici = Kullanici(
        kullanici_adi=veri.kullanici_adi, sifre_ozeti=sifre_ozetle(veri.sifre)
    )
    db.add(kullanici)
    try:
        db.commit()
    except IntegrityError:  # kullanici_adi benzersiz
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Bu kullanıcı adı alınmış"
        ) from None
    return kullanici


@router.post("/token", response_model=TokenCikti)
def giris(
    form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    sorgu = select(Kullanici).where(Kullanici.kullanici_adi == form.username)
    kullanici = db.execute(sorgu).scalar_one_or_none()
    if kullanici is None or not sifre_dogrula(form.password, kullanici.sifre_ozeti):
        raise HTTPException(
            status_code=401, detail="Kullanıcı adı veya şifre yanlış"
        )
    return TokenCikti(access_token=token_uret(kullanici.id))


@router.get("/ben", response_model=KullaniciCikti)
def ben(kullanici: Kullanici = Depends(mevcut_kullanici)):
    return kullanici
