"""Uygulamanın giriş noktası."""

from fastapi import FastAPI

from app import orm_modeller  # noqa: F401  (tabloların Base'e kaydı için)
from app.veritabani import Base, engine

app = FastAPI(title="Kişisel Bütçe Takibi API", version="0.1.0")

# Henüz olmayan tabloları oluşturur.
Base.metadata.create_all(engine)


@app.get("/")
def kok() -> dict[str, str]:
    return {"mesaj": "Bütçe Takibi API çalışıyor"}
