"""Reglas de la agenda: horario de atención, cruces y horarios disponibles."""

from datetime import date

from app.config import DIAS_DE_ATENCION, HORA_APERTURA, HORA_CIERRE, INTERVALO_MIN


def a_minutos(hhmm: str) -> int:
    horas, minutos = hhmm.split(":")
    return int(horas) * 60 + int(minutos)


def a_hhmm(minutos: int) -> str:
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def dentro_de_horario(fecha: str, hora: str, duracion_min: int) -> bool:
    """La cita debe empezar y terminar dentro del horario de un día de atención."""
    if date.fromisoformat(fecha).weekday() not in DIAS_DE_ATENCION:
        return False
    inicio = a_minutos(hora)
    return inicio >= a_minutos(HORA_APERTURA) and inicio + duracion_min <= a_minutos(HORA_CIERRE)


def hay_cruce(nueva: dict, existentes: list[dict]) -> bool:
    """Indica si la nueva cita se monta sobre alguna existente.

    Dos citas se cruzan si una empieza antes de que la otra termine.
    Las citas contiguas (una termina 10:30 y otra empieza 10:30) no se cruzan.
    """
    inicio = a_minutos(nueva["hora"])
    fin = inicio + nueva["duracion_min"]
    for cita in existentes:
        if cita["fecha"] != nueva["fecha"]:
            continue
        if nueva.get("id") is not None and cita.get("id") == nueva["id"]:
            continue  # al reprogramar, la cita no choca consigo misma
        otra_inicio = a_minutos(cita["hora"])
        otra_fin = otra_inicio + cita["duracion_min"]
        if inicio < otra_fin and otra_inicio < fin:
            return True
    return False


def horarios_disponibles(fecha: str, duracion_min: int, existentes: list[dict]) -> list[str]:
    """Horarios en los que se puede empezar una cita de la duración indicada."""
    if date.fromisoformat(fecha).weekday() not in DIAS_DE_ATENCION:
        return []
    libres = []
    minuto = a_minutos(HORA_APERTURA)
    while minuto + duracion_min <= a_minutos(HORA_CIERRE):
        hora = a_hhmm(minuto)
        if not hay_cruce({"fecha": fecha, "hora": hora, "duracion_min": duracion_min}, existentes):
            libres.append(hora)
        minuto += INTERVALO_MIN
    return libres
