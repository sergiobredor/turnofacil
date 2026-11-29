from fastapi import APIRouter

from app.db import conectar

router = APIRouter(prefix="/api/servicios", tags=["servicios"])


@router.get("")
def listar_servicios():
    with conectar() as con:
        filas = con.execute("SELECT id, nombre, duracion_min, precio FROM servicios ORDER BY id").fetchall()
    return [dict(f) for f in filas]
