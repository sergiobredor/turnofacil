# Bitácora de depuración

## R1 · Las horas salen corridas 5 horas

**Síntoma:** una cita pedida a las 10:00 se guardaba y se mostraba a las 15:00.

**Reproducción:** reservar desde un navegador con zona horaria America/Bogota (UTC−5) y revisar lo que llega a `POST /api/reservas` y lo que queda en la tabla `reservas`.

**Causa raíz:** `app.js` armaba la fecha con `new Date(`${fecha}T${hora}`).toISOString()`. `toISOString()` convierte la hora local a UTC: 10:00 en Bogotá son 15:00 UTC. El backend guardaba esa hora sin convertirla de vuelta.

**Por qué no lo veía todo el mundo:** en un equipo configurado en UTC la conversión no cambia la hora.

**Corrección mínima:** el formulario envía `fecha` (AAAA-MM-DD) y `hora` (HH:MM) locales como texto, y la API los guarda tal cual. Prueba: `test_guarda_la_hora_local_sin_conversion`.
