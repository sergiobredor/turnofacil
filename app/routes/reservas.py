import re

from fastapi import APIRouter, HTTPException

from app.config import ADMIN_KEY
from app.db import conectar
from app.models import CancelarIn, ReprogramarIn, ReservaIn
from app.services.agenda import dentro_de_horario, hay_cruce, horarios_disponibles

router = APIRouter(tags=["reservas"])


def _solo_digitos(telefono: str) -> str:
    return re.sub(r"\D", "", telefono)


def _citas_del_dia(con, fecha: str) -> list[dict]:
    filas = con.execute(
        """SELECT r.id, r.fecha, r.hora, s.duracion_min
           FROM reservas r JOIN servicios s ON s.id = r.servicio_id
           WHERE r.fecha = ? AND r.estado = 'activa'""",
        (fecha,),
    ).fetchall()
    return [dict(f) for f in filas]


def _servicio(con, servicio_id: int):
    servicio = con.execute("SELECT * FROM servicios WHERE id = ?", (servicio_id,)).fetchone()
    if servicio is None:
        raise HTTPException(404, "Servicio no encontrado.")
    return servicio


def _validar_horario(con, fecha: str, hora: str, duracion: int, cita_id: int | None = None) -> None:
    if not dentro_de_horario(fecha, hora, duracion):
        raise HTTPException(409, "La cita queda fuera del horario de atención.")
    nueva = {"id": cita_id, "fecha": fecha, "hora": hora, "duracion_min": duracion}
    if hay_cruce(nueva, _citas_del_dia(con, fecha)):
        raise HTTPException(409, "Ese horario ya está ocupado.")


@router.post("/api/reservas", status_code=201)
def crear_reserva(datos: ReservaIn):
    telefono = _solo_digitos(datos.telefono)
    if len(telefono) != 10:
        raise HTTPException(422, "El teléfono debe tener 10 dígitos.")
    with conectar() as con:
        servicio = _servicio(con, datos.servicio_id)
        _validar_horario(con, datos.fecha, datos.hora, servicio["duracion_min"])
        cur = con.execute(
            "INSERT INTO reservas (cliente, telefono, servicio_id, fecha, hora) VALUES (?, ?, ?, ?, ?)",
            (datos.cliente.strip(), telefono, datos.servicio_id, datos.fecha, datos.hora),
        )
    return {"id": cur.lastrowid, "fecha": datos.fecha, "hora": datos.hora, "servicio": servicio["nombre"]}


@router.get("/api/disponibilidad")
def disponibilidad(fecha: str, servicio_id: int):
    """Horas libres de un día para el servicio escogido."""
    with conectar() as con:
        servicio = _servicio(con, servicio_id)
        libres = horarios_disponibles(fecha, servicio["duracion_min"], _citas_del_dia(con, fecha))
    return {"fecha": fecha, "servicio_id": servicio_id, "horarios": libres}


def _cita_del_cliente(con, cita_id: int, telefono: str):
    cita = con.execute(
        """SELECT r.*, s.duracion_min FROM reservas r JOIN servicios s ON s.id = r.servicio_id
           WHERE r.id = ? AND r.estado = 'activa'""",
        (cita_id,),
    ).fetchone()
    if cita is None:
        raise HTTPException(404, "No existe una cita activa con ese número.")
    if cita["telefono"] != _solo_digitos(telefono):
        raise HTTPException(403, "El teléfono no coincide con el de la reserva.")
    return cita


@router.post("/api/reservas/{cita_id}/cancelar")
def cancelar(cita_id: int, datos: CancelarIn):
    with conectar() as con:
        _cita_del_cliente(con, cita_id, datos.telefono)
        con.execute("UPDATE reservas SET estado = 'cancelada' WHERE id = ?", (cita_id,))
    return {"id": cita_id, "estado": "cancelada"}


@router.post("/api/reservas/{cita_id}/reprogramar")
def reprogramar(cita_id: int, datos: ReprogramarIn):
    with conectar() as con:
        cita = _cita_del_cliente(con, cita_id, datos.telefono)
        _validar_horario(con, datos.fecha, datos.hora, cita["duracion_min"], cita_id)
        con.execute("UPDATE reservas SET fecha = ?, hora = ? WHERE id = ?", (datos.fecha, datos.hora, cita_id))
    return {"id": cita_id, "fecha": datos.fecha, "hora": datos.hora}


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
