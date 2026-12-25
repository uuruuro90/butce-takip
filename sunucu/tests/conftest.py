"""Testler gerçek butce.db yerine bellekteki boş bir veritabanı kullanır."""

import os

os.environ["SECRET_KEY"] = "yalnizca-test-icin-kullanilan-uzun-bir-anahtar"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.veritabani import Base, get_db


@pytest.fixture
def istemci():
    motor = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(motor)
    Oturum = sessionmaker(bind=motor)

    def test_db():
        with Oturum() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    motor.dispose()
