from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app.services import reloj

# "Hoy" para las pruebas: lunes 2027-01-04 08:00 en Bogotá. El sábado 2027-01-16, que usan
# casi todas las pruebas, queda dentro de los 30 días de anticipación.
HOY_EN_PRUEBAS = datetime(2027, 1, 4, 8, 0, tzinfo=reloj.ZONA_BOGOTA)


@pytest.fixture(autouse=True)
def reloj_fijo(monkeypatch):
    """Fija la hora de Bogotá; una prueba puede cambiarla con otro monkeypatch."""
    monkeypatch.setattr(reloj, "ahora_bogota", lambda: HOY_EN_PRUEBAS)


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("TURNOFACIL_DB", str(tmp_path / "prueba.db"))
    from app.main import app

    with TestClient(app) as c:
        yield c
