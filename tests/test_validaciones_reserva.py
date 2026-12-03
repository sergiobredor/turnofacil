"""Validaciones de POST /api/reservas que faltaban.

El reloj está fijo en el lunes 2027-01-04 08:00 de Bogotá (ver conftest.py).
"""

import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import pytest
from fastapi import HTTPException

from app.config import SILLAS
from app.models import ReservaIn
from app.routes.reservas import crear_reserva
from app.services import reloj

HORA_NO_VALIDA = "Las citas empiezan cada 30 minutos, por ejemplo 10:00 o 10:30."


def reservar(cliente, inicio, servicio_id=1, nombre="Ana Pérez"):
    return cliente.post(
        "/api/reservas",
        json={"cliente": nombre, "telefono": "3001234567", "servicio_id": servicio_id, "inicio": inicio},
    )


# 1. Dos personas no pueden quedarse con la misma hora si la piden a la vez


def test_reservas_simultaneas_no_pasan_de_las_sillas(cliente):
    partida = threading.Barrier(20)

    def intentar(i):
        datos = ReservaIn(cliente="Ana Pérez", telefono=f"31000000{i:02d}", servicio_id=1, inicio="2027-01-16T15:00:00")
        partida.wait()
        try:
            crear_reserva(datos)
            return True
        except HTTPException:
            return False

    with ThreadPoolExecutor(20) as hilos:
        aceptadas = sum(hilos.map(intentar, range(20)))
    assert aceptadas == SILLAS


# 4. Fecha y hora mal escritas


@pytest.mark.parametrize("inicio", ["hola", "", "2027-02-30T10:00:00"])
def test_inicio_mal_escrito_da_422(cliente, inicio):
    r = reservar(cliente, inicio)
    assert r.status_code == 422
    assert r.json()["detail"] == "La fecha y hora de la cita no son válidas."


# 3. Las citas empiezan cada 30 minutos


@pytest.mark.parametrize("inicio", ["2027-01-16T10:15:00", "2027-01-16T10:29:59", "2027-01-16T10:00:30"])
def test_hora_que_no_es_en_punto_ni_y_media_da_422(cliente, inicio):
    r = reservar(cliente, inicio)
    assert r.status_code == 422
    assert r.json()["detail"] == HORA_NO_VALIDA


# 5. Nombre


@pytest.mark.parametrize("nombre", ["    ", " A "])
def test_nombre_vacio_o_de_una_letra_da_422(cliente, nombre):
    r = reservar(cliente, "2027-01-16T10:00:00", nombre=nombre)
    assert r.status_code == 422
    assert r.json()["detail"] == "Escribe tu nombre, con al menos 2 letras."


# 2. Fecha entre hoy y 30 días después, y hora que no haya empezado


def test_fecha_pasada_da_422(cliente):
    r = reservar(cliente, "2027-01-02T10:00:00")
    assert r.status_code == 422
    assert r.json()["detail"] == "La fecha ya pasó."


def test_mas_de_30_dias_da_422(cliente):
    r = reservar(cliente, "2027-02-06T10:00:00")
    assert r.status_code == 422
    assert r.json()["detail"] == "Solo se puede reservar con hasta 30 días de anticipación."


def test_el_dia_30_se_acepta(cliente):
    assert reservar(cliente, "2027-02-03T10:00:00").status_code == 201


def test_hoy_no_se_reserva_una_hora_que_ya_empezo(cliente, monkeypatch):
    ahora = datetime(2027, 1, 16, 10, 5, tzinfo=reloj.ZONA_BOGOTA)
    monkeypatch.setattr(reloj, "ahora_bogota", lambda: ahora)
    r = reservar(cliente, "2027-01-16T10:00:00")
    assert r.status_code == 422
    assert r.json()["detail"] == "Esa hora ya pasó. Escoge una más tarde."
    assert reservar(cliente, "2027-01-16T10:30:00").status_code == 201
