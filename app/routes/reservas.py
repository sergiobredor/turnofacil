import re
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.config import ADMIN_KEY
from app.db import conectar
from app.models import ReservaIn
from app.services.agenda import dentro_de_horario, hay_cruce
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


@router.post("/api/reservas", status_code=201)
def crear_reserva(datos: ReservaIn):
    telefono = re.sub(r"\D", "", datos.telefono)
    if len(telefono) != 10:
        raise HTTPException(422, "El teléfono debe tener 10 dígitos.")

    inicio = a_hora_de_bogota(datetime.fromisoformat(datos.inicio))
    fecha = inicio.date().isoformat()
    hora = inicio.strftime("%H:%M")

    with conectar() as con:
        servicio = con.execute("SELECT * FROM servicios WHERE id = ?", (datos.servicio_id,)).fetchone()
        if servicio is None:
            raise HTTPException(404, "Servicio no encontrado.")
        if not dentro_de_horario(fecha, hora, servicio["duracion_min"]):
            raise HTTPException(409, "La cita queda fuera del horario de atención.")
        nueva = {"fecha": fecha, "hora": hora, "duracion_min": servicio["duracion_min"]}
        if hay_cruce(nueva, _citas_del_dia(con, fecha)):
            raise HTTPException(409, "Ese horario ya está ocupado.")
        cur = con.execute(
            "INSERT INTO reservas (cliente, telefono, servicio_id, fecha, hora) VALUES (?, ?, ?, ?, ?)",
            (datos.cliente.strip(), telefono, datos.servicio_id, fecha, hora),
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
