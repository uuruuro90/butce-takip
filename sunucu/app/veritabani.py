"""Veritabanı bağlantısı: engine, oturum ve taban sınıf."""

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

engine = create_engine("sqlite:///butce.db")


@event.listens_for(engine, "connect")
def yabanci_anahtarlari_ac(baglanti, _kayit):
    # SQLite yabancı anahtarları varsayılan olarak denetlemez.
    baglanti.execute("PRAGMA foreign_keys=ON")


class Base(DeclarativeBase):
    """Tüm tablo sınıflarının ortak atası."""


SessionLocal = sessionmaker(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Her istek için bir oturum açar, istek bitince kapatır."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
