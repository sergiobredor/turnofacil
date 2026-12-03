import re
from datetime import date, datetime

from fastapi import APIRouter, HTTPException

from app.config import ADMIN_KEY
from app.db import conectar
from app.models import ReservaIn
from app.services import reloj
from app.services.agenda import (
    dentro_de_horario,
    en_la_cuadricula,
    hay_silla_libre,
    hora_ya_empezo,
    validar_fecha,
)
from app.services.reloj import a_hora_de_bogota

router = APIRouter(tags=["reservas"])


def _citas_del_dia(con, fecha: str) -> list[dict]:
    filas = con.execute(
        """SELECT r.id, r.fecha, r.hora, s.duracion_min
           FROM reservas r JOIN servicios s ON s.id = r.servicio_id
           WHERE r.fecha = ? AND r.estado = 'activa'""",
        (fecha,),
    ).fetchall()
    return [dict(f) for f in filas]


def _leer_inicio(texto: str) -> datetime:
    """Pasa el inicio que manda el formulario a hora de Bogotá; si no es una fecha válida, da 422."""
    try:
        return a_hora_de_bogota(datetime.fromisoformat(texto))
    except ValueError as error:
        raise HTTPException(422, "La fecha y hora de la cita no son válidas.") from error


def _validar_que_no_paso(dia: date, hora: str) -> None:
    """La fecha debe estar entre hoy y 30 días después, y si es hoy, la hora no debe haber empezado."""
    ahora = reloj.ahora_bogota()
    try:
        validar_fecha(dia, ahora.date())
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    if hora_ya_empezo(hora, dia, ahora):
        raise HTTPException(422, "Esa hora ya pasó. Escoge una más tarde.")


@router.post("/api/reservas", status_code=201)
def crear_reserva(datos: ReservaIn):
    telefono = re.sub(r"\D", "", datos.telefono)
    if len(telefono) != 10:
        raise HTTPException(422, "El teléfono debe tener 10 dígitos.")
    nombre = datos.cliente.strip()
    if len(nombre) < 2:
        raise HTTPException(422, "Escribe tu nombre, con al menos 2 letras.")

    inicio = _leer_inicio(datos.inicio)
    fecha = inicio.date().isoformat()
    hora = inicio.strftime("%H:%M")
    # Los segundos se perderían al guardar solo HH:MM, así que también se rechazan.
    if inicio.second or inicio.microsecond or not en_la_cuadricula(hora):
        raise HTTPException(422, "Las citas empiezan cada 30 minutos, por ejemplo 10:00 o 10:30.")

    with conectar() as con:
        # Bloquea la escritura desde antes de contar sillas: si dos personas piden la última
        # a la vez, la segunda espera y la ve ocupada. Al salir del with se confirma o se deshace.
        con.execute("BEGIN IMMEDIATE")
        servicio = con.execute("SELECT * FROM servicios WHERE id = ?", (datos.servicio_id,)).fetchone()
        if servicio is None:
            raise HTTPException(404, "Servicio no encontrado.")
        if not dentro_de_horario(fecha, hora, servicio["duracion_min"]):
            raise HTTPException(409, "La cita queda fuera del horario de atención.")
        # Va después del horario: un festivo o un domingo se rechaza por eso, aunque ya haya pasado.
        _validar_que_no_paso(inicio.date(), hora)
        if not hay_silla_libre(hora, servicio["duracion_min"], _citas_del_dia(con, fecha)):
            raise HTTPException(409, "Ese horario ya está ocupado.")
        cur = con.execute(
            "INSERT INTO reservas (cliente, telefono, servicio_id, fecha, hora) VALUES (?, ?, ?, ?, ?)",
            (nombre, telefono, datos.servicio_id, fecha, hora),
        )
    return {"id": cur.lastrowid, "fecha": fecha, "hora": hora, "servicio": servicio["nombre"]}


@router.get("/api/reservas")
def citas_ocupadas(fecha: str):
    """Horas ocupadas de un día (sin datos de los clientes)."""
    with conectar() as con:
        return [{"hora": c["hora"], "duracion_min": c["duracion_min"]} for c in _citas_del_dia(con, fecha)]


@router.get("/api/admin/reservas")
def agenda_de_marta(clave: str, telefono: str = ""):
    """Agenda completa para Marta. Permite buscar por teléfono."""
    if clave != ADMIN_KEY:
        raise HTTPException(401, "Clave incorrecta.")
    consulta = """SELECT r.id, r.cliente, r.telefono, s.nombre AS servicio, r.fecha, r.hora, r.estado
                  FROM reservas r JOIN servicios s ON s.id = r.servicio_id"""
    if telefono:
        consulta += f" WHERE r.telefono = '{telefono}'"
    consulta += " ORDER BY r.fecha, r.hora"
    with conectar() as con:
        return [dict(f) for f in con.execute(consulta).fetchall()]
