"""Modelos de datos de la API."""

from pydantic import BaseModel, Field


class ReservaIn(BaseModel):
    cliente: str = Field(min_length=2, max_length=60)
    telefono: str
    servicio_id: int
    inicio: str  # fecha y hora de inicio en formato ISO, la envía el formulario
