from datetime import date

from fastapi import APIRouter, HTTPException

from app.db import conectar
from app.routes.reservas import _citas_del_dia
from app.services import reloj
from app.services.agenda import horarios_disponibles, quitar_horas_pasadas, validar_fecha

router = APIRouter(tags=["horarios"])


@router.get("/api/horarios")
def horas_libres(fecha: date, servicio_id: int):
    """Horas en que el servicio cabe completo y queda al menos una silla libre."""
    ahora = reloj.ahora_bogota()
    try:
        validar_fecha(fecha, ahora.date())
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

    with conectar() as con:
        servicio = con.execute("SELECT duracion_min FROM servicios WHERE id = ?", (servicio_id,)).fetchone()
        if servicio is None:
            raise HTTPException(404, "Servicio no encontrado.")
        existentes = _citas_del_dia(con, fecha.isoformat())

    horas = horarios_disponibles(fecha.isoformat(), servicio["duracion_min"], existentes)
    return {"fecha": fecha.isoformat(), "horas": quitar_horas_pasadas(horas, fecha, ahora)}
