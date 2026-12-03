"""Configuración general de TurnoFácil."""

import os
from datetime import date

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
SILLAS = 1  # citas que se pueden atender a la vez: una cita no se puede montar sobre otra (R2)
DIAS_MAX_ANTICIPACION = 30  # se puede reservar hasta hoy + 30 días

# Festivos de Colombia: ese día no se atiende.
# Se escriben a mano: hay que agregar los de 2028 antes de que termine 2027,
# o esos días se atenderán como normales.
FESTIVOS = frozenset(
    {
        # 2026
        date(2026, 1, 1),
        date(2026, 1, 12),
        date(2026, 3, 23),
        date(2026, 4, 2),
        date(2026, 4, 3),
        date(2026, 5, 1),
        date(2026, 5, 18),
        date(2026, 6, 8),
        date(2026, 6, 15),
        date(2026, 6, 29),
        date(2026, 7, 20),
        date(2026, 8, 7),
        date(2026, 8, 17),
        date(2026, 10, 12),
        date(2026, 11, 2),
        date(2026, 11, 16),
        date(2026, 12, 8),
        date(2026, 12, 25),
        # 2027
        date(2027, 1, 1),
        date(2027, 1, 11),
        date(2027, 3, 22),
        date(2027, 3, 25),
        date(2027, 3, 26),
        date(2027, 5, 1),
        date(2027, 5, 10),
        date(2027, 5, 31),
        date(2027, 6, 7),
        date(2027, 7, 5),
        date(2027, 7, 20),
        date(2027, 8, 7),
        date(2027, 8, 16),
        date(2027, 10, 18),
        date(2027, 11, 1),
        date(2027, 11, 15),
        date(2027, 12, 8),
        date(2027, 12, 25),
    }
)
