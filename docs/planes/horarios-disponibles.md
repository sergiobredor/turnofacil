# Plan · Consultar horarios disponibles (H1)

## Objetivo
Que el formulario muestre solo las horas libres para la fecha y el servicio escogidos.

## Archivos a tocar
1. `app/services/agenda.py`: implementar `horarios_disponibles()`.
2. `app/routes/reservas.py`: nuevo endpoint `GET /api/disponibilidad?fecha=&servicio_id=`.
3. `static/reservar.html` y `static/app.js`: cambiar el campo de hora por una lista que se llena con la API.
4. `tests/test_disponibilidad.py`: pruebas nuevas.

## Regla de cálculo
- Desde 9:00, cada 30 minutos, mientras inicio + duración del servicio ≤ 18:00.
- Se descarta una hora si se cruza con una cita activa del día (usa `hay_cruce()`).
- Domingo: lista vacía.

## Pruebas
- Sábado vacío: 18 horarios para Corte y 17 para Corte + barba.
- Domingo: ningún horario.
- Con una cita de Corte a las 10:00 desaparece 10:00 y se mantiene 9:30.

## Riesgos
- `hay_cruce()` solo compara la hora de inicio (ver R2): los horarios pueden salir mal hasta corregirla.
- No agregar librerías de fechas: el módulo `datetime` es suficiente.
