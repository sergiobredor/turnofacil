"""Reglas de la agenda: horario de atención, sillas libres y horarios disponibles."""

from datetime import date, datetime, timedelta

from app.config import (
    DIAS_DE_ATENCION,
    DIAS_MAX_ANTICIPACION,
    FESTIVOS,
    HORA_APERTURA,
    HORA_CIERRE,
    INTERVALO_MIN,
    SILLAS,
)


def a_minutos(hhmm: str) -> int:
    horas, minutos = hhmm.split(":")
    return int(horas) * 60 + int(minutos)


def a_hhmm(minutos: int) -> str:
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def es_dia_de_atencion(dia: date) -> bool:
    """Se atiende de lunes a sábado, menos los festivos."""
    return dia.weekday() in DIAS_DE_ATENCION and dia not in FESTIVOS


def dentro_de_horario(fecha: str, hora: str, duracion_min: int) -> bool:
    """La cita debe empezar y terminar dentro del horario de un día de atención."""
    if not es_dia_de_atencion(date.fromisoformat(fecha)):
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


def citas_simultaneas(minuto: int, existentes: list[dict]) -> int:
    """Cuántas citas están en curso en ese minuto.

    Cada cita ocupa [inicio, inicio + duración): la que termina a las 10:30 ya no cuenta a las 10:30.
    """
    return sum(
        1 for cita in existentes if a_minutos(cita["hora"]) <= minuto < a_minutos(cita["hora"]) + cita["duracion_min"]
    )


def hay_silla_libre(hora: str, duracion_min: int, existentes: list[dict]) -> bool:
    """Indica si una cita nueva cabe en alguna de las sillas durante toda su duración.

    Las existentes son las citas activas del mismo día. Basta revisar el inicio de la nueva
    y el inicio de cada cita que empiece mientras la nueva está en curso.
    """
    inicio = a_minutos(hora)
    fin = inicio + duracion_min
    momentos = {inicio} | {a_minutos(c["hora"]) for c in existentes if inicio < a_minutos(c["hora"]) < fin}
    return all(citas_simultaneas(m, existentes) < SILLAS for m in momentos)


def validar_fecha(dia: date, hoy: date) -> None:
    """Lanza ValueError con el mensaje para el cliente si no se puede reservar ese día."""
    if dia < hoy:
        raise ValueError("La fecha ya pasó.")
    if dia > hoy + timedelta(days=DIAS_MAX_ANTICIPACION):
        raise ValueError(f"Solo se puede reservar con hasta {DIAS_MAX_ANTICIPACION} días de anticipación.")


def quitar_horas_pasadas(horas: list[str], dia: date, ahora: datetime) -> list[str]:
    """Si el día es hoy, deja solo las horas posteriores a la hora actual."""
    if dia != ahora.date():
        return horas
    minuto_actual = ahora.hour * 60 + ahora.minute
    return [h for h in horas if a_minutos(h) > minuto_actual]


def horas_candidatas(duracion_min: int) -> list[str]:
    """Horas de inicio cada INTERVALO_MIN en las que la cita termina a más tardar al cierre."""
    ultima = a_minutos(HORA_CIERRE) - duracion_min
    return [a_hhmm(m) for m in range(a_minutos(HORA_APERTURA), ultima + 1, INTERVALO_MIN)]


def horarios_disponibles(fecha: str, duracion_min: int, existentes: list[dict]) -> list[str]:
    """Horarios en los que se puede empezar una cita de la duración indicada.

    No revisa si la fecha ya pasó ni el tope de anticipación: eso lo hace validar_fecha.
    """
    if not es_dia_de_atencion(date.fromisoformat(fecha)):
        return []
    return [h for h in horas_candidatas(duracion_min) if hay_silla_libre(h, duracion_min, existentes)]
