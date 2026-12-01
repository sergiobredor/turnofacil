"""Pruebas de GET /api/horarios, con la hora de Bogotá fija."""

from datetime import datetime

import pytest

from app.services import reloj

CORTE = 1
BARBA = 2
CORTE_Y_BARBA = 3


@pytest.fixture
def fijar_ahora(monkeypatch):
    def fijar(*partes):
        momento = datetime(*partes, tzinfo=reloj.ZONA_BOGOTA)
        monkeypatch.setattr(reloj, "ahora_bogota", lambda: momento)

    return fijar


def horas(cliente, fecha, servicio_id):
    r = cliente.get("/api/horarios", params={"fecha": fecha, "servicio_id": servicio_id})
    assert r.status_code == 200, r.text
    assert r.json()["fecha"] == fecha
    return r.json()["horas"]


def reservar(cliente, fecha, hora, servicio_id):
    return cliente.post(
        "/api/reservas",
        json={
            "cliente": "Ana Pérez",
            "telefono": "3001234567",
            "servicio_id": servicio_id,
            "inicio": f"{fecha}T{hora}:00",
        },
    )


# Casos obligatorios: sábado 2027-01-16 y domingo 2027-01-17


def test_corte_el_sabado_da_18_horas(cliente, fijar_ahora):
    fijar_ahora(2027, 1, 4, 8, 0)
    resultado = horas(cliente, "2027-01-16", CORTE)
    assert len(resultado) == 18
    assert resultado[0] == "09:00"
    assert resultado[-1] == "17:30"


def test_corte_y_barba_el_sabado_da_17_horas(cliente, fijar_ahora):
    fijar_ahora(2027, 1, 4, 8, 0)
    resultado = horas(cliente, "2027-01-16", CORTE_Y_BARBA)
    assert len(resultado) == 17
    assert resultado[0] == "09:00"
    assert resultado[-1] == "17:00"


def test_barba_el_sabado_da_18_horas(cliente, fijar_ahora):
    fijar_ahora(2027, 1, 4, 8, 0)
    resultado = horas(cliente, "2027-01-16", BARBA)
    assert len(resultado) == 18
    assert resultado[-1] == "17:30"


@pytest.mark.parametrize("servicio_id", [CORTE, BARBA, CORTE_Y_BARBA])
def test_domingo_no_hay_horas(cliente, fijar_ahora, servicio_id):
    fijar_ahora(2027, 1, 4, 8, 0)
    assert horas(cliente, "2027-01-17", servicio_id) == []


# Otros casos, con hoy = 2026-12-01 08:00


def test_festivo_no_hay_horas(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 1, 8, 0)
    assert horas(cliente, "2026-12-08", CORTE) == []


def test_cinco_citas_ocupan_las_sillas(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 1, 8, 0)
    for _ in range(5):
        assert reservar(cliente, "2026-12-12", "10:00", CORTE_Y_BARBA).status_code == 201
    resultado = horas(cliente, "2026-12-12", CORTE)
    assert "10:00" not in resultado
    assert "10:30" not in resultado
    assert "09:30" in resultado
    assert "11:00" in resultado


def test_hoy_no_aparecen_las_horas_que_ya_empezaron(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 5, 10, 5)
    assert horas(cliente, "2026-12-05", CORTE)[0] == "10:30"


def test_fecha_pasada_da_422(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 1, 8, 0)
    r = cliente.get("/api/horarios", params={"fecha": "2026-11-30", "servicio_id": CORTE})
    assert r.status_code == 422
    assert r.json()["detail"] == "La fecha ya pasó."


def test_el_dia_30_trae_horas(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 1, 8, 0)
    assert horas(cliente, "2026-12-31", CORTE) != []


def test_mas_de_30_dias_da_422(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 1, 8, 0)
    r = cliente.get("/api/horarios", params={"fecha": "2027-01-02", "servicio_id": CORTE})
    assert r.status_code == 422
    assert r.json()["detail"] == "Solo se puede reservar con hasta 30 días de anticipación."


def test_servicio_que_no_existe_da_404(cliente, fijar_ahora):
    fijar_ahora(2026, 12, 1, 8, 0)
    r = cliente.get("/api/horarios", params={"fecha": "2026-12-12", "servicio_id": 99})
    assert r.status_code == 404
