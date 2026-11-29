"""Acceso a la base de datos SQLite."""

import os
import sqlite3

from app.config import ruta_db

ESQUEMA = """
CREATE TABLE IF NOT EXISTS servicios (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    duracion_min INTEGER NOT NULL,
    precio INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente TEXT NOT NULL,
    telefono TEXT NOT NULL,
    servicio_id INTEGER NOT NULL REFERENCES servicios(id),
    fecha TEXT NOT NULL,
    hora TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'activa',
    creada TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def conectar() -> sqlite3.Connection:
    ruta = ruta_db()
    carpeta = os.path.dirname(ruta)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    con = sqlite3.connect(ruta)
    con.row_factory = sqlite3.Row
    return con


def iniciar() -> None:
    with conectar() as con:
        con.executescript(ESQUEMA)
