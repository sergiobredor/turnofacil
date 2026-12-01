# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto

TurnoFácil: reservas de citas para Barbería La Esquina (ficticia), hecho con FastAPI, SQLite y HTML/CSS/JS sin framework.

## Comandos

Windows, desde la raíz del repo. El README está desactualizado: no es Flask ni usa el puerto 5000.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest tests/test_reservas.py::test_crea_una_reserva -q
.\.venv\Scripts\python.exe -m ruff format .
.\.venv\Scripts\python.exe -m ruff check .
```

Documentación de la API: http://localhost:8000/docs

## Reglas del negocio

- Servicios: Corte (30 min), Barba (20 min), Corte + barba (45 min).
- Se atiende de lunes a sábado. El domingo y los festivos de Colombia no.
- Los festivos están escritos a mano en `FESTIVOS` (app/config.py), solo 2026 y 2027. Hay que agregar los de cada año nuevo antes de que llegue.
- Horario de 09:00 a 18:00. La cita debe terminar a más tardar a las 18:00.
- Los horarios van cada 30 minutos.
- Hay 5 sillas y el cliente no escoge silla. Una hora está libre si queda al menos una silla libre durante toda la cita.
- No hay margen entre citas: una cita que termina a las 10:30 deja libre la hora de las 10:30.
- Se puede reservar desde hoy hasta 30 días después. Si es hoy, no se ofrecen las horas que ya empezaron.
- Zona horaria: America/Bogota (UTC−5, sin horario de verano).
- Fuente: app/config.py y app/seed.py. Si cambian allí, actualiza esta sección.

## Convenciones

- Nombres, mensajes y comentarios en español.
- Funciones pequeñas, con una sola responsabilidad.
- Toda corrección lleva su prueba en tests/.
- Un cambio pequeño a la vez.

## Restricciones

- No leer ni editar .env.
- No tocar data/ ni la base de datos. Los datos de ejemplo se cambian en app/seed.py.
- No agregar dependencias sin preguntar.
- No modificar pruebas existentes para que pasen.

## Referencias

- docs/arquitectura.md: recorrido de una reserva y afirmaciones verificadas contra el código.
- docs/reportes/: pedidos (H*) y errores (R*) de Marta, con criterios de aceptación.
- La reserva y la lista de horas (`GET /api/horarios`) usan la misma regla: `hay_silla_libre` en app/services/agenda.py, que compara intervalos completos y cuenta sillas (ver R2).
