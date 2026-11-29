"""Datos de ejemplo (ficticios) de Barbería La Esquina."""

from app.db import conectar

SERVICIOS = [
    (1, "Corte", 30, 25000),
    (2, "Barba", 20, 15000),
    (3, "Corte + barba", 45, 35000),
]


def sembrar() -> None:
    with conectar() as con:
        hay = con.execute("SELECT COUNT(*) FROM servicios").fetchone()[0]
        if hay == 0:
            con.executemany(
                "INSERT INTO servicios (id, nombre, duracion_min, precio) VALUES (?, ?, ?, ?)",
                SERVICIOS,
            )
