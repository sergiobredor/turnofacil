"""Configuración general de TurnoFácil."""

import os

# Ruta de la base de datos SQLite.
DB_POR_DEFECTO = "data/turnofacil.db"


def ruta_db() -> str:
    return os.getenv("TURNOFACIL_DB", DB_POR_DEFECTO)


# Clave de acceso a la agenda de Marta.
ADMIN_KEY = "marta2024"

# Reglas del negocio
ZONA_HORARIA = "America/Bogota"
HORA_APERTURA = "09:00"
HORA_CIERRE = "18:00"
INTERVALO_MIN = 30
DIAS_DE_ATENCION = [0, 1, 2, 3, 4, 5]  # lunes (0) a sábado (5)
