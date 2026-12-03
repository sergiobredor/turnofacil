# Notas de versión de TurnoFácil

## v0.3.0 (2026-12-03)

### Agregado

- Lista de horarios disponibles al reservar: solo muestra horas en que el servicio cabe completo, en días de atención y con silla libre.
- Nuevo endpoint GET /api/horarios para consultar horarios por fecha y servicio.
- Reservas con hasta 30 días de anticipación y manejo de festivos 2026-2027.
- El formulario permite elegir la hora de una lista y limita la fecha de hoy a 30 días.
- Textos del formulario más cercanos.
- Kit del equipo turnofacil-kit con plantilla de plan, subagente revisor y hooks de formato y pruebas.
- Documentación del proyecto, arquitectura y forma de correr las pruebas.

### Corregido

- La hora de la cita se guarda en hora de Bogotá y no corrida por UTC.
- Las citas ya no se cruzan: se comparan intervalos completos y se respeta la cantidad de sillas.
- El formulario acepta el celular con espacios o guiones y el botón de reservar queda siempre activo.
- La API rechaza horas fuera de la cuadrícula de 30 minutos, nombres muy cortos, fechas pasadas o lejanas y horas que ya empezaron.
- Se bloquea la escritura antes de contar sillas para evitar reservas duplicadas simultáneas.
- Se evita que el navegador use una copia vieja de app.js.

### Seguridad

- Hooks del equipo que protegen los archivos .env y la carpeta data/ de ediciones.
