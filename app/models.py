"""Modelos de datos de la API."""

from pydantic import BaseModel, Field

PATRON_FECHA = r"^\d{4}-\d{2}-\d{2}$"
PATRON_HORA = r"^\d{2}:\d{2}$"


class ReservaIn(BaseModel):
    cliente: str = Field(min_length=2, max_length=60)
    telefono: str
    servicio_id: int
    fecha: str = Field(pattern=PATRON_FECHA)  # fecha local, sin conversión de zona
    hora: str = Field(pattern=PATRON_HORA)  # hora local, sin conversión de zona


class CancelarIn(BaseModel):
    telefono: str


class ReprogramarIn(BaseModel):
    telefono: str
    fecha: str = Field(pattern=PATRON_FECHA)
    hora: str = Field(pattern=PATRON_HORA)
