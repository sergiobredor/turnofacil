# Plan · Cancelar y reprogramar (H2)

## Archivos a tocar
1. `app/models.py`: `CancelarIn` y `ReprogramarIn`.
2. `app/routes/reservas.py`: `POST /api/reservas/{id}/cancelar` y `POST /api/reservas/{id}/reprogramar`.
3. `tests/test_cancelar_reprogramar.py`.

## Criterios de aceptación
- Se exigen el número de la reserva y el teléfono con el que se hizo (se comparan solo los dígitos).
- Cancelar cambia el estado a `cancelada` y libera el horario.
- Reprogramar valida horario de atención y cruces, sin que la cita choque consigo misma.
- Si el teléfono no coincide: 403 y no se cambia nada.
