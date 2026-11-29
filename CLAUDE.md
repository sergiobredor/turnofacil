# TurnoFácil · contexto para Claude Code

App web de reservas para Barbería La Esquina (negocio ficticio). Backend FastAPI + SQLite; frontend HTML/CSS/JS sin frameworks.

## Comandos
- Instalar: `pip install -r requirements.txt` (con el entorno virtual `.venv` activo)
- Ejecutar: `uvicorn app.main:app --reload` → http://localhost:8000
- Pruebas: `pytest -q`
- Formato: `ruff format .`

## Estructura
- `app/routes/` endpoints · `app/services/agenda.py` reglas de horario y cruces · `app/db.py` SQLite · `app/seed.py` datos de ejemplo
- `static/` páginas y `app.js`
- `tests/` pruebas con pytest (la base de datos de prueba se crea en una carpeta temporal)
- `docs/reportes/` errores y pedidos de Marta

## Reglas del negocio
- Servicios: Corte 30 min, Barba 20 min, Corte + barba 45 min.
- Lunes a sábado, 9:00 a 18:00; horarios cada 30 minutos; zona America/Bogota.

## Convenciones
- Mensajes para el usuario en español, cortos y claros.
- Funciones pequeñas y con nombres en español.
- Toda corrección de lógica va con su prueba.
- Cambios pequeños: un paso del plan a la vez.

## Restricciones
- No leas ni edites `.env`.
- No toques la carpeta `data/` ni la base de datos: los datos de ejemplo se cambian en `app/seed.py`.
- No agregues dependencias sin preguntar.
