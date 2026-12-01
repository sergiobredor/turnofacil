"""Hora de Bogotá, sin librerías de fechas externas."""

from datetime import datetime, timedelta, timezone

# Colombia está en UTC-5 todo el año (no tiene horario de verano).
ZONA_BOGOTA = timezone(timedelta(hours=-5), "America/Bogota")


def ahora_bogota() -> datetime:
    """Fecha y hora actuales en Bogotá. Las pruebas la reemplazan para fijar la hora."""
    return datetime.now(ZONA_BOGOTA)


def a_hora_de_bogota(momento: datetime) -> datetime:
    """Pasa a hora de Bogotá un momento con zona horaria; uno sin zona ya se toma como hora de Bogotá."""
    if momento.tzinfo is None:
        return momento
    return momento.astimezone(ZONA_BOGOTA)
