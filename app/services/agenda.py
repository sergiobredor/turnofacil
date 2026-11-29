"""Reglas de la agenda: horario de atención y cruces entre citas."""

from datetime import date

from app.config import DIAS_DE_ATENCION, HORA_APERTURA, HORA_CIERRE


def a_minutos(hhmm: str) -> int:
    horas, minutos = hhmm.split(":")
    return int(horas) * 60 + int(minutos)


def dentro_de_horario(fecha: str, hora: str, duracion_min: int) -> bool:
    """La cita debe empezar y terminar dentro del horario de un día de atención."""
    if date.fromisoformat(fecha).weekday() not in DIAS_DE_ATENCION:
        return False
    inicio = a_minutos(hora)
    return inicio >= a_minutos(HORA_APERTURA) and inicio + duracion_min <= a_minutos(HORA_CIERRE)


def hay_cruce(nueva: dict, existentes: list[dict]) -> bool:
    """Indica si la nueva cita se cruza con alguna de las existentes.

    Cada cita es un diccionario con fecha, hora y duracion_min.
    """
    for cita in existentes:
        if cita["fecha"] == nueva["fecha"] and cita["hora"] == nueva["hora"]:
            return True
    return False


def horarios_disponibles(fecha: str, duracion_min: int, existentes: list[dict]) -> list[str]:
    """Horarios en los que se puede empezar una cita de la duración indicada."""
    # TODO: pendiente (pedido H1 de Marta)
    raise NotImplementedError
