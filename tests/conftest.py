import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("TURNOFACIL_DB", str(tmp_path / "prueba.db"))
    from app.main import app

    with TestClient(app) as c:
        yield c
