"""Uygulamanın giriş noktası."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import orm_modeller  # noqa: F401  (tabloların Base'e kaydı için)
from app.rotalar import auth, butceler, hesaplar, islemler, kategoriler, raporlar, yonetim
from app.veritabani import Base, engine

app = FastAPI(title="Kişisel Bütçe Takibi API", version="0.1.0")

# Henüz olmayan tabloları oluşturur.
Base.metadata.create_all(engine)

# Ön yüzün (Vite, 5173) bu API'yi çağırmasına izin verir.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def kok() -> dict[str, str]:
    return {"mesaj": "Bütçe Takibi API çalışıyor"}


app.include_router(auth.router)
app.include_router(hesaplar.router)
app.include_router(kategoriler.router)
app.include_router(islemler.router)
app.include_router(butceler.router)
app.include_router(raporlar.router)
app.include_router(yonetim.router)
